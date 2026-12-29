"""The title bar's menus: the main menu (☰), View and Help.

Each menu is a tuple of command ids (see ``commands.ACTIONS``), separators and submenus. What a submenu holds
opens beside its row when the pointer reaches it, so every command is at hand without a menu taller than the
window. A command that is in no menu is still in the command palette.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, List, Optional, Tuple, Union

from .. import _core, ui
from ..theme import Theme
from . import commands as _commands
from . import docks
from . import keymap as _keymap
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

#: A line between groups.
LINE = ui.SEPARATOR

#: Heights of a menu's rows (``ui.menu``), to open a submenu beside its row.
ROW, LINE_HEIGHT, PADDING = 26, 9, 4


@dataclass(frozen=True)
class Sub:
    """A row that opens another menu beside it: ``entries`` (command ids, lines) or what ``build`` returns."""

    id: str
    text: str
    icon: str
    entries: Tuple[str, ...] = ()
    build: Optional[Callable[["Designer"], List[Any]]] = None
    width: float = 290


def _recent(d: "Designer") -> List[Any]:
    return [ui.MenuItem(Path(path).name, lambda path=path: d._open_recent(path), icon="layout-template")
            for path in d.prefs.recent[:10]]


def _panels(d: "Designer") -> List[Any]:
    return [*_items(d, ("left_dock", "right_dock", "bottom_dock", LINE)), *(
        ui.MenuItem(f"{panel.title}  ·  {d.layout.place_label(pid)}", lambda pid=pid: d.run_panel(pid),
                    icon=panel.icon, disabled=pid == "code" and d.editing is None and not d.buffers.items)
        for pid, panel in docks.PANELS.items())]


def _layouts(d: "Designer") -> List[Any]:
    return [*(ui.MenuItem(tr(name), lambda name=name: d.use_layout(name), checked=d.prefs.layout_name == name)
              for name in d.dock_windows.names()), *_items(d, (LINE, "save_layout", "reset_layout", "delete_layout"))]


MENUS = {
    "file": (
        "new", "new_component",
        Sub("ai", "Generate with AI", "sparkles", ("generate_form", "generate_component")), LINE,
        "open", "find_file", "open_recent", Sub("recent", "Recent files", "history", build=_recent), LINE,
        "save", "save_as", "export", LINE,
        Sub("edit", "Edit", "pencil", (
            "undo", "redo", LINE, "cut", "copy", "paste", "duplicate", "delete", LINE, "select_all", "add_control", LINE,
            "find_in_project", "replace_in_project")),
        Sub("arrange", "Arrange", "layers", (
            "group", "ungroup", LINE, "group_row", "group_column", "group_grid", "auto_layout", LINE,
            "bring_forward", "send_backward", "bring_to_front", "send_to_back", LINE, "tab_order")),
        Sub("run", "Run", "play", (
            "run", "try", "stop", "run_script", LINE, "build_app", LINE, "set_startup", "use_as_startup", LINE, "code_file"),
            width=340), LINE,
        "settings", "open_keymap",
    ),
    "view": (
        "palette", LINE,
        Sub("canvas", "Canvas", "frame", (
            "zoom_in", "zoom_out", "zoom_100", "zoom_fit", "zoom_selection", LINE, "several_sizes",
            LINE, "grid", "snap", "guides", LINE,
            "quick_bar", "hidden")),
        Sub("preview", "Preview", "palette", ("preview_theme", "preview_language", "preview_frame")),
        Sub("panels", "Panels", "panels-top-left", build=_panels, width=320),
        Sub("layouts", "Layouts", "layout-dashboard", build=_layouts),
        Sub("interface", "Interface", "monitor", (
            "toolbar", "status_bar", LINE, "zoom_in_ui", "zoom_out_ui", "reset_ui_zoom")), LINE,
        "tab_to_window", "tab_to_main",
    ),
    "help": ("shortcuts", "reference", "docs", LINE, "welcome", "examples", LINE, "whats_new", "check_updates",
             "auto_updates", "preview_updates", LINE, "issue", "about"),
}
WIDTH = 310


def _items(d: "Designer", entries: Tuple[Union[str, Sub], ...]) -> List[Any]:
    """The menu items of ``entries``: command ids and lines."""
    km = _keymap.get()
    out: List[Any] = []
    for entry in entries:
        if entry == LINE:
            out.append(LINE)
            continue
        action = _commands.BY_ID[entry]  # type: ignore[index]
        enabled = action.enabled(d)
        out.append(ui.MenuItem(
            action.label, (lambda id_=action.id: d.run_action(id_)) if enabled else None,
            icon=None if action.checked else action.icon, keys=km.keys_for(f"workspace::{action.id}"),
            checked=action.checked(d) if action.checked else None, disabled=not enabled))
    return out


def _top(entries: Tuple[Union[str, Sub], ...], sub: Sub) -> float:
    """How far down the menu the row of ``sub`` is."""
    before = entries[:entries.index(sub)]
    return sum(LINE_HEIGHT if e == LINE else ROW for e in before)


def height(items: List[Any]) -> float:
    """How tall a menu with ``items`` is."""
    return 2 * PADDING + 2 + sum(LINE_HEIGHT if i == LINE else ROW for i in items)


def view(d: "Designer", name: str, t: Theme, *, before: bool) -> Any:
    """The menu ``name`` with its open submenu beside it, to its left with ``before`` (the menus at the end of
    the title bar)."""
    from .app import TITLE_HEIGHT

    entries = MENUS[name]
    opened: Optional[Sub] = None
    items: List[Any] = []
    for entry in entries:
        if not isinstance(entry, Sub):
            items += _items(d, (entry,))
            continue
        if entry.id == d.submenu:
            opened = entry
        items.append(ui.MenuItem(tr(entry.text), lambda id_=entry.id: d.open_submenu(id_), icon=entry.icon, submenu=True))
    main = ui.menu(items, width=WIDTH, theme=t)
    # The pointer reaching a submenu's row opens it: strips over the rows tell it, and a press goes through.
    y = 0.0
    strips = []
    for entry in entries:
        tall = LINE_HEIGHT if entry == LINE else ROW
        if isinstance(entry, Sub):
            strips.append(_core.pin(_core.mouse_area(
                _core.container(width=WIDTH - 2 * PADDING, height=tall,
                                bg=t.ghost_selected if entry is opened else None, radius=t.radius_sm),
                on_enter=lambda id_=entry.id: d.open_submenu(id_)), x=PADDING, y=y + PADDING))
        y += tall
    main = _core.stack([main, *strips], width=WIDTH)
    if opened is None:
        return main
    inner = opened.build(d) if opened.build is not None else _items(d, opened.entries)
    if not inner:
        inner = [ui.MenuItem(tr("Nothing here yet"), disabled=True)]
    # beside its row, or higher when it would not fit in the window
    window = d.panes.window_size()[1]
    room = window - TITLE_HEIGHT - 8
    top = max(min(_top(entries, opened), room - height(inner)), 0)
    side = _core.column([
        _core.mouse_area(_core.container(width=opened.width, height=top), on_press=d.close_app_menu) if top else None,
        ui.menu(inner, width=opened.width, max_height=room, theme=t)], spacing=0)
    return _core.row([side, main] if before else [main, side], spacing=2, align="start")
