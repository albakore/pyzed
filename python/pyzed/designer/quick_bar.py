"""The quick bar: what is done most to the selection, floating next to it on the canvas.

It goes over the selected control (or under it, where there is no room) and follows it while the canvas
moves, always at its own size: the board places it (``_core.board(floating=...)``). With one control it
changes its type, its main choices (a button's variant, a heading's level), its color and its icon, opens
its code and duplicates or groups it; with several it aligns, distributes and groups them. **⋯** opens the
context menu with everything else.

It goes away while something is dragged, placed or measured, so it never covers what is being moved.
**View → Canvas → Quick bar** turns it off.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, NamedTuple, Optional, Tuple

from .. import _core, ui
from ..icons import icon as _icon
from ..theme import Theme
from . import components as _components
from . import keymap as _keymap
from . import layout as _layout
from . import roles as _roles
from .locale import tr
from .model import Control
from .text_edit import spots

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

Rect = Tuple[float, float, float, float]

#: The controls one can turn into another without starting again: the same job, drawn another way.
FAMILIES: Tuple[Tuple[str, ...], ...] = (
    ("button", "split_button", "link"),
    ("label", "heading", "markdown", "badge", "chip", "link"),
    ("input", "text_area", "search", "number", "tag_input"),
    ("checkbox", "switch"),
    ("select", "radio", "segmented", "list_box", "toggle_group"),
    ("slider", "number", "progress", "progress_ring", "gauge", "rating", "knob", "fader"),
    ("panel", "card", "group_box", "row", "column", "grid"),
    ("date_picker", "date_range", "calendar", "time_picker"),
    ("chart", "line_chart"),
    ("image", "image_viewer", "svg"),
    ("tabs", "segmented", "stepper", "breadcrumbs", "pagination"),
)
#: The choice properties worth a place in the bar, the most telling first.
CHOICES = ("variant", "level", "kind", "direction", "mode", "tint", "size", "fit")
#: How many of them fit.
MAX_CHOICES = 2
#: Space between the bar and the control, and what a tag or a grip between them takes.
GAP = 10.0
TAG_ROOM = 24.0


class QuickBar(NamedTuple):
    """The bar, what it goes next to (in form coordinates) and the space it leaves over and under it."""

    widget: Any
    area: Rect
    gap: Tuple[float, float]


def types_for(type_: str) -> List[str]:
    """The types a control of ``type_`` can be turned into, itself included; empty when there is none."""
    out: List[str] = []
    for family in FAMILIES:
        if type_ in family:
            out += [other for other in family if other not in out and _components.is_known(other)]
    return out if len(out) > 1 else []


def shown_for(d: "Designer") -> List[Control]:
    """The controls the bar is for: the selection, unless something else is going on."""
    if not d.prefs.quick_bar or d.drag is not None or d.tool or d.carry is not None and d.carry.moved \
            or d.tab_order_mode or d.measures:
        return []
    return [c for c in d.doc.selected if _components.spec(c.type).visual and d.on_canvas(c)]


def quick_bar(d: "Designer", rects: dict, t: Theme, *, tag_under: bool = True) -> Optional[QuickBar]:
    """The bar of the selection, or ``None`` when it does not show. ``tag_under`` says where the size tag of the
    selected control is, to leave it in sight. While a text is written it is the one of the text."""
    if d.text_editor.active and d.prefs.quick_bar:
        from .text_bar import text_bar

        return text_bar(d, rects, t)
    picked = [c for c in shown_for(d) if c.name in rects]
    if not picked:
        return None
    boxes = [rects[c.name] for c in picked]
    x, y = min(b[0] for b in boxes), min(b[1] for b in boxes)
    area = (x, y, max(b[0] + b[2] for b in boxes) - x, max(b[1] + b[3] for b in boxes) - y)
    single = len(picked) == 1
    grip = any(name == c.name for c in picked for name, _x, _y in d.shown_grips.get(id(d.doc), []))
    over = GAP + (TAG_ROOM if grip or (single and not tag_under) else 0)
    under = GAP + (TAG_ROOM if single and tag_under else 0)
    items = _single(d, picked[0], t) if single else _several(d, picked, t)
    return QuickBar(_bar(items, t), area, (over, under))


def _bar(groups: List[List[Any]], t: Theme) -> Any:
    line = _core.container(width=1, height=16, bg=t.border)
    row: List[Any] = []
    for group in groups:
        found = [item for item in group if item is not None]
        if found:
            row += [line, *found] if row else found
    content = _core.focus_group(_core.row(row, spacing=2, align="center"), axis="horizontal")
    return _core.container(content, padding=3, radius=t.radius + 2, bg=t.elevated, border_color=t.border,
                           border_width=1, shadow=(t.shadow, (0, 4), 14))


def _tool(d: "Designer", icon: str, action: Any, tip: str, t: Theme, *, command: Optional[str] = None,
          shortcut: Optional[str] = None, **options: Any) -> Any:
    return ui.icon_button(icon, action, size="sm", tooltip=tr(tip), theme=t,
                          keys=_keymap.shown_keys(command) if command else shortcut, **options)


def _menu(d: "Designer", id_: str, button: Any, items: List[Any], t: Theme, width: float = 190) -> Any:
    """``button`` with the menu ``id_`` of the bar under it when it is the one open."""
    content = ui.menu(items, width=width, max_height=360, theme=t) if d.quick_menu == id_ else None
    return _core.popup(button, content, on_dismiss=d.close_quick_menu, gap=6, modal=True)


def _drop(d: "Designer", id_: str, label: str, t: Theme, tip: str, start: Any = None) -> Any:
    """A button of the bar that opens the menu ``id_``: its label and a chevron."""
    text = _core.row([start, _core.text(label, size=12.5, color=t.text, wrap=False),
                      _icon("chevron-down", size=11, color=t.icon_muted)], spacing=5, align="center")
    opened = d.quick_menu == id_
    button = _core.button(_core.container(text, height="fill", align_y="center"), lambda: d.toggle_quick_menu(id_),
                          padding=(0, 6), height=24, radius=t.radius_sm,
                          bg=t.ghost_selected if opened else "transparent", hover_bg=t.ghost_hover)
    return button if opened else ui.tooltip(button, tr(tip), theme=t)


def _single(d: "Designer", c: Control, t: Theme) -> List[List[Any]]:
    """The bar of one control."""
    spec = _components.spec(c.type)
    name = c.name
    kind = _core.row([_icon(spec.icon, size=13, color=_roles.icon_color(spec, t)),
                      _core.text(tr(spec.label), size=12.5, color=t.text, wrap=False)], spacing=6, align="center")
    kinds = types_for(c.type)
    head: Any = _core.container(kind, padding=(0, 6), height=24, align_y="center")
    if c.locked:
        return [[head], [_tool(d, "lock", lambda: d.set_field(name, "locked", False), "Unlock", t, selected=True)]]
    if kinds:
        head = _menu(d, "type", _drop(d, "type", tr(spec.label), t, "Turn into another control",
                                      _icon(spec.icon, size=13, color=_roles.icon_color(spec, t))),
                     [tr("Turn into"), *(ui.MenuItem(
                         tr(_components.get(other).label), lambda other=other: d.change_type(name, other),
                         icon=_components.get(other).icon, checked=other == c.type) for other in kinds)], t)
    looks: List[Any] = [_tool(d, "text-cursor", lambda: d.edit_text(name), "Edit the text", t,
                              command="canvas::edit_text") if spots(c) else None]
    for prop in [p for p in (spec.prop(key) for key in CHOICES) if p is not None and p.kind == "choice"][:MAX_CHOICES]:
        value = str(c.props.get(prop.name, prop.default))
        looks.append(_menu(d, f"prop:{prop.name}", _drop(d, f"prop:{prop.name}", value, t, prop.title), [
            tr(prop.title), *(ui.MenuItem(str(choice), lambda p=prop.name, choice=choice: d.set_quick(name, p, choice),
                                          checked=str(choice) == value) for choice in prop.choices)], t))
    looks.append(_color(d, c, spec, t))
    if spec.prop("icon") is not None:
        looks.append(_tool(d, "smile", lambda: d.open_icon_picker(
            str(c.props.get("icon") or ""), lambda icon: d.doc.set_prop(name, "icon", icon)), "Choose an icon…", t))
    container = _layout.kind(c) is not None
    acts = [
        _tool(d, "plus", lambda: d.open_add_child(name), "Add inside…", t) if container else None,
        _tool(d, "zap", lambda: d.open_default_event(name), "Code of its main event", t) if spec.default_event else None,
        _tool(d, "copy-plus", d.duplicate, "Duplicate", t, command="duplicate"),
        _tool(d, "sparkles", lambda: d.ask_agent([name]), "Ask the agent to change it", t),
        _tool(d, "trash-2", d.delete, "Delete", t, command="delete"),
    ]
    return [[head], looks, acts, [_more(d, name, t)]]


def _color(d: "Designer", c: Control, spec: Any, t: Theme) -> Any:
    """The swatch of the control's color: its own color property, or its style's background or text color."""
    from . import panels

    own = next((p for p in spec.props if p.kind == "color"), None)
    if own is not None:
        swatch = panels.prop_swatch(d, c.props.get(own.name), lambda v: d.doc.set_prop(c.name, own.name, v),
                                    f"quick:{c.name}:{own.name}")
        tip = own.title
    else:
        text = _roles.of(spec) == "display" and c.type != "badge"
        key = "color" if text else "background"
        swatch = panels._swatch(d, c.name, key, c.style.get(key))
        tip = "Text color" if text else "Background"
    return ui.tooltip(_core.container(swatch, width=26, height=24, center=True), tr(tip), theme=t)


def _several(d: "Designer", picked: List[Control], t: Theme) -> List[List[Any]]:
    """The bar of several controls: how they line up and what holds them."""
    names = [c.name for c in picked]
    align = [_tool(d, icon, lambda edge=edge: d.align(edge), tip, t) for icon, edge, tip in (
        ("align-start-vertical", "left", "Align left"), ("align-center-vertical", "center", "Align centers"),
        ("align-end-vertical", "right", "Align right"), ("align-start-horizontal", "top", "Align top"),
        ("align-center-horizontal", "middle", "Align middles"), ("align-end-horizontal", "bottom", "Align bottom"))]
    spread = [
        _tool(d, "align-horizontal-distribute-center", lambda: d.distribute("horizontal"), "Distribute horizontally", t),
        _tool(d, "align-vertical-distribute-center", lambda: d.distribute("vertical"), "Distribute vertically", t),
    ] if len(picked) > 2 else []
    hold = [
        _tool(d, "columns-3", lambda: d.wrap("row"), "Group in a row", t),
        _tool(d, "rows-3", lambda: d.wrap("column"), "Group in a column", t),
        _tool(d, "group", lambda: d.run_action("group"), "Group", t, command="group"),
    ]
    acts = [
        _tool(d, "copy-plus", d.duplicate, "Duplicate", t, command="duplicate"),
        _tool(d, "sparkles", lambda: d.ask_agent(names), "Ask the agent to change them", t),
        _tool(d, "trash-2", d.delete, "Delete", t, command="delete"),
    ]
    count = _core.container(ui.label(str(len(picked)), size="xs", color="text_muted", theme=t), padding=(0, 6),
                            height=24, align_y="center")
    return [[count], align, spread, hold, acts, [_more(d, names[0], t)]]


def _more(d: "Designer", name: str, t: Theme) -> Any:
    return _tool(d, "ellipsis", lambda: d.open_context_menu(name), "More…", t)
