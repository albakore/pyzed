"""The designer's docks: toolbox, outline, property grid and events list (the code editor is in ``code_panel``).

Each function is a view of a ``Designer``: it reads its state and wires widget callbacks
to its methods, so all behavior stays in ``Designer``/``Document``.
"""

from __future__ import annotations

import copy
import re
from collections import Counter
from typing import TYPE_CHECKING, Any, Callable, Dict, List, NamedTuple, Optional, Sequence

from .. import _core, component as _component, ui
from ..icons import icon as _icon
from ..theme import Theme, alpha, themes
from ..ui.base import TEXT_SIZES
from . import components as _components
from . import help as _help
from . import keymap as _keymap
from . import layout as _layout
from . import scene_code as _scene_code
from . import prop_editors, roles as _roles, spacing
from .components import Prop
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

LABEL_WIDTH = spacing.LABEL_WIDTH
ROW_HEIGHT = spacing.ROW_HEIGHT
#: Icons of the property groups in the accordion.
SECTION_ICONS = {"Appearance": "palette", "Data": "database", "Behavior": "mouse-pointer-click",
                 "Layout": "layout-dashboard", "Window": "app-window", "Look": "paintbrush", "Designer": "grid-3x3",
                 "Align": "align-start-vertical", "Spacing and size": "ruler", "Position": "move", "Style": "paint-bucket",
                 "Effects": "sparkles", "Animation": "clapperboard", "Auto layout": "align-horizontal-space-around",
                 "Text": "type", "Fill": "paint-bucket", "Border": "square-dashed", "Spacing": "box"}
ACCENTS = ("#74ade8", "#b477cf", "#a1c181", "#e5c07b", "#d07277", "#6eb4bf", "#ff8a65")


# -- small building blocks -------------------------------------------------------


def section(title: str, t: Theme, end: Any = None) -> Any:
    """Builds a section heading of a panel: ``title`` in small capitals, with ``end`` at the right."""
    return _core.container(
        _core.row([ui.label(title.upper(), size="xs", weight="medium", mono=True, color="text_muted", theme=t),
                   _core.space(width="fill"), end], align="center"),
        padding=(10, spacing.GUTTER, 4, spacing.GUTTER), width="fill")


def type_chip(spec: Any, t: Theme, size: float = 26) -> Any:
    """The icon of a component type on a tint of its role's color, as the Properties header shows it."""
    color = _roles.icon_color(spec, t)
    return _core.container(_icon(spec.icon, size=size * 0.58, color=color), width=size, height=size, center=True,
                           radius=t.radius_sm + 1, bg=alpha(color, 0.14))


def doc_text(text: str, t: Theme, *, size: str = "xs", color: str = "text_muted") -> Any:
    """A component's description: its Markdown ``code`` (and reST ````code````) in the editor's font on a tint."""
    parts = re.split(r"``?([^`]+?)``?", " ".join(text.split()))
    if len(parts) == 1:
        return ui.label(text, size=size, color=color, theme=t)
    spans = [_core.span(part, font="mono", color=t.editor_text, bg=alpha(t.text, 0.1), radius=3, padding=(0, 2))
             if i % 2 else _core.span(part) for i, part in enumerate(parts) if part]
    return _core.rich_text(spans, size=TEXT_SIZES[size], color=t.color(color), width="fill")


def plain_doc(text: str) -> str:
    """A component's description without its Markdown/reST code marks (for tooltips)."""
    return re.sub(r"``?([^`]+?)``?", r"\1", " ".join(text.split()))


def scroll_panel(content: Any, **kwargs: Any) -> Any:
    """A dock panel's scrolling body, with room for the scroll bar so the gutter shows on both sides."""
    return _core.scrollable(_core.container(content, padding=(0, spacing.SCROLLBAR, 0, 0), width="fill"),
                            height="fill", **kwargs)


class Group:
    """Starts a collapsible section of the property grid (see ``properties``)."""

    def __init__(self, title: str) -> None:
        self.title = title


class RowState(NamedTuple):
    """Whether what a property row edits was changed, for its label (see ``prop_row``)."""

    #: It is not the default: the label stands out, and a button to go back shows under the pointer.
    changed: bool = False
    #: The selected controls have different values (the field shows the primary one's).
    mixed: bool = False
    on_reset: Optional[Callable[[], Any]] = None


#: The titles of the rows built while the properties are filtered, by the row's ``id`` (``None``: not filtered).
_titles: Optional[Dict[int, str]] = None


def prop_row(title: str, editor: Any, t: Theme, *, tip: Optional[str] = None, tall: bool = False,
             end: Any = None, lines: int = 1, state: RowState = RowState()) -> Any:
    """A property: its name, then its editor on the same line, or below it at full width when ``tall``
    (lists, tables and text areas). ``end`` goes at the end of a tall row's title line. ``lines`` is how many
    rows of fields the editor stacks (two for a box edited side by side). ``state`` marks it as changed, with a
    button to go back to the default, or as different among the selected controls."""
    label = ui.label(tr(title), size="sm", color="text" if state.changed else "text_muted", wrap=False, theme=t)
    if tip:
        label = ui.tooltip(label, tr(tip), theme=t)
    mixed = ui.tooltip(_icon("equal-not", size=12, color=t.warning),
                       tr("The selected controls have different values here: a change sets all of them"),
                       theme=t) if state.mixed else None
    if tall:
        head = _core.row([label, mixed, _core.space(width="fill"), end], spacing=4, align="center",
                         height=ROW_HEIGHT - 4)
        row = _core.container(_core.column([head, editor], spacing=4, width="fill"), padding=(spacing.ROW_PAD, 0),
                              width="fill")
    else:
        name = _core.container(_core.row([_core.container(label, width="fill", clip=True), mixed], spacing=4,
                                         align="center"), width=LABEL_WIDTH)
        row = _core.container(
            _core.row([name, _core.container(editor, width="fill", height=ROW_HEIGHT * lines + 4 * (lines - 1),
                                             align_y="center")],
                      spacing=spacing.LABEL_GAP, align="center"),
            padding=(spacing.ROW_PAD, 0), width="fill")
    if state.changed and state.on_reset is not None:
        reset = _core.container(ui.icon_button("rotate-ccw", state.on_reset, size="xs",
                                               tooltip=tr("Back to the default"), theme=t),
                                bg=t.panel, radius=t.radius_sm)
        at = _core.row([_core.container(reset, width=LABEL_WIDTH, align_x="end"), _core.space(width="fill")],
                       height=ROW_HEIGHT + 2 * spacing.ROW_PAD - (4 if tall else 0), align="center")
        row = _core.hover(row, at)
    if _titles is not None:
        _titles[id(row)] = f"{title} {tr(title)}".lower()
    return row


def prop_state(d: "Designer", c: Any, prop: Prop) -> RowState:
    """The ``RowState`` of the property ``prop`` of control ``c`` (and of the others selected with it)."""
    form = d.doc.form
    values = [form[n].props.get(prop.name, prop.default) for n in d.edited(c.name) if n is not None]
    changed = any((v or None) != (prop.default or None) for v in values)
    setter = d.prop_setter(c.name, prop)
    return RowState(changed, any(v != values[0] for v in values), lambda: setter(copy.deepcopy(prop.default)))


def style_state(d: "Designer", name: Optional[str], keys: Sequence[str]) -> RowState:
    """The ``RowState`` of the row that edits the style properties ``keys`` of control ``name`` (the form's
    global style when ``None``)."""
    form = d.doc.form
    styles = [form.style if n is None else form[n].style for n in d.edited(name)]
    shown = [[s.get(key) for key in keys] for s in styles]
    return RowState(any(v is not None for row in shown for v in row), any(row != shown[0] for row in shown),
                    lambda: d.reset_style(name, keys))


_HEX = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")


