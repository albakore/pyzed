"""The Layers panel: the form's controls as a tree, with what each one says next to its name.

Press a row to select its control (Shift takes the rows in between and Ctrl adds one), drag it to change the
order or to move it into another container, double-click it to rename it. Under the pointer a row offers to
hide, lock or add inside; what is hidden or locked keeps its icon in sight. The search looks at the names, the
texts and the types, and keeps what holds each result.

The rows go in the order of the form, the same as Tab and as the code that builds it; the button by the search
lists what is in front first, like the layers of a drawing app. Timers, watchers and the rest of what has no
place on the form are at the end.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional, Set

from .. import _core, ui
from .. import component as _component
from ..theme import Theme
from . import components as _components
from . import roles as _roles
from . import spacing
from .insert_panel import plain
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

ROW = 26.0
#: The text field that renames a control.
RENAME_ID = "outline-rename"
LIST_ID = "outline"
#: How far each level goes in, and where the first one starts.
INDENT, START = 14.0, 2.0
#: The properties that say what a control is for, the first one with a value.
TEXTS = ("text", "title", "placeholder", "caption", "label", "value", "initials", "keys", "path", "url", "name", "format")


def children_of(d: "Designer", parent: Optional[str]) -> List[Any]:
    """The visual children of ``parent`` in the order the panel lists them: the form's, or what is in front first
    (flex rows and grids always in reading order)."""
    form = d.doc.form
    children = [c for c in form.children(parent) if _components.spec(c.type).visual]
    return children if in_order(d, parent) else children[::-1]


def in_order(d: "Designer", parent: Optional[str]) -> bool:
    """Whether the children of ``parent`` are listed in the form's order (not from front to back)."""
    holder = d.doc.form.get(parent) if parent else None
    flows = holder is not None and _components.spec(holder.type).container in ("flex", "grid")
    return flows or d.prefs.layers_order != "front"


def names(d: "Designer") -> List[str]:
    """The controls listed, from top to bottom (the ones in a folded container are not there)."""
    form = d.doc.form
    kept = matching(d)
    out: List[str] = []

    def add(parent: Optional[str]) -> None:
        for c in children_of(d, parent):
            if kept is not None and c.name not in kept:
                continue
            out.append(c.name)
            if _components.spec(c.type).container is not None and (kept is not None or c.name not in d.folded):
                add(c.name)

    add(None)
    return out + [c.name for c in form.controls if not _components.spec(c.type).visual
                  and (kept is None or c.name in kept)]


def note(c: Any) -> str:
    """What the control ``c`` says, to tell it from others of its kind."""
    spec = _components.spec(c.type)
    if c.type == "timer":
        every = float(c.props.get("interval", 0) or 0)
        return tr("every {seconds} s", seconds=f"{every / 1000:g}") if every >= 1000 else tr("every {ms} ms", ms=f"{every:g}")
    if c.props.get("secure"):
        return "••••••"
    for key in TEXTS:
        prop = spec.prop(key)
        value = c.props.get(key)
        if prop is not None and prop.kind in ("text", "multiline", "file") and value:
            text = " ".join(str(value).split())
            return text if spec.visual is False else f"“{text}”"
    return ""


def matching(d: "Designer") -> Optional[Set[str]]:
    """The controls the search finds and what holds them; ``None`` while nothing is searched."""
    query = plain(d.layers_query).strip()
    if not query:
        return None
    form = d.doc.form
    kept: Set[str] = set()
    for c in form.controls:
        spec = _components.spec(c.type)
        if any(query in plain(text) for text in (c.name, note(c), spec.label, tr(spec.label), c.type)):
            kept.add(c.name)
            kept.update(a.name for a in form.ancestors(c.name))
    return kept


def tools(d: "Designer", t: Theme) -> List[Any]:
    """The buttons next to the panel's title: the order of the rows, and adding a control."""
    front = d.prefs.layers_order == "front"
    return [
        ui.icon_button("arrow-down-up", lambda: d.set_pref("layers_order", "form" if front else "front"), size="sm",
                       selected=front, tooltip=tr("What is in front first"), theme=t),
        ui.icon_button("plus", lambda: d.open_add_child(None), size="sm", tooltip=tr("Add a control"), theme=t),
    ]


def view(d: "Designer", t: Theme) -> Any:
    """The search and the tree of controls."""
    search = ui.search_input(d.layers_query, d.set_layers_query, placeholder=tr("Search names, texts and types…"),
                             size="sm", theme=t)
    return _core.column([
        _core.container(search, padding=(spacing.BLOCK, spacing.GUTTER, spacing.BLOCK, spacing.GUTTER)), tree(d, t),
    ], width="fill", height="fill")


