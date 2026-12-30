"""Every designer command in one table: the menus, the command palette, the keyboard and the shortcut list read it.

An ``Action`` names a command, its group (the menu it is in), icon and key binding,
and what it does to a ``Designer``. Adding a row here makes the command show up
everywhere at once.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Tuple

from . import logs as _logs
from . import telemetry as _telemetry
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

#: Menu order.
GROUPS = ("File", "Edit", "View", "Run", "Help")


def _always(_d: "Designer") -> bool:
    return True


@dataclass(frozen=True)
class Action:
    id: str
    #: The English label; ``label`` is the one in the designer's language.
    text: str
    group: str
    run: Callable[["Designer"], Any]
    icon: Optional[str] = None
    keys: Optional[str] = None
    enabled: Callable[["Designer"], bool] = _always
    #: For toggles: whether the option is on (shown as a check mark).
    checked: Optional[Callable[["Designer"], bool]] = None
    #: Keys that work anywhere (also while typing in the code editor).
    global_keys: bool = False
    #: Hidden from menus (still in the palette and the shortcut list).
    menu: bool = True

    @property
    def label(self) -> str:
        """The command's text in the designer's language."""
        return tr(self.text)


def _has_selection(d: "Designer") -> bool:
    return bool(d.doc.selection)


def _has_form(d: "Designer") -> bool:
    """Whether a form or a component is in front (not a shader or an empty area)."""
    return not d.nothing_open and not getattr(d.doc, "is_shader", False)


def _layout_panel() -> Any:
    from . import layout_panel

    return layout_panel


def _has_code(d: "Designer") -> bool:
    """Whether the code editor shows a file or the form's code."""
    return d.buffers.current is not None or d.editing is not None