def valid_color(value: Any, t: Theme) -> Optional[str]:
    """``value`` (a theme token or ``#hex``) as a color the renderer takes, or ``None`` while it is not one
    (a half-typed ``#3b8`` or an unknown token)."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        color = t.color(value.strip())
    except (AttributeError, KeyError, TypeError, ValueError):
        return None
    if not isinstance(color, str):
        return None
    return color if color == "transparent" or _HEX.fullmatch(color) else None


def swatch(color: Optional[str], t: Theme, on_press: Any = None, *, selected: bool = False) -> Any:
    """Builds a 16-pixel color square (outlined when ``selected``); a button when ``on_press`` is given."""
    color = valid_color(color, t) if color else None
    box = _core.container(width=16, height=16, bg=color or "transparent", radius=4,
                          border_color=t.text if selected else t.border, border_width=2 if selected else 1)
    if on_press is None:
        return box
    return _core.button(box, on_press, padding=0, bg="transparent", hover_bg="transparent")


def icon_editor(d: "Designer", value: Any, on_change: Callable[[Any], Any], t: Theme, *,
                placeholder: str = "lucide name", size: str = "sm") -> Any:
    """An icon property: its preview (click it to pick from the icon dialog), the name and a "…" button."""
    from ..icons import CODEPOINTS

    name = str(value or "")
    known = name in CODEPOINTS
    preview = _core.button(
        _core.container(_icon(name if known else "circle-dashed", size=14,
                              color=None if known else t.icon_muted), center=True),
        lambda: d.open_icon_picker(name, on_change), padding=0, width=22, height=22, radius=t.radius_sm,
        bg="transparent", hover_bg=t.element_hover, color=t.icon)
    return _core.row([
        ui.tooltip(preview, tr("Choose an icon…"), theme=t),
        ui.input(name, on_change, placeholder=tr(placeholder), size=size, mono=True, theme=t),
        ui.icon_button("ellipsis", lambda: d.open_icon_picker(name, on_change), size="xs",
                       tooltip=tr("Choose an icon…"), theme=t),
    ], spacing=4, align="center")


def editor_for(d: "Designer", prop: Prop, value: Any, on_change: Callable[[Any], Any], key: str, t: Theme) -> Any:
    """The property-grid editor for one property, picked by ``prop.kind``."""
    kind = prop.kind
    if kind == "bool":
        return _core.container(ui.switch(bool(value), on_change, theme=t), width="fill", align_x="end")
    if kind == "number":
        number = None if value in (None, "") else float(value)
        return ui.number_field(number, on_change, min=prop.min, max=prop.max, step=prop.step, width="fill",
                               placeholder=tr("Auto"), theme=t)
    if kind == "choice":
        choices = [str(c) for c in prop.choices]
        if prop_editors.fits_segmented(choices):
            return prop_editors.segmented([(c, c, None) for c in choices], str(value), on_change, t)
        return ui.select(choices, str(value), on_change, width="fill", size="sm", theme=t)
    if kind == "typed":
        return typed_editor(d, prop, value, on_change, key, t)
    if kind == "list" and key not in d.text_editors:
        return list_editor(value, on_change, t)
    if kind == "rows" and key not in d.text_editors:
        return rows_editor(value, on_change, t)
    if kind in ("multiline", "list", "rows"):
        return text_area(d, key, value, on_change, t)
    if kind == "color":
        return prop_color_editor(d, value, on_change, key, t)
    if kind == "icon":
        return icon_editor(d, value, on_change, t)
    if kind in ("file", "folder") or (kind == "text" and is_path_prop(prop)):
        return path_editor(d, prop, value, on_change, t)
    return ui.input("" if value is None else str(value), on_change, size="sm", theme=t)


#: Property names that hold a path even when their kind is plain text (a component from a library, say).
PATH_NAMES = ("path", "file", "source", "src", "directory", "folder", "dir", "cwd", "image", "sound", "sample")
PATH_SUFFIXES = ("_path", "_file", "_dir", "_folder", "_directory", "_image", "_sound")


def is_path_prop(prop: Prop) -> bool:
    """Whether a text property holds a path (by its kind, its name or its label), so it gets a browse button."""
    if prop.kind in ("file", "folder"):
        return True
    name = prop.name.lower()
    label = (prop.label or "").lower()
    return name in PATH_NAMES or name.endswith(PATH_SUFFIXES) or any(w in label.split() for w in ("file", "folder",
                                                                                                    "path"))


def _is_folder(prop: Prop) -> bool:
    if prop.kind in ("file", "folder"):
        return prop.kind == "folder"
    name = prop.name.lower()
    return name in ("directory", "folder", "dir", "cwd") or name.endswith(("_dir", "_folder", "_directory"))


def path_base(d: "Designer") -> Optional[str]:
    """The folder chosen paths are kept relative to: the open project's, else the form's."""
    project = getattr(getattr(d, "projects", None), "project", None)
    if project is not None:
        return str(project.root)
    path = getattr(d.doc, "path", None)
    return str(path.parent) if path else None


def path_editor(d: "Designer", prop: Prop, value: Any, on_change: Callable[[Any], Any], t: Theme) -> Any:
    """A path property: the path as text and a button that opens the system's file (or folder) dialog. A file
    chosen inside the project (or the form's folder) is kept relative to it."""
    accept = str(getattr(prop, "accept", "") or "")
    filters = None
    kind = None
    if accept in ui.inputs.PATH_FILTERS:
        kind = accept
    elif accept:
        extensions = [e.strip(". ") for e in accept.replace(",", " ").split() if e.strip(". ")]
        filters = [(tr("Files"), extensions)] if extensions else None
    elif prop.name in ("source", "image") or prop.name.endswith("_image"):
        kind = "image"
    folder = _is_folder(prop)
    return ui.path_input("" if value is None else str(value), on_change, folder=folder, filters=filters, kind=kind,
                         relative_to=path_base(d), title=tr(prop.title), size="sm", theme=t)


TALL_KINDS = ("multiline", "list", "rows", "typed")


def typed_editor(d: "Designer", prop: Prop, value: Any, on_change: Callable[[Any], Any], key: str, t: Theme) -> Any:
    """The editor of a property of any annotation (``int | None``, ``dict[str, int]``...): its value on one
    line and its items (list items, dict entries) below, like a details panel."""
    import ast

    from . import type_editor

    def change(source: str) -> None:
        try:
            on_change(ast.literal_eval(source))
        except (ValueError, SyntaxError):
            pass  # a form keeps plain values: lists, dicts, numbers, text and None

    kind = type_editor.parse_type(prop.type)
    ctx = type_editor.Context(d, t, drafts=d.__dict__.setdefault("_type_drafts", {}))
    head, items = type_editor.build(kind, _scene_code.literal(value), change, ctx, key)
    if not items:
        return head
    return _core.column([head, type_editor.rows_view(items, t, LABEL_WIDTH)], spacing=4, width="fill")


def _text_toggle(d: "Designer", prop: Prop, key: str, t: Theme) -> Any:
    """For lists and tables: switch between the item editor and plain text."""
    if prop.kind not in ("list", "rows"):
        return None
    as_text = key in d.text_editors
    return ui.icon_button("list" if as_text else "file-text", lambda: d.toggle_text_editor(key), size="xs",
                          tooltip=tr("Edit item by item") if as_text else tr("Edit as text"), theme=t)


def text_area(d: "Designer", key: str, value: Any, on_change: Callable[[Any], Any], t: Theme, height: float = 132) -> Any:
    """Builds a small code-editor text area for a property (a list value is shown one item per line).

    Its id includes the document's revision, so undo and redo reload its text.
    """
    text = value if isinstance(value, str) else "\n".join(map(str, value or []))
    return _core.container(
        ui.editor(f"prop:{key}:{d.doc.revision}", text, on_change=on_change, gutter=False, wrap=True,
                  active_line=False, font_size=12.5, height=height, theme=t),
        width="fill", height=height, border_color=t.border_variant, border_width=1, radius=t.radius_sm, clip=True)


def _items(value: Any) -> List[str]:
    if isinstance(value, str):
        return value.split("\n") if value else []
    return [str(v) for v in (value or [])]


def list_editor(value: Any, on_change: Callable[[str], Any], t: Theme) -> Any:
    """One field per item, with buttons to move and remove it, and Add item at the end."""
    items = _items(value)

    def save(new: List[str]) -> None:
        on_change("\n".join(new))

    def edit(i: int, text: str) -> None:
        save(items[:i] + [text.replace("\n", " ")] + items[i + 1:])

    def move(i: int, step: int) -> None:
        j = i + step
        if 0 <= j < len(items):
            new = list(items)
            new[i], new[j] = new[j], new[i]
            save(new)

    rows: List[Any] = []
    for i, item in enumerate(items):
        rows.append(_core.row([
            _core.container(ui.label(str(i + 1), size="xs", color="text_muted", mono=True, theme=t), width=18),
            ui.input(item, lambda v, i=i: edit(i, v), size="sm", theme=t),
            ui.icon_button("chevron-up", lambda i=i: move(i, -1), size="xs", tooltip=tr("Move up"), disabled=i == 0,
                           theme=t),
            ui.icon_button("chevron-down", lambda i=i: move(i, 1), size="xs", tooltip=tr("Move down"),
                           disabled=i == len(items) - 1, theme=t),
            ui.icon_button("x", lambda i=i: save(items[:i] + items[i + 1:]), size="xs", tooltip=tr("Remove"), theme=t),
        ], spacing=4, align="center"))
    rows.append(ui.button(tr("Add item"), lambda: save(items + [f"{tr('Item')} {len(items) + 1}"]), icon="plus",
                          variant="ghost", size="sm", theme=t))
    return _core.column(rows, spacing=3, width="fill")


CELL_WIDTH = 96.0


def parse_rows(value: Any) -> List[List[str]]:
    """CSV text as rows of cells (the first row is the header), every row as long as the longest."""
    lines = [line for line in str(value or "").splitlines() if line.strip()]
    rows = [[cell.strip() for cell in line.split(",")] for line in lines]
    width = max((len(r) for r in rows), default=0)
    return [r + [""] * (width - len(r)) for r in rows]


def format_rows(rows: List[List[str]]) -> str:
    """Returns ``rows`` as CSV text, one line per row (commas inside cells become spaces); the reverse of
    ``parse_rows``."""
    return "\n".join(", ".join(cell.replace(",", " ").strip() for cell in row) for row in rows)


def rows_editor(value: Any, on_change: Callable[[str], Any], t: Theme) -> Any:
    """A small spreadsheet: the header row, then one row of cells per data row, with add and remove buttons."""
    rows = parse_rows(value) or [[tr("Column") + " 1"]]
    columns = len(rows[0])

    def save(new: List[List[str]]) -> None:
        on_change(format_rows(new))

    def edit(r: int, c: int, text: str) -> None:
        new = [list(row) for row in rows]
        new[r][c] = text
        save(new)

    def add_row() -> None:
        save(rows + [[""] * columns])

    def add_column() -> None:
        save([row + [tr("Column") + f" {columns + 1}" if i == 0 else ""] for i, row in enumerate(rows)])

    def remove_column(c: int) -> None:
        if columns > 1:
            save([row[:c] + row[c + 1:] for row in rows])

    def cell(r: int, c: int) -> Any:
        field = ui.input(rows[r][c], lambda v, r=r, c=c: edit(r, c, v), size="sm", width=CELL_WIDTH,
                         placeholder=tr("Header") if r == 0 else "", theme=t)
        return field if r else _core.container(field, bg=t.element, radius=t.radius_sm)

    gutter = 22.0
    lines: List[Any] = [_core.row([_core.space(width=gutter)] + [
        _core.container(ui.icon_button("x", lambda c=c: remove_column(c), size="xs", tooltip=tr("Remove column"),
                                       disabled=columns == 1, theme=t), width=CELL_WIDTH, align_x="end")
        for c in range(columns)], spacing=4)]
    for r in range(len(rows)):
        start = (_core.container(ui.label(str(r), size="xs", color="text_muted", mono=True, theme=t), width=gutter)
                 if r else _core.container(_icon("heading", size=12, color=t.icon_muted), width=gutter))
        end = (ui.icon_button("x", lambda r=r: save(rows[:r] + rows[r + 1:]), size="xs", tooltip=tr("Remove row"),
                              theme=t)
               if r else _core.space(width=22))
        lines.append(_core.row([start] + [cell(r, c) for c in range(columns)] + [end], spacing=4, align="center"))
    grid = _core.scrollable(_core.column(lines, spacing=3), direction="horizontal", width="fill")
    buttons = _core.row([ui.button(tr("Add row"), add_row, icon="plus", variant="ghost", size="sm", theme=t),
                         ui.button(tr("Add column"), add_column, icon="plus", variant="ghost", size="sm", theme=t)],
                        spacing=4)
    return _core.column([grid, buttons], spacing=4, width="fill")


# -- toolbox ---------------------------------------------------------------------


def press_row(d: "Designer", key: str, label: str, on_press: Callable[[], Any], t: Theme, *, icon: Optional[str] = None,
              selected: bool = False, height: float = spacing.ITEM_HEIGHT, indent: float = 0, start: Any = None, end: Any = None,
              color: Optional[str] = None, on_right_press: Any = None, on_move: Any = None, on_exit: Any = None,
              drop: Optional[str] = None, icon_color: Optional[str] = None, on_double_click: Any = None,
              hover_end: Any = None, field: Any = None) -> Any:
    """A list row that reacts on press (not on click, like ``ui.list_item``), so it can start a drag.

    ``hover_end`` takes the place of ``end`` while the pointer is over the row, and ``field`` (a text field
    renaming it) the place of its label.

    ``icon_color`` paints the icon (a component's role color, see ``roles``) instead of the muted icon color.

    ``drop`` marks where a dragged control would land: a line ``"before"`` or ``"after"`` the
    row, or a frame around it for ``"inside"``.
    """
    text_color = t.color(color) if color else t.text
    row = _core.row([
        _core.space(width=indent) if indent else None,
        start,
        _icon(icon, size=14, color=icon_color or t.icon_muted) if icon else None,
        field if field is not None else
        _core.container(_core.text(label, size=13.5, color=text_color, wrap=False), width="fill", clip=True),
        end,
    ], spacing=6, align="center")
    body = _core.container(row, padding=(0, spacing.GUTTER), width="fill", height=height, align_y="center",
                           bg=t.ghost_selected if selected else None,
                           border_color=t.accent if drop == "inside" else None,
                           border_width=1.5 if drop == "inside" else 0)
    if drop in ("before", "after"):
        line = _core.container(width="fill", height=2, bg=t.accent)
        body = _core.stack([body, _core.container(line, width="fill", height=height,
                                                  align_y="start" if drop == "before" else "end")],
                           width="fill", height=height)

    if not selected:  # highlighted under the pointer by the widget itself: hovering redraws nothing in Python
        body = body.style(hover={"background": t.ghost_hover})
    if field is not None:  # typing its new name: the row itself does nothing
        return body
    row = _core.mouse_area(body, on_press=on_press, on_right_press=on_right_press, on_exit=on_exit,
                           on_move=on_move, on_double_click=on_double_click)
    if hover_end is not None:
        buttons = _core.container(hover_end, padding=(0, 0, 0, 4), bg=t.element_hover, radius=t.radius_sm)
        row = _core.hover(row, _core.container(_core.row([_core.space(width="fill"), buttons], align="center",
                                                         height="fill"),
                                               padding=(0, spacing.GUTTER), width="fill", height=height))
    return row


def toolbox(d: "Designer", t: Theme) -> Any:
    """Builds the toolbox: a search box, the pointer, and the components by category, each of which can be
    picked or dragged onto the form. It is built again only when the search, the picked tool, the
    components or the theme change."""
    key = (_component._token(), t, d.toolbox_query, d.tool, tuple(_components.all_components()))
    cached = d.__dict__.get("_toolbox_drawn")
    if cached is not None and cached[0] == key:
        return cached[1]
    widget = _toolbox(d, t)
    d._toolbox_drawn = (key, widget)
    return widget


def _toolbox(d: "Designer", t: Theme) -> Any:
    query = d.toolbox_query.strip().lower()
    rows: List[Any] = [
        press_row(d, "tool:", tr("Pointer"), d.pick_tool(None), t, icon="mouse-pointer-2", selected=d.tool is None),
    ]
    for category, items in _components.categories().items():
        shown = [c for c in items if not query or query in c.label.lower() or query in tr(c.label).lower()
                 or query in c.type]
        if not shown:
            continue
        rows.append(section(tr(category), t))
        for spec in shown:
            # press and drag onto the form (or a container), or click to pick it and then click on the form
            role = _roles.of(spec)
            rows.append(ui.tooltip(
                press_row(d, f"tool:{spec.type}", tr(spec.label), lambda type_=spec.type: d.press_tool(type_), t,
                          icon=spec.icon, selected=d.tool == spec.type, icon_color=_roles.color(role, t)),
                f"{_roles.name(role)} · {plain_doc(tr(spec.description)) if spec.description else tr(spec.label)}",
                position="right", theme=t))
    if not query:  # a reusable component of your own joins the toolbox once it is created
        rows.append(ui.tooltip(press_row(d, "tool:+component", tr("New component…"), d.new_component, t,
                                         icon="plus", color="text_muted"),
                               tr("A reusable piece for forms and other components, not a window"), position="right",
                               theme=t))
    search = ui.search_input(d.toolbox_query, d.set_toolbox_query, placeholder=tr("Search components…"), size="sm",
                             theme=t)
    return _core.column([
        _core.container(_core.row([_core.container(search, width="fill"), role_legend(t)], spacing=6, align="center"),
                        padding=(spacing.BLOCK, spacing.GUTTER)),
        scroll_panel(_core.column(rows, width="fill", padding=(0, 0, spacing.BLOCK, 0))),
    ], width="fill", height="fill")


def role_legend(t: Theme) -> Any:
    """The palette icon next to the toolbox search: under the pointer it lists what each icon color means."""
    return _core.tooltip(_core.container(_icon("palette", size=14, color=t.icon_muted), padding=4), legend_card(t),
                         position="right", gap=6, bg=t.elevated, border_color=t.border, border_width=1.0,
                         radius=t.radius, shadow=(t.shadow, (0, 2), 8))


def legend_card(t: Theme) -> Any:
    """The legend of the icon colors: a dot, the role's name and what it stands for, one line each."""
    lines = [_core.row([_core.container(width=8, height=8, bg=_roles.color(role, t), radius=4),
                        _core.text(_roles.name(role), size=12.5, color=t.text, wrap=False, width=92),
                        _core.text(_roles.describe(role), size=12, color=t.text_muted, width=280)],
                       spacing=8, align="center")
             for role in _roles.ROLES]
    return _core.container(_core.column([ui.label(tr("Icon colors"), size="xs", weight="semibold",
                                                  color="text_muted", theme=t), *lines], spacing=5), padding=(8, 10))


OUTLINE_ROW = 24
#: The text field that renames a control in the outline.
RENAME_ID = "outline-rename"
OUTLINE_ID = "outline"


def _outline_children(form: Any, parent: Optional[str]) -> List[Any]:
    """The visual children of ``parent`` in the order the outline lists them: the top-most first, like layers in
    a drawing app; flex rows and grids in reading order."""
    children = [c for c in form.children(parent) if _components.spec(c.type).visual]
    holder = form.get(parent) if parent else None
    if holder is not None and _components.spec(holder.type).container in ("flex", "grid"):
        return children
    return children[::-1]


def outline_names(d: "Designer") -> List[str]:
    """The controls in the outline, from top to bottom (the ones in a folded container are not there)."""
    form = d.doc.form
    out: List[str] = []

    def add(parent: Optional[str]) -> None:
        for c in _outline_children(form, parent):
            out.append(c.name)
            if _components.spec(c.type).container is not None and c.name not in d.folded:
                add(c.name)

    add(None)
    return out + [c.name for c in form.controls if not _components.spec(c.type).visual]


def outline(d: "Designer", t: Theme) -> Any:
    """The form's controls as a tree: containers can be folded and get a "+" to add controls inside them."""
    from . import component_view, scene_panel

    doc = d.doc
    form = doc.form
    editor_eye = d.prefs.outline_eye == "editor"
    token = (_component._token(), t)
    drawn = d.__dict__.get("_outline_rows") or {}
    kept: dict = {}  # each control's row, built again only when what it shows changes
    root_end = _core.row([component_view.script_button(d, t),
                          ui.icon_button("plus", lambda: d.open_add_child(None), size="xs",
                                         tooltip=tr("Add a control"), theme=t)], spacing=0)
    scene = getattr(doc, "is_scene", False)
    rows: List[Any] = [press_row(d, "outline:", form.name, d.select_form, t, icon="component" if scene else "app-window",
                                 icon_color=t.accent if scene else None, selected=not doc.selection,
                                 height=OUTLINE_ROW, end=root_end)]

    def add(parent: Optional[str], depth: int) -> None:
        for c in _outline_children(form, parent):  # the non-visual components are listed at the end
            spec = _components.spec(c.type)
            container = spec.container is not None
            folded = c.name in d.folded
            members = None if container else scene_panel.child_members(c.type)  # a component placed here
            opened = c.name in d.members_open
            target = d.outline_target
            drop = target[1] if target is not None and target[0] == c.name else None
            key = (token, id(doc), c.type, c.visible, c.hidden_in_editor, editor_eye, c.locked, folded, depth,
                   doc.is_selected(c.name), drop, bool(members), opened,
                   d.name_buffer if d.renaming == c.name else None)
            hit = drawn.get(c.name)
            row = hit[1] if hit is not None and hit[0] == key else \
                _outline_row(d, c, spec, depth, container, folded, bool(members), opened, drop, editor_eye, t)
            kept[c.name] = (key, row)
            rows.append(row)
            if container and not folded:
                add(c.name, depth + 1)
            if members and opened:
                rows.extend(scene_panel.member_rows(d, c, members, 4 + (depth + 1) * 14 + 20, t))

    add(None, 0)
    d._outline_rows = kept
    tray = [c for c in form.controls if not _components.spec(c.type).visual]
    if tray:  # timers, watchers... belong to the form but have no place on it
        rows.append(_core.container(ui.label(tr("Non-visual"), size="xs", color="text_muted", theme=t),
                                    padding=(6, spacing.GUTTER, 2, spacing.GUTTER + 4), width="fill"))
        for c in tray:
            spec = _components.spec(c.type)
            rows.append(press_row(
                d, f"outline:{c.name}", c.name, lambda n=c.name: d.press_outline(n), t,
                icon=spec.icon, icon_color=_roles.icon_color(spec, t), selected=doc.is_selected(c.name), indent=4,
                height=OUTLINE_ROW,
                start=_core.space(width=20), color=None if c.enabled else "text_muted",
                on_right_press=lambda n=c.name: d.open_outline_menu(n)))
    return scroll_panel(_core.column(rows, width="fill"), id=OUTLINE_ID, on_scroll=d.outline_scrolled)


def _outline_row(d: "Designer", c: Any, spec: Any, depth: int, container: bool, folded: bool, members: bool,
                 opened: bool, drop: Optional[str], editor_eye: bool, t: Theme) -> Any:
    """One control's row in the outline (``outline`` keeps it while what it shows stays the same)."""
    from . import component_view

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
        eye, lock], spacing=0)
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
        icon_color=_roles.icon_color(spec, t), selected=d.doc.is_selected(c.name), indent=4 + depth * 14, start=chevron, height=OUTLINE_ROW,
        end=end, hover_end=buttons, field=field, on_double_click=lambda n=c.name: d.start_rename(n),
        color=None if c.visible and not c.hidden_in_editor else "text_muted",
        on_right_press=lambda n=c.name: d.open_outline_menu(n),
        on_move=lambda _x, y, n=c.name: d.hover_outline(n, y, OUTLINE_ROW),
        on_exit=lambda n=c.name: d.leave_outline(n), drop=drop)