def tree(d: "Designer", t: Theme) -> Any:
    """The form's controls as a tree: containers can be folded and get a "+" to add controls inside them."""
    from . import component_view, scene_panel
    from .panels import press_row, scroll_panel

    doc = d.doc
    form = doc.form
    editor_eye = d.prefs.outline_eye == "editor"
    kept_names = matching(d)
    token = (_component._token(), t)
    drawn = d.__dict__.get("_outline_rows") or {}
    kept: dict = {}  # each control's row, built again only when what it shows changes
    scene = getattr(doc, "is_scene", False)
    title = f"“{form.title}”" if getattr(form, "title", "") and form.title != form.name else ""
    rows: List[Any] = [press_row(d, "outline:", form.name, d.select_form, t, icon="component" if scene else "app-window",
                                 icon_color=t.accent, selected=not doc.selection, note=title, inset=True,
                                 height=ROW, end=component_view.script_button(d, t))]

    def add(parent: Optional[str], depth: int) -> None:
        for c in children_of(d, parent):  # the non-visual components are listed at the end
            if kept_names is not None and c.name not in kept_names:
                continue
            spec = _components.spec(c.type)
            container = spec.container is not None
            folded = c.name in d.folded and kept_names is None
            members = None if container else scene_panel.child_members(c.type)  # a component placed here
            opened = c.name in d.members_open
            target = d.outline_target
            drop = target[1] if target is not None and target[0] == c.name else None
            says = note(c)
            key = (token, id(doc), c.type, c.visible, c.hidden_in_editor, editor_eye, c.locked, folded, depth,
                   doc.is_selected(c.name), drop, bool(members), opened, says,
                   d.name_buffer if d.renaming == c.name else None)
            hit = drawn.get(c.name)
            row = hit[1] if hit is not None and hit[0] == key else \
                _row(d, c, spec, depth, container, folded, bool(members), opened, drop, editor_eye, says, t)
            kept[c.name] = (key, row)
            rows.append(row)
            if container and not folded:
                add(c.name, depth + 1)
            if members and opened:
                rows.extend(scene_panel.member_rows(d, c, members, START + (depth + 1) * INDENT + 20, t))

    add(None, 1)
    d._outline_rows = kept
    tray = [c for c in form.controls if not _components.spec(c.type).visual
            and (kept_names is None or c.name in kept_names)]
    if tray:  # timers, watchers... belong to the form but have no place on it
        rows.append(_core.container(ui.label(tr("Without interface"), size="xs", weight="medium", color="text_muted",
                                             theme=t), padding=(12, spacing.GUTTER, 4, spacing.GUTTER), width="fill"))
        for c in tray:
            spec = _components.spec(c.type)
            rows.append(press_row(
                d, f"outline:{c.name}", c.name, lambda n=c.name: d.press_outline(n), t,
                icon=spec.icon, icon_color=_roles.icon_color(spec, t), selected=doc.is_selected(c.name),
                height=ROW, note=note(c), inset=True, color=None if c.enabled else "text_muted",
                on_right_press=lambda n=c.name: d.open_outline_menu(n)))
    if kept_names is not None and not kept_names:
        rows.append(_core.container(ui.label(tr("Nothing on the form is called or says that."), size="sm",
                                             color="text_muted", theme=t), padding=(spacing.BLOCK, spacing.GUTTER)))
    return scroll_panel(_core.column(rows, width="fill", padding=(0, 0, 12, 0)), id=LIST_ID, on_scroll=d.outline_scrolled)


def _row(d: "Designer", c: Any, spec: Any, depth: int, container: bool, folded: bool, members: bool, opened: bool,
         drop: Optional[str], editor_eye: bool, says: str, t: Theme) -> Any:
    """One control's row (``tree`` keeps it while what it shows stays the same)."""
    from . import component_view
    from .panels import press_row

    script = component_view.script_button(d, t, c.name)  # a designed component placed here: its own script
    hidden = c.hidden_in_editor if editor_eye else not c.visible
    eye = ui.icon_button("eye-off" if hidden else "eye", lambda n=c.name: d.toggle_eye(n), size="xs",
                         tooltip=tr("Hide in the editor") if editor_eye else tr("Visible"), theme=t)
    lock = ui.icon_button("lock" if c.locked else "lock-open",
                          lambda n=c.name, v=c.locked: d.set_field(n, "locked", not v), size="xs",
                          selected=c.locked, tooltip=tr("Lock"), theme=t)
    # Only what is not as usual shows all the time; the rest of the buttons come up under the pointer.
    end = _core.row([script, eye if hidden else None, lock if c.locked else None], spacing=0)
    buttons = _core.row([
        script,
        ui.icon_button("plus", lambda n=c.name: d.open_add_child(n), size="xs", tooltip=tr("Add inside"),
                       theme=t) if container else None,
        lock, eye,
        ui.icon_button("ellipsis", lambda n=c.name: d.open_outline_menu(n), size="xs", tooltip=tr("More…"), theme=t),
    ], spacing=0)
    field = None
    if d.renaming == c.name:
        field = _core.container(
            ui.input(d.name_buffer, d.set_name_buffer, id=RENAME_ID, size="sm", mono=True, theme=t), width="fill")
    if container:
        chevron = ui.icon_button("chevron-right" if folded else "chevron-down",
                                 lambda n=c.name: d.toggle_folded(n), size="xs", theme=t)
    elif members:
        chevron = ui.icon_button("chevron-down" if opened else "chevron-right",
                                 lambda n=c.name: d.toggle_members(n), size="xs",
                                 tooltip=tr("Its properties and methods"), theme=t)
    else:
        chevron = _core.space(width=20)
    # press to select, drag to reorder or to move into another container (or onto the form)
    return press_row(
        d, f"outline:{c.name}", c.name, lambda n=c.name: d.press_outline(n), t, icon=spec.icon,
        icon_color=_roles.icon_color(spec, t), selected=d.doc.is_selected(c.name), indent=START + (depth - 1) * INDENT,
        start=chevron, height=ROW, note=says, inset=True,
        end=end, hover_end=buttons, field=field, on_double_click=lambda n=c.name: d.start_rename(n),
        color=None if c.visible and not c.hidden_in_editor else "text_muted",
        on_right_press=lambda n=c.name: d.open_outline_menu(n),
        on_move=lambda _x, y, n=c.name: d.hover_outline(n, y, ROW),
        on_exit=lambda n=c.name: d.leave_outline(n), drop=drop)