ACTIONS: Tuple[Action, ...] = (
    # File
    Action("new", "New form…", "File", lambda d: d.new(), "file-plus", "ctrl-n", global_keys=True),
    Action("new_component", "New component…", "File", lambda d: d.new_component(), "component", "ctrl-shift-n",
           global_keys=True),
    Action("open", "Open…", "File", lambda d: d.open_dialog(), "folder-open", "ctrl-o", global_keys=True),
    Action("find_file", "Go to file…", "File", lambda d: d.projects.files.open_finder(), "file-search", "ctrl-p",
           global_keys=True),
    Action("open_recent", "Open recent project…", "File", lambda d: d.picker_projects.open(), "history",
           "ctrl-alt-o", global_keys=True),
    Action("save", "Save", "File", lambda d: d.save(), "save", "ctrl-s", global_keys=True),
    Action("save_as", "Save as…", "File", lambda d: d.show_save_as(), "save-all", "ctrl-shift-s", global_keys=True),
    Action("export", "Export app…", "File", lambda d: d.guarded(d.exporter.open), "package", "ctrl-shift-e",
           lambda d: d.projects.project is not None, global_keys=True),
    Action("settings", "Settings…", "File", lambda d: d.open_settings(), "settings", "ctrl-,", global_keys=True),
    Action("open_keymap", "Keymap editor…", "File", lambda d: d.open_keymap(), "keyboard", "ctrl-k ctrl-s",
           global_keys=True),
    # Edit
    Action("undo", "Undo", "Edit", lambda d: d.undo(), "undo-2", "ctrl-z", lambda d: d.doc.history.can_undo),
    Action("redo", "Redo", "Edit", lambda d: d.redo(), "redo-2", "ctrl-shift-z", lambda d: d.doc.history.can_redo),
    Action("cut", "Cut", "Edit", lambda d: d.cut(), "scissors", "ctrl-x", _has_selection),
    Action("copy", "Copy", "Edit", lambda d: d.copy(), "copy", "ctrl-c", _has_selection),
    Action("paste", "Paste", "Edit", lambda d: d.paste(), "clipboard", "ctrl-v"),
    Action("duplicate", "Duplicate", "Edit", lambda d: d.duplicate(), "copy-plus", "ctrl-d", _has_selection),
    Action("delete", "Delete", "Edit", lambda d: d.delete(), "trash-2", "delete", _has_selection),
    Action("select_all", "Select all", "Edit", lambda d: d.select_all(), "box-select", "ctrl-a"),
    Action("add_control", "Add control…", "Edit", lambda d: d.open_add_child(None), "plus", "ctrl-shift-a",
           global_keys=True),
    Action("group_row", "Group in a row", "Edit", lambda d: d.wrap("row"), "columns-3", None, _has_selection),
    Action("group_column", "Group in a column", "Edit", lambda d: d.wrap("column"), "rows-3", None, _has_selection),
    Action("group_grid", "Group in a grid", "Edit", lambda d: d.wrap("grid"), "layout-grid", None, _has_selection),
    Action("group", "Group", "Edit", lambda d: _layout_panel().group(d), "group", "ctrl-g", _has_selection),
    Action("ungroup", "Ungroup", "Edit", lambda d: _layout_panel().ungroup(d), "ungroup", "ctrl-shift-g",
           _has_selection),
    Action("bring_forward", "Bring forward", "Edit", lambda d: d.reorder("forward"), "move-up", "ctrl-]",
           _has_selection),
    Action("send_backward", "Send backward", "Edit", lambda d: d.reorder("backward"), "move-down", "ctrl-[",
           _has_selection),
    Action("bring_to_front", "Bring to front", "Edit", lambda d: d.reorder("front"), "bring-to-front",
           "ctrl-shift-]", _has_selection),
    Action("send_to_back", "Send to back", "Edit", lambda d: d.reorder("back"), "send-to-back", "ctrl-shift-[",
           _has_selection),
    Action("tab_order", "Edit tab order", "Edit", lambda d: d.toggle_tab_order(), "list-ordered", None,
           lambda d: not d.nothing_open and not getattr(d.doc, "is_scene", False),
           checked=lambda d: d.tab_order_mode),
    Action("find_in_project", "Find in project…", "Edit", lambda d: d.search.open(), "text-search", "ctrl-shift-f",
           global_keys=True),
    Action("replace_in_project", "Replace in project…", "Edit", lambda d: d.search.open(replace=True),
           "replace-all", "ctrl-shift-h", global_keys=True),
    Action("auto_layout", "Add auto layout", "Edit", lambda d: _layout_panel().wrap_auto_layout(d),
           "align-horizontal-space-around", "shift-a", _has_selection),
    Action("convert_to_tabs", "Convert indentation to tabs", "Edit", lambda d: d.convert_indentation(True),
           "indent-increase", None, _has_code, menu=False),
    Action("convert_to_spaces", "Convert indentation to spaces", "Edit", lambda d: d.convert_indentation(False),
           "indent-decrease", None, _has_code, menu=False),
    # View
    Action("palette", "Command palette…", "View", lambda d: d.open_palette(), "search", "ctrl-shift-p",
           global_keys=True),
    Action("left_dock", "Left dock", "View", lambda d: d.toggle_dock("left"), "panel-left", "ctrl-b",
           checked=lambda d: d.dock_visible("left"), global_keys=True),
    Action("right_dock", "Right dock", "View", lambda d: d.toggle_dock("right"), "panel-right", "ctrl-alt-b",
           checked=lambda d: d.dock_visible("right"), global_keys=True),
    Action("bottom_dock", "Bottom dock", "View", lambda d: d.toggle_dock("bottom"), "panel-bottom", "ctrl-j",
           checked=lambda d: d.dock_visible("bottom"), global_keys=True),
    Action("animation_panel", "Animation", "View", lambda d: d.timeline.show(), "clapperboard", "ctrl-shift-m"),
    Action("console", "Console", "View", lambda d: d.show_panel("console"), "terminal", "ctrl-shift-y",
           global_keys=True),
    Action("logs", "Logs", "View", lambda d: d.show_panel("logs"), "scroll-text", "ctrl-shift-u", global_keys=True),
    Action("tab_to_window", "Move tab to new window", "View", lambda d: d.panes.detach_active(),
           "square-arrow-out-up-right", None,
           lambda d: d.panes.active.window is None or len(d.panes.active.docs) > 1),
    Action("tab_to_main", "Move tab to main window", "View", lambda d: d.panes.to_main(), "app-window", None,
           lambda d: d.panes.active is not d.panes.main),
    Action("toolbar", "Toolbar", "View", lambda d: d.toggle_pref("show_toolbar"), "wrench",
           checked=lambda d: d.prefs.show_toolbar),
    Action("status_bar", "Status bar", "View", lambda d: d.toggle_pref("show_status_bar"), "panel-bottom-close",
           checked=lambda d: d.prefs.show_status_bar),
    Action("grid", "Grid", "View", lambda d: d.toggle_pref("show_grid"), "grid-3x3", "g",
           checked=lambda d: d.show_grid),
    Action("snap", "Snap to grid", "View", lambda d: d.toggle_pref("snap"), "magnet", checked=lambda d: d.snap),
    Action("guides", "Smart guides", "View", lambda d: d.toggle_pref("smart_guides"), "ruler",
           checked=lambda d: d.smart_guides),
    Action("hidden", "Show all hidden controls", "View", lambda d: d.toggle_pref("show_all_hidden"), "eye",
           checked=lambda d: d.show_all_hidden),
    Action("quick_bar", "Quick bar", "View", lambda d: d.set_pref("quick_bar", not d.prefs.quick_bar),
           "rectangle-ellipsis", checked=lambda d: d.prefs.quick_bar),
    Action("agent_panel", "Agent panel", "View", lambda d: d.toggle_agent(), "sparkles", "ctrl-alt-a",
           checked=lambda d: d.layout.is_showing("agent", d), global_keys=True),
    Action("generate_form", "Generate a form with AI…", "View",
           lambda d: d.agent.compose(tr("Create a new form for ")), "wand-sparkles"),
    Action("generate_component", "Generate a component with AI…", "View",
           lambda d: d.agent.compose(tr("Create a reusable component that ")), "component"),
    Action("inline_assist", "Inline assist", "View", lambda d: d.agent.open_inline(), "sparkles", "ctrl-alt-i",
           lambda d: d.editing is not None, global_keys=True, menu=False),
    Action("agent_settings", "AI agents settings…", "View", lambda d: d.agent.open_settings(), "settings-2",
           menu=False),
    Action("preview_theme", "Preview theme…", "View", lambda d: d.open_preview_picker("theme"), "palette",
           checked=lambda d: bool(d.preview_theme)),
    Action("preview_language", "Preview language…", "View", lambda d: d.open_preview_picker("language"),
           "languages", checked=lambda d: bool(d.preview_language)),
    Action("preview_frame", "Preview window frame…", "View", lambda d: d.open_preview_picker("frame"),
           "app-window", checked=lambda d: bool(d.preview_frame)),
    Action("several_sizes", "Several sizes", "View", lambda d: d.toggle_sizes(), "columns-3", "shift-f6", _has_form,
           checked=lambda d: _has_form(d) and d.several_sizes),
    Action("zoom_in", "Zoom in", "View", lambda d: d.zoom_canvas(1), "zoom-in", "ctrl-=", _has_form),
    Action("zoom_out", "Zoom out", "View", lambda d: d.zoom_canvas(-1), "zoom-out", "ctrl--", _has_form),
    Action("zoom_100", "Zoom to 100%", "View", lambda d: d.zoom_canvas(0), "scan-search", "ctrl-0", _has_form),
    Action("zoom_fit", "Zoom to fit", "View", lambda d: d.zoom_to_fit(), "maximize", "shift-1", _has_form),
    Action("zoom_selection", "Zoom to selection", "View", lambda d: d.zoom_to_selection(), "focus", "shift-2",
           lambda d: _has_form(d) and _has_selection(d)),
    Action("zoom_in_ui", "Zoom in the interface", "View", lambda d: d.zoom_ui(1), "zoom-in"),
    Action("zoom_out_ui", "Zoom out the interface", "View", lambda d: d.zoom_ui(-1), "zoom-out"),
    Action("reset_ui_zoom", "Reset the interface zoom", "View", lambda d: d.zoom_ui(0), "scan-search"),
    Action("reset_layout", "Reset panel layout", "View", lambda d: d.reset_layout(), "layout-dashboard"),
    Action("save_layout", "Save layout as…", "View", lambda d: d.ask_layout_name(), "save"),
    Action("delete_layout", "Delete this layout", "View", lambda d: d.delete_layout(), "trash-2",
           enabled=lambda d: d.prefs.layout_name in d.prefs.layouts),
    # Run
    Action("run", "Run", "Run", lambda d: d.run_form(), "play", "f5", global_keys=True),
    Action("try", "Try on the canvas", "Run", lambda d: d.toggle_try(), "square-play", "f6", _has_form,
           global_keys=True),
    Action("run_script", "Run project script", "Run", lambda d: d.run_script(), "square-terminal",
           enabled=lambda d: d.projects.project is not None and d.projects.project.script is not None),
    Action("build_app", "Build app for this computer", "Run", lambda d: d.guarded(d.exporter.build_now), "hammer",
           "ctrl-shift-b", lambda d: d.projects.project is not None and not d.exporter.running, global_keys=True),
    Action("set_startup", "Choose startup file…", "Run", lambda d: d.projects.open_startup(), "file-play",
           enabled=lambda d: d.projects.project is not None),
    Action("use_as_startup", "Use this form as startup file", "Run", lambda d: d.use_as_startup(), "play",
           enabled=lambda d: d.can_use_as_startup()),
    Action("stop", "Stop", "Run", lambda d: d.stop_form(), "square", "shift-f5", global_keys=True),
    Action("code_file", "Edit code file", "Run", lambda d: d.edit_whole_file(), "code", "f7", global_keys=True),
    # Help
    Action("shortcuts", "Keyboard shortcuts", "Help", lambda d: d.open_dialog_named("shortcuts"), "keyboard", "f1",
           global_keys=True),
    Action("reference", "Reference", "Help", lambda d: d.reference_here(), "book-marked", "shift-f1",
           global_keys=True),
    Action("welcome", "Welcome", "Help", lambda d: d.welcome.open(), "house"),
    Action("examples", "Example projects…", "Help", lambda d: d.welcome.open_gallery(), "layout-grid"),
    Action("show_welcome", "Show the welcome window at startup", "Help", lambda d: d.welcome.toggle_startup(),
           "panel-top", checked=lambda d: d.prefs.show_welcome, menu=False),
    Action("docs", "Documentation", "Help", lambda d: d.open_docs(), "globe"),
    Action("issue", "Report a problem", "Help", lambda d: d.open_url(ISSUES_URL), "bug"),
    Action("whats_new", "What's new", "Help", lambda d: d.updates.show_notes(), "sparkles"),
    Action("check_updates", "Check for updates", "Help", lambda d: d.updates.check(), "refresh-cw"),
    Action("auto_updates", "Check for updates automatically", "Help", lambda d: d.updates.toggle_auto(),
           "calendar-clock", checked=lambda d: d.prefs.check_updates),
    Action("preview_updates", "Get preview releases", "Help", lambda d: d.updates.toggle_preview(), "flask-conical",
           checked=lambda d: d.updates.channel == "preview"),
    Action("about", "About Pyzed Design", "Help", lambda d: d.open_dialog_named("about"), "info"),
)