# -- properties ------------------------------------------------------------------


def _position_rows(d: "Designer", c, t: Theme) -> List[Any]:
    """The Position section: where the control is and how big, by its container's rules (free, flex, grid or
    dock), first in the grid like Figma's."""
    from . import layout_panel

    form = d.doc.form
    parent = form.get(c.parent) if c.parent else None
    kind = _layout.kind(parent) if parent is not None else None
    rows: List[Any] = [Group("Position")]
    if parent is not None:
        rows.append(prop_row(tr("Inside"), _core.row([
            ui.button(parent.name, lambda: d.select_from_outline(parent.name), icon=_components.spec(parent.type).icon,
                      variant="ghost", size="sm", theme=t),
            _core.space(width="fill"),
            ui.icon_button("arrow-up-left", lambda: d.move_out(c.name), size="sm",
                           tooltip=tr("Move out of the container"),
                           theme=t),
        ], align="center"), t, tip="The container holding this control"))
    if kind in ("flex", "grid"):
        rows += layout_panel.child_rows(d, c, parent, t, prop_row)
    elif kind == "dock":
        rows.append(_core.container(ui.label(tr("Placed by its dock: change its Side, or the dock's sizes."),
                                             size="xs", color="text_muted", theme=t), padding=(2, 0)))
    else:
        from . import anchor_panel

        rows += anchor_panel.position_rows(d, c, t, prop_row)
    return rows


