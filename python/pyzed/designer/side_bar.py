"""The side bar: the panels of the left dock as a column of icons at the window's edge.

It takes the place of the left dock's tabs. A press shows a panel, another one on the same icon closes the
dock and leaves the room to the canvas, and the icons are still there to open it again. Like any tab, an icon
can be dragged to change the order, to another dock or out of the window, and a right click has the panel's menu.
Under them are the panels used from anywhere, the Agent and the console, wherever they are docked.

**Settings → General → Side bar** shows only the icons, or goes back to tabs over the dock.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

from .. import _core, ui
from ..icons import icon as _icon
from ..theme import Theme, alpha
from . import docks
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer
    from .docks import Panel

#: How wide the bar is with each choice of the preference ``side_bar``.
WIDTH = {"labels": 56.0, "icons": 40.0, "tabs": 0.0}
PLACE = "left"
#: The panels at the foot of the bar, wherever they are docked.
FOOT = ("agent", "console")


def width(d: "Designer") -> float:
    """How wide the bar is (0 while the left dock has tabs instead)."""
    return WIDTH.get(d.prefs.side_bar, 0.0)


def replaces_tabs(d: "Designer", place: str) -> bool:
    """Whether the bar stands for the tabs of ``place``: always for the left dock, unless documents are in it."""
    pane = d.panes.at(place)
    return place == PLACE and width(d) > 0 and not (pane is not None and pane.docs)


def header(d: "Designer", panel: "Panel", t: Theme) -> Any:
    """The title over a panel of the left dock, where its tabs would be, with its buttons and the menu to move it."""
    return _core.column([
        _core.container(_core.row([
            ui.label(panel.title, weight="semibold", width="fill", ellipsis=True, theme=t),
            *panel.tools(d, t),
            ui.icon_button("ellipsis", lambda: d.open_dock_menu(PLACE), size="sm", selected=d.layout.menu == PLACE,
                           tooltip=tr("Move this panel"), theme=t),
        ], align="center"), padding=(0, 6, 0, 12), height=docks.TAB_HEIGHT - 1, align_y="center", width="fill"),
        _core.rule(thickness=1, color=t.border),
    ], width="fill", height=docks.TAB_HEIGHT)


def view(d: "Designer", t: Theme) -> Optional[Any]:
    """The bar, or ``None`` when the left dock has tabs instead."""
    if width(d) <= 0:
        return None
    pane = d.panes.at(PLACE)
    documents = len(pane.docs) if pane is not None else 0  # they go first in the dock's row of tabs
    panels = d.layout.panels_in(PLACE, d)
    drag = d.dock_windows.drag
    over = drag.over[1] - documents if drag is not None and drag.over is not None and drag.over[0] == PLACE else None
    rows: List[Any] = []
    for index, panel in enumerate(panels):
        rows.append(_mark(over == index, t))
        rows.append(_item(d, panel, t, index=index + documents))
    rows.append(_mark(over is not None and over >= len(panels), t))
    empty = _core.space(width="fill", height="fill")
    if drag is not None:  # past the last one: it goes there
        empty = empty.on(mouse_move=lambda: d.dock_windows.drag_over(PLACE, len(panels) + documents))
    foot = [_item(d, docks.PANELS[pid], t) for pid in FOOT if d.layout.docks[pid] != PLACE]
    body = _core.column([
        _core.focus_group(_core.column(rows, align="center", width="fill"), axis="vertical"), empty,
        _core.focus_group(_core.column(foot, spacing=4, align="center", width="fill"), axis="vertical"),
    ], width="fill", height="fill")
    bar = _core.container(body, width=width(d) - 1, height="fill", padding=(4, 3), bg=t.tab_bar)
    bar = bar.on(mouse_leave=(lambda: d.dock_windows.drag_over(PLACE, None)) if drag is not None else None)
    return _core.row([bar, _core.rule(vertical=True, thickness=1, color=t.border)], width=width(d), height="fill")


def _mark(shown: bool, t: Theme) -> Any:
    """The line between two icons where a dragged tab would go."""
    return _core.container(width="fill", height=4, padding=(1, 6), clip=True,
                           content=_core.container(width="fill", height=2, radius=1, bg=t.accent if shown else None))


def _item(d: "Designer", panel: "Panel", t: Theme, index: Optional[int] = None) -> Any:
    """The icon of ``panel``. With ``index`` (its place in the dock's row of tabs) it can be dragged."""
    labels = d.prefs.side_bar == "labels"
    shown = d.layout.is_showing(panel.id, d)
    drag = d.dock_windows.drag
    held = drag is not None and drag.panel == panel.id
    color = t.accent if shown else t.icon_muted
    face: List[Any] = [_icon(panel.icon, size=17, color=alpha(color, 0.4) if held else color)]
    if labels:
        face.append(_core.text(panel.short_title, size=9.5, color=t.text if shown else t.text_muted, ellipsis=True))
    size = (WIDTH["labels"] - 7, 44) if labels else (WIDTH["icons"] - 7, 32)
    button = _core.button(
        _core.container(_core.column(face, spacing=4, align="center"), width="fill", height="fill", center=True),
        lambda: d.toggle_panel(panel.id), padding=0, width=size[0], height=size[1], radius=t.radius,
        bg=alpha(t.accent, 0.14) if shown else "transparent", hover_bg=alpha(t.accent, 0.2) if shown else t.ghost_hover,
        focus_color=t.border_focused)
    if index is not None:
        windows = d.dock_windows
        button = button.on(
            drag_start=lambda: windows.start_drag(PLACE, panel.id),
            drag_end=lambda e: windows.drop(PLACE, panel.id, e),
            right_click=lambda: d.open_panel_menu(panel.id),
            mouse_move=(lambda e: windows.drag_over(PLACE, index if e.y < e.height / 2 else index + 1))
            if drag is not None else None,
            cursor="grabbing" if held else None)
    if labels and panel.short_title == panel.title:
        return button
    return ui.tooltip(button, panel.title, position="right", theme=t)