DOCS_URL = "https://albakore.github.io/pyzed/editor/"
ISSUES_URL = "https://github.com/albakore/pyzed/issues"

BY_ID: Dict[str, Action] = {a.id: a for a in ACTIONS}


def run(action_id: str, d: "Designer") -> Any:
    """Runs the command ``action_id`` on designer ``d`` if it is enabled; returns its result or ``None``."""
    action = BY_ID[action_id]
    if not action.enabled(d):
        _logs.log("command").debug("%s is not available now", action.text)
        return None
    _logs.event("command", "%s", action.text.rstrip("…"))
    with _telemetry.get().timed(f"command.{action_id}"):
        return action.run(d)


def by_keys(combo: str, *, global_only: bool = False) -> Optional[Action]:
    """Returns the command bound to key ``combo`` (``cmd-`` also matches ``ctrl-`` for global keys).

    With ``global_only``, only commands whose keys work anywhere are considered.
    """
    for action in ACTIONS:
        if action.keys == combo and (action.global_keys or not global_only):
            return action
        if action.keys and combo == action.keys.replace("ctrl-", "cmd-") and action.global_keys:
            return action
    return None


def groups() -> List[Tuple[str, List[Action]]]:
    """Returns the commands of each menu, in menu order, as ``(group, actions)`` pairs."""
    return [(g, [a for a in ACTIONS if a.group == g]) for g in GROUPS]


def shortcut_groups() -> List[Tuple[str, List[Tuple[str, str]]]]:
    """Returns the keyboard shortcut reference as ``(title, [(label, keys), ...])`` groups, translated, with the
    keys in force in the user's keymap (see ``keymap.shortcut_groups``)."""
    from . import keymap

    return keymap.shortcut_groups()