def _behavior_rows(d: "Designer", c, t: Theme) -> List[Any]:
    """Visible, Enabled and Locked (they join the control's own Behavior group)."""
    return [
        prop_row("Visible", _core.container(ui.switch(c.visible, lambda v: d.set_field(c.name, "visible", v),
                                                      theme=t), width="fill", align_x="end"), t),
        prop_row("Enabled", _core.container(ui.switch(c.enabled, lambda v: d.set_field(c.name, "enabled", v),
                                                      theme=t), width="fill", align_x="end"), t),
        prop_row("Locked", _core.container(ui.switch(c.locked, lambda v: d.set_field(c.name, "locked", v),
                                                     theme=t), width="fill", align_x="end"), t,
                 tip="Locked controls cannot be moved or resized"),
    ]


def _help_button(d: "Designer", name: str, t: Theme) -> Any:
    """The "?" of a control's header: opens its page in the built-in reference (Shift+F1)."""
    return ui.icon_button("book-marked", lambda: d.open_reference(d.help_page_of(name)), size="sm",
                          tooltip=tr("Help"), keys=_keymap.shown_keys("reference"), theme=t)


def control_properties(d: "Designer", t: Theme) -> List[Any]:
    """Returns the property grid rows of the primary selected control: its name, its properties by group, then
    its style and layout rows."""
    c = d.doc.primary
    assert c is not None
    spec = _components.spec(c.type)
    rows: List[Any] = [
        _core.container(_core.row([type_chip(spec, t),
                                   _core.column([_core.row([ui.label(tr(spec.label), weight="semibold", theme=t),
                                                            ui.label(c.name, size="xs", mono=True, color="text_muted",
                                                                     wrap=False, theme=t)],
                                                           spacing=8, align="center"),
                                                 doc_text(tr(spec.description), t)],
                                                width="fill"),
                                   _help_button(d, c.name, t)],
                                  spacing=10, align="center"), padding=spacing.HEADER_PADDING, width="fill"),
        # inset like the rows inside the sections below, so every label and field lines up
        _core.container(prop_row("Name", ui.input(d.name_buffer, d.set_name_buffer, on_submit=d.commit_name, size="sm",
                                                  mono=True, theme=t), t,
                                 tip="Press Enter to rename (handlers are renamed too)"), padding=(0, spacing.GUTTER),
                        width="fill"),
    ]
    from . import layout_panel

    auto = spec.visual and layout_panel.is_auto(c)
    if spec.visual:  # where it is and how big comes first, like Figma's
        rows.extend(_position_rows(d, c, t))
    if auto:
        rows.append(Group("Auto layout"))
        rows.extend(layout_panel.auto_layout_rows(d, c, t, prop_row))
    groups: dict = {}
    for prop in spec.props:
        if auto and prop.name in layout_panel.EDITED:
            continue
        groups.setdefault(prop.group, []).append(prop)
    # the binding and validation rows join the control's Data group (or make one)
    data = data_rows(d, c, t) if not getattr(d.doc, "is_scene", False) else []
    for group, props in groups.items():
        rows.append(Group(group))
        for prop in props:
            value = c.props.get(prop.name, prop.default)
            key = f"{c.name}.{prop.name}"
            rows.append(prop_row(prop.title, editor_for(d, prop, value, d.prop_setter(c.name, prop), key, t), t,
                                 tip=_help.prop_doc(c.type, prop.name) or None, tall=prop.kind in TALL_KINDS,
                                 end=_text_toggle(d, prop, key, t), state=prop_state(d, c, prop)))
        if group == "Data":
            rows.extend(data)
            data = []
    if data:
        rows += [Group("Data"), *data]
    if not spec.visual:  # it draws nothing: no style, animations or position, only whether it runs
        return rows + ([] if "Behavior" in groups else [Group("Behavior")]) + [prop_row(
            "Enabled", _core.container(ui.switch(c.enabled, lambda v: d.set_field(c.name, "enabled", v), theme=t),
                                       width="fill", align_x="end"), t,
            tip="A disabled component raises no events")]
    rows += [Group("Behavior"), *_behavior_rows(d, c, t)]
    rows.extend(style_rows(d, c.name, c.style, t))
    from . import motion_panel

    rows.extend(motion_panel.effect_rows(d, c, t))
    rows.extend(motion_panel.animation_rows(d, c, t))
    return rows


def data_rows(d: "Designer", c, t: Theme) -> List[Any]:
    """The binding rows of a control's Data section: the field of ``form.data`` it is bound to and its
    validation rules (empty when it cannot be bound)."""
    from . import binding

    prop = binding.bound_prop(c.type)
    if prop is None:
        return []
    doc = d.doc
    two_way = binding.two_way(c.type)
    hint = (tr("The field of form.data this control shows and edits ({prop})", prop=prop) if two_way else
            tr("The field of form.data, or a Python expression over its fields, this control shows ({prop})",
               prop=prop))
    rows: List[Any] = [prop_row(
        "Bind to", ui.input(c.bind, lambda v: doc.set_bind(c.name, v), size="sm", mono=True,
                            placeholder="customer.name" if two_way else 'f"{first} {last}"', theme=t), t, tip=hint)]

    def number(rule: str, title: str, tip: str, integer: bool = True) -> Any:
        def set_value(text: str) -> None:
            text = text.strip()
            try:
                value = (int(text) if integer else float(text)) if text else None
            except ValueError:
                return
            doc.set_rule(c.name, rule, value)
        current = c.rules.get(rule)
        shown = "" if current is None else (f"{current:g}" if isinstance(current, float) else str(current))
        return prop_row(title, ui.input(shown, set_value, size="sm", mono=True, placeholder=tr("none"), theme=t), t,
                        tip=tr(tip))

    for rule in binding.rules_for(c.type):
        if rule == "required":
            tip = ("The box must be checked (to accept terms, for example)" if c.type in ("checkbox", "switch")
                   else "The value cannot be empty")
            rows.append(prop_row("Required", _core.container(
                ui.switch(bool(c.rules.get("required")), lambda v: doc.set_rule(c.name, "required", v), theme=t),
                width="fill", align_x="end"), t, tip=tr(tip)))
        elif rule == "min_length":
            rows.append(number("min_length", "Minimum length", "Fewest characters allowed"))
        elif rule == "max_length":
            rows.append(number("max_length", "Maximum length", "Most characters allowed"))
        elif rule == "pattern":
            rows.append(prop_row("Pattern", ui.input(c.rules.get("pattern", ""),
                                                     lambda v: doc.set_rule(c.name, "pattern", v), size="sm",
                                                     mono=True, placeholder=r"[^@]+@[^@]+\.\w+", theme=t), t,
                                 tip=tr("A regular expression the whole text must match")))
        elif rule == "min":
            rows.append(number("min", "Minimum", "Smallest value allowed", integer=False))
        elif rule == "max":
            rows.append(number("max", "Maximum", "Largest value allowed", integer=False))
        elif rule == "message":
            rows.append(prop_row("Message", ui.input(c.rules.get("message", ""),
                                                     lambda v: doc.set_rule(c.name, "message", v), size="sm",
                                                     placeholder=tr("built-in message"), theme=t), t,
                                 tip=tr("Shown instead of the built-in message when a rule fails (@key translates "
                                        "it)")))
    return rows


def shared_props(specs: Sequence[Any]) -> List[Prop]:
    """The properties every one of ``specs`` has with the same kind and choices, as the first one lists them."""
    first, *others = specs
    tables = [{p.name: p for p in spec.props} for spec in others]
    return [prop for prop in first.props
            if all(prop.name in table and table[prop.name].kind == prop.kind
                   and tuple(table[prop.name].choices) == tuple(prop.choices) for table in tables)]


#: Properties that say what one control is about, left out when several are edited at once.
_OWN_KINDS = ("list", "rows", "multiline", "typed")


def multi_properties(d: "Designer", t: Theme) -> List[Any]:
    """Returns the property grid rows shown when several controls are selected: the tools that line them up,
    their position and size, and the properties and style they share. A change sets all of them, in one undo step;
    the fields show the values of the primary control, and the ones that differ are marked."""
    from . import anchor_panel, motion_panel

    doc = d.doc
    controls = doc.selected
    specs = [_components.spec(c.type) for c in controls]
    primary = doc.primary
    assert primary is not None
    counts = Counter(tr(spec.label) for spec in specs)
    summary = ", ".join(f"{n} × {label}" for label, n in counts.most_common())
    rows: List[Any] = [_core.container(_core.column([
        ui.label(tr("{count} controls selected", count=len(controls)), weight="semibold", theme=t),
        ui.label(summary, size="xs", color="text_muted", theme=t),
    ], spacing=2), padding=spacing.HEADER_PADDING)]
    names = [c.name for c in controls]
    drawn = [c for c, spec in zip(controls, specs) if spec.visual]

    def tools(items: Sequence[Any]) -> Any:
        return _core.row([_core.space(width="fill") if item is None else
                          ui.icon_button(item[0], item[1], size="sm", tooltip=tr(item[2]), theme=t)
                          for item in items], spacing=0, align="center", width="fill")

    def field(key: str, tag: str) -> Any:
        return prop_editors.number(round(getattr(primary, key)), lambda v: doc.set_fields(
            [c.name for c in drawn if not _layout.managed(doc.form, c)], key, v), t, tag=tag)

    def state(*keys: str) -> RowState:
        return RowState(mixed=any(getattr(c, key) != getattr(primary, key) for key in keys for c in drawn))

    if drawn:
        edges = [(icon, lambda e=edge: d.align(e), tip) for icon, edge, tip in anchor_panel.ALIGN_TOOLS]
        rows += [
            Group("Position"),
            prop_row("Align", tools([*edges[:3], None, *edges[3:]]), t, tip="Line them up with each other"),
            prop_row("Distribute", tools([
                ("align-horizontal-distribute-center", lambda: d.distribute("horizontal"), "Distribute horizontally"),
                ("align-vertical-distribute-center", lambda: d.distribute("vertical"), "Distribute vertically"),
                ("move-horizontal", lambda: d.center("horizontal"), "Center in form horizontally"), None,
                ("move-vertical", lambda: d.center("vertical"), "Center in form vertically"),
                ("stretch-horizontal", lambda: d.same_size("width"), "Same width"),
                ("stretch-vertical", lambda: d.same_size("height"), "Same height")]), t,
                tip="Even gaps, center and same size"),
            prop_row("Position", prop_editors.pair(field("x", "X"), field("y", "Y")), t, state=state("x", "y")),
            prop_row("Size", prop_editors.pair(field("width", "W"), field("height", "H")), t,
                     state=state("width", "height")),
        ]
    spec = _components.spec(primary.type)
    others = [s for c, s in zip(controls, specs) if c is not primary]
    groups: dict = {}
    for prop in shared_props([spec, *others]):
        if prop.kind not in _OWN_KINDS:
            groups.setdefault(prop.group, []).append(prop)
    for group, props in groups.items():
        rows.append(Group(group))
        for prop in props:
            rows.append(prop_row(prop.title, editor_for(d, prop, primary.props.get(prop.name, prop.default),
                                                        d.prop_setter(primary.name, prop),
                                                        f"{primary.name}.{prop.name}", t), t,
                                 tip=_help.prop_doc(primary.type, prop.name) or None, state=prop_state(d, primary, prop)))
    rows.append(Group("Behavior"))
    for title, key in (("Visible", "visible"), ("Enabled", "enabled"), ("Locked", "locked")):
        values = [getattr(c, key) for c in controls]
        rows.append(prop_row(title, _core.container(
            ui.switch(getattr(primary, key), lambda v, key=key: doc.set_fields(names, key, v), theme=t),
            width="fill", align_x="end"), t, state=RowState(mixed=len(set(values)) > 1)))
    if len(drawn) == len(controls):
        rows.extend(style_rows(d, primary.name, primary.style, t))
        rows.extend(motion_panel.effect_rows(d, primary, t))
    return rows


#: The form's writing directions as the Direction row shows them.
DIRECTIONS = {"auto": "Auto (language)", "ltr": "Left to right", "rtl": "Right to left"}


def _direction_of(label: str) -> str:
    return next((key for key, text in DIRECTIONS.items() if text == label or tr(text) == label), "auto")


def form_properties(d: "Designer", t: Theme) -> List[Any]:
    """Returns the property grid rows of the form itself: window, look (theme, accent, background, style...)
    and designer settings."""
    form = d.doc.form

    def setter(key: str, cast: Callable[[Any], Any] = lambda v: v):
        return lambda v: d.set_form(key, cast(v))

    accent_row = _core.row([swatch(color, t, lambda c=color: d.set_form("accent", c), selected=form.accent == color)
                            for color in ACCENTS]
                           + [ui.icon_button("x", lambda: d.set_form("accent", None), size="xs",
                                             tooltip=tr("Theme default"), theme=t)], spacing=6, align="center")
    return [
        _core.container(_core.row([_icon("app-window", size=16, color=t.accent),
                                   ui.label(tr("Form"), weight="semibold", theme=t)], spacing=10, align="center"),
                        padding=spacing.HEADER_PADDING),
        Group("Window"),
        prop_row("Name", ui.input(form.name, setter("name"), size="sm", mono=True, theme=t), t),
        prop_row("Title", ui.input(form.title, setter("title"), size="sm", theme=t), t),
        prop_row("Size", prop_editors.pair(
            prop_editors.number(form.width, setter("width", float), t, min=120, tag="W", tip="Width"),
            prop_editors.number(form.height, setter("height", float), t, min=80, tag="H", tip="Height")), t),
        prop_row("Resizable", _core.container(ui.switch(form.resizable, setter("resizable"), theme=t), width="fill",
                                              align_x="end"), t),
        prop_row("Direction", ui.select([tr(v) for v in DIRECTIONS.values()],
                                        tr(DIRECTIONS.get(form.direction, DIRECTIONS["auto"])),
                                        lambda label: d.set_form("direction", _direction_of(label)), width="fill",
                                        size="sm", theme=t), t),
        Group("Look"),
        prop_row("Theme", ui.select(themes.names(), form.theme, setter("theme"), width="fill", size="sm", theme=t), t),
        prop_row("Accent", accent_row, t),
        prop_row("Custom accent", prop_color_editor(d, form.accent, setter("accent", lambda v: v or None),
                                                    "form.accent", t), t),
        prop_row("Background", prop_color_editor(d, form.background, setter("background", lambda v: v or None),
                                                 "form.background", t, placeholder="theme default"), t),
        prop_row("Corner radius", prop_editors.number(form.radius, setter("radius", float), t, min=0, max=24,
                                                      suffix="px", placeholder=tr("Auto"), start=6), t),
        prop_row("Font size", prop_editors.number(form.font_size, setter("font_size", float), t, min=8, max=32,
                                                  suffix="px"), t),
        *style_rows(d, None, form.style, t, fields=_global_fields()),
        Group("Designer"),
        prop_row("Grid size", prop_editors.number(form.grid, setter("grid", int), t, min=2, max=64, suffix="px"), t),
    ]


def _global_fields() -> Any:
    from .styling import GLOBAL_FIELDS

    return GLOBAL_FIELDS


def properties(d: "Designer", t: Theme) -> Any:
    """The property grid: a header, then one collapsible box per group of properties."""
    global _titles
    query = d.prop_query.strip().lower()
    titles: Dict[int, str] = {}
    _titles = titles if query else None
    try:
        grid = _grid(d, t, query, titles)
        if getattr(d.doc, "is_scene", False) and not d.doc.selection:  # the component's own panel has few rows
            return grid
        return _core.column([_filter_box(d, t), grid], width="fill", height="fill")
    finally:
        _titles = None


def _filter_box(d: "Designer", t: Theme) -> Any:
    return _core.container(ui.search_input(d.prop_query, d.set_prop_query, placeholder=tr("Search properties…"),
                                           size="sm", theme=t), padding=(spacing.BLOCK, spacing.GUTTER, 0, spacing.GUTTER))


def _matching(groups: List[Any], query: str, titles: Dict[int, str]) -> List[Any]:
    """The sections of the property grid with a row whose name has ``query``, or all of a section named so."""
    out = []
    for title, items in groups:
        if query not in title.lower() and query not in tr(title).lower():
            items = [row for row in items if query in titles.get(id(row), "")]
        if items:
            out.append((title, items))
    return out


def _grid(d: "Designer", t: Theme, query: str, titles: Dict[int, str]) -> Any:
    if len(d.doc.selection) > 1:
        rows = multi_properties(d, t)
    elif d.doc.primary is not None:
        rows = control_properties(d, t)
    else:
        rows = form_properties(d, t)
    if getattr(d.doc, "is_scene", False):  # component mode: the component itself, and bindings
        from . import scene_panel

        rows = scene_panel.properties(d, t, rows)
    head: List[Any] = []
    groups: List[Any] = []
    current: Optional[List[Any]] = None
    for row in rows:
        if isinstance(row, Group):  # a title seen before adds to that section (Behavior comes from two places)
            found = next((g for g in groups if g[0] == row.title), None)
            if found is None:
                found = (row.title, [])
                groups.append(found)
            current = found[1]
        elif current is not None:
            current.append(row)
        else:
            head.append(row)
    if query:
        groups = _matching(groups, query, titles)
        if not groups:
            return ui.empty_state(tr("No property matches"), tr("Try another word, or clear the search."),
                                  icon="search-x", theme=t)
    sections = [(title, tr(title), _core.column(items, width="fill", spacing=spacing.ROW_GAP))
                for title, items in groups]
    body = ui.accordion(sections, open={title for title, _ in groups} - (set() if query else d.collapsed_sections),
                        on_toggle=d.toggle_section, icons=SECTION_ICONS, padding=spacing.GROUP_PADDING, theme=t)
    top = _core.column(head, width="fill", spacing=spacing.ROW_GAP, padding=(0, 0, spacing.ROW_GAP * 2, 0))
    return scroll_panel(_core.column([top, _core.container(body, padding=(0, 0, 16, 0), width="fill")],
                                     width="fill"))


# -- events ----------------------------------------------------------------------


def events(d: "Designer", t: Theme) -> Any:
    """Builds the Events panel for the selected control (or the form): each event with its handler and buttons
    to edit or disconnect it, the built-in events first and the custom ones (of a ``pz.Component``, or the
    ones a component being designed declares) in a section of their own."""
    doc = d.doc
    target = None if len(doc.selection) != 1 else doc.selection[0]
    if len(doc.selection) > 1:
        return ui.empty_state(tr("Select one control"), tr("Events belong to a single control or to the form."),
                              icon="zap", theme=t)
    owner, wired = doc.owner(target)
    control = doc.form.get(target) if target else None
    spec = _components.spec(control.type) if control is not None else None
    icon = spec.icon if spec is not None else "app-window"
    kind = tr(spec.label) if spec is not None else tr("Component") if getattr(doc, "is_scene", False) else tr("Form")
    head = _core.container(_core.row([_icon(icon, size=16, color=_roles.icon_color(spec, t) if spec else t.accent),
                                      _core.column([ui.label(owner, weight="semibold", mono=True, theme=t),
                                                    ui.label(kind, size="xs", color="text_muted", theme=t)],
                                                   width="fill"),
                                      _help_button(d, control.name, t) if control is not None else None],
                                     spacing=10, align="center"),
                           padding=spacing.HEADER_PADDING, width="fill")
    cls = _component.find(control.type) if control is not None else None
    described = dict(cls.__events__) if cls is not None else {}
    custom = [e for e in doc.events_of(target) if cls is not None and e in spec.events]

    def row(event: str) -> Any:
        handler = wired.get(event)
        doc_text = described.get(event) or _help.event_doc(event, owner, control.type if control is not None
                                                            else None)
        name = ui.label(handler or "—", size="sm", mono=True, color="text_accent" if handler else "text_muted",
                        wrap=False, theme=t)
        actions = _core.row([
            ui.icon_button("code", lambda: d.edit_event(target, event), size="xs",
                           tooltip=tr("Edit code") if handler else tr("Create handler"), theme=t),
            ui.icon_button("unlink", lambda: d.unwire(target, event), size="xs", tooltip=tr("Disconnect"),
                           theme=t) if handler else None,
        ], spacing=2)
        return ui.tooltip(_core.mouse_area(
            _core.container(_core.row([
                _core.container(ui.label(event, size="sm", color="text_muted", wrap=False, theme=t), width=LABEL_WIDTH,
                                clip=True),
                _core.container(name, width="fill", clip=True),
                actions,
            ], spacing=spacing.LABEL_GAP, align="center"), padding=(spacing.ROW_PAD, 0), width="fill",
                height=ROW_HEIGHT + 2 * spacing.ROW_PAD, align_y="center",
                radius=t.radius_sm, bg=alpha(t.accent, 0.08) if d.editing and d.editing[0] == handler else None),
            on_double_click=lambda: d.edit_event(target, event)), doc_text.replace("``", ""), position="left",
            theme=t)

    builtin = [row(e) for e in doc.events_of(target) if e not in custom]
    builtin.append(_core.container(ui.label(tr("Double-click an event, or a control on the form, to write its code."),
                                            size="xs", color="text_muted", theme=t), padding=(6, 0)))
    sections = [("events:builtin", tr("Built-in events"), _core.column(builtin, width="fill",
                                                                       spacing=spacing.ROW_GAP))]
    if getattr(doc, "is_scene", False) and target is None:  # the events the component being designed raises
        from . import scene_panel

        rows = scene_panel.custom_event_rows(d, t)
        sections.append(("events:custom", f"{tr('Custom events')} ({len(doc.custom_events)})",
                         _core.column(rows, width="fill", spacing=8)))
    elif custom:
        sections.append(("events:custom", f"{tr('Custom events')} ({len(custom)})",
                         _core.column([row(e) for e in custom], width="fill", spacing=spacing.ROW_GAP)))
    body = ui.accordion(sections, open={key for key, _, _ in sections} - d.collapsed_sections,
                        on_toggle=d.toggle_section, icons={"events:builtin": "zap", "events:custom": "sparkles"},
                        padding=spacing.GROUP_PADDING, theme=t)
    # the same insets as the property grid, so both docks line up
    return scroll_panel(_core.column([head, _core.container(body, padding=(0, 0, 16, 0), width="fill")],
                                     width="fill"))


# -- style -----------------------------------------------------------------------


def _choice_editor(options: Any, value: str, on_change: Callable[[str], Any], t: Theme) -> Any:
    """A drop-down of ``options`` (values) shown translated; ``""`` reads "Default"."""
    labels = {(tr(o.capitalize()) if o else tr("Default")): o for o in options}
    current = next((label for label, o in labels.items() if o == value), tr("Default"))
    return ui.select(list(labels), current, lambda label: on_change(labels.get(label, "")), width="fill", size="sm",
                     theme=t)


#: Icons of the alignment choices, by field: start, center, end.
ALIGN_ICONS = {
    "align_x": ("align-start-vertical", "align-center-vertical", "align-end-vertical"),
    "align_y": ("align-start-horizontal", "align-center-horizontal", "align-end-horizontal"),
}


def _style_choice_editor(field: Any, value: str, on_change: Callable[[str], Any], t: Theme) -> Any:
    """On/off/default and alignments side by side; longer lists of choices as a drop-down."""
    icons = ALIGN_ICONS.get(field.key)
    if icons:
        choices = [("", prop_editors.segment_label(""), None)]
        choices += [(c, prop_editors.choice_label(c), i) for c, i in zip(field.choices[1:], icons)]
        return prop_editors.segmented(choices, value, on_change, t)
    if prop_editors.fits_segmented(field.choices):
        return prop_editors.segmented([(c, prop_editors.segment_label(c), None) for c in field.choices], value,
                                      on_change, t)
    return _choice_editor(field.choices, value, on_change, t)


#: Size of the floating color picker card (for placing it inside the window).
PICKER_WIDTH = 290.0
PICKER_HEIGHT = 520.0


PROP_PICKER = "prop:"  # the key prefix of a color picker opened from a property (not a Style row)


def prop_color_editor(d: "Designer", value: Any, on_change: Callable[[Any], Any], key: str, t: Theme,
                      placeholder: str = "token or #hex") -> Any:
    """A color property: its swatch (click it for the color picker) and the token or ``#hex`` as text.

    Text that is not a color yet (``#`` while typing) leaves the swatch empty."""
    from .runtime import theme_for
    from .styling import _using

    picker = PROP_PICKER + key
    d.picker_targets[picker] = (value, on_change)
    ft = theme_for(d.doc.form)
    with _using(ft):
        box = ui.color_swatch(valid_color(value, ft) or "transparent", size=18,
                              on_press=lambda: d.toggle_color_picker(None, picker))
    return _core.row([box, ui.input(str(value or ""), on_change, placeholder=tr(placeholder), size="sm",
                                    mono=True, theme=t)], spacing=6, align="center")


def color_popover(d: "Designer", t: Theme) -> Any:
    """The color picker of the Style row or color property that is open, as a floating card (like the context
    menu)."""
    from .runtime import theme_for
    from .styling import picked, shadow_parts, shadow_value, unpicked

    assert d.color_picker is not None
    name, key = d.color_picker
    form = d.doc.form
    if key.startswith(PROP_PICKER):
        target_prop = d.picker_targets.get(key)
        if target_prop is None:
            return None
        current, change = target_prop
        ft = theme_for(form)
        return ui.ColorPicker(value=unpicked(valid_color(current, ft), ft, ft.accent), gradients=False, masks=False,
                              on_change=lambda e: change(picked(e.value) or ""), key=f"picker:{key}")
    target = form if name is None else form.get(name)
    if target is None:
        return None
    style = target.style
    if key == "background":
        value: Any = style.get("background")

        def pick(v: Any) -> None:
            d.set_style_value(name, "background", picked(v))
    elif key == "shadow":
        color, x, y, blur = shadow_parts(style.get("shadow"))
        value = color

        def pick(v: Any) -> None:
            d.set_style_value(name, "shadow", shadow_value(picked(v) or "", x, y, blur))
    elif key in ("glow", "bloom", "glass"):
        from . import motion

        if key == "glass":
            _on, value, strength = motion.glass_parts(style.get("glass"))

            def pick(v: Any) -> None:
                d.set_style_value(name, "glass", motion.glass_value(True, picked(v) or "", strength))
        else:
            value, size = motion.glow_parts(style.get(key), 12.0 if key == "glow" else 0.6)

            def pick(v: Any) -> None:
                d.set_style_value(name, key, motion.glow_value(picked(v) or "", size))
    else:
        value = style.get(key)

        def pick(v: Any) -> None:
            d.set_style(name, key, picked(v))
    fill = key == "background"
    ft = theme_for(form)
    # the picker is already a card: it floats as it is, and a click outside closes it
    return ui.ColorPicker(value=unpicked(value, ft, ft.accent), gradients=fill, masks=fill,
                          on_change=lambda e: pick(e.value), key=f"picker:{name}:{key}")


def _swatch(d: "Designer", name: Optional[str], key: str, value: Any) -> Any:
    from .runtime import theme_for
    from .styling import _using, clean

    ft = theme_for(d.doc.form)
    shown = clean({"background": value}, ft) if value else None
    with _using(ft):
        return ui.color_swatch(shown.get("background") if shown else "transparent", size=18,
                               on_press=lambda: d.toggle_color_picker(name, key))


def _color_editor(d: "Designer", name: Optional[str], key: str, value: Any, on_change: Callable[[str], Any],
                  t: Theme, placeholder: str = "token or #rrggbbaa") -> Any:
    return _core.row([_swatch(d, name, key, value),
                      ui.input(str(value or ""), on_change, placeholder=tr(placeholder), size="sm", mono=True, theme=t)],
                     spacing=6, align="center")


def _color_rows(d: "Designer", name: Optional[str], key: str, title: str, value: Any, on_change: Callable[[Any], Any],
                t: Theme, *, tip: Optional[str] = None, placeholder: str = "token or #rrggbbaa") -> List[Any]:
    return [prop_row(title, _color_editor(d, name, key, value, on_change, t, placeholder), t, tip=tip)]


def _background_rows(d: "Designer", name: Optional[str], value: Any, t: Theme) -> List[Any]:
    from .styling import describe, picked

    def pick(v: Any) -> None:
        d.set_style_value(name, "background", picked(v))

    summary = _core.row([
        _swatch(d, name, "background", value),
        _core.button(ui.label(tr(describe(value)), size="sm", color="text" if value else "text_muted", theme=t),
                     lambda: d.toggle_color_picker(name, "background"), bg="transparent", hover_bg=t.element_hover,
                     padding=(2, 6), width="fill"),
        ui.icon_button("x", lambda: d.set_style_value(name, "background", None), size="xs", tooltip=tr("No background"),
                       theme=t) if value else _core.space(width=0),
    ], spacing=6, align="center")
    return [prop_row("Background", summary, t, tip="A color, a gradient or a masked fill: click to pick",
                     state=style_state(d, name, ("background",)))]


def style_rows(d: "Designer", name: Optional[str], style: dict, t: Theme, *, fields: Any = None) -> List[Any]:
    """The style sections, like Figma's: Text, Fill, Border and Spacing (see ``style_panel``).

    ``name`` is the control being edited, or ``None`` for the form's global style; ``fields`` limits them to
    some style properties (``styling.GLOBAL_FIELDS`` for the form).
    """
    from . import style_panel

    keys = None if fields is None else {f.key for f in fields}
    return style_panel.sections(d, name, style, t, prop_row, Group, keys=keys)
