"""Lists, trees (project panel) and context menus."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable, List, NamedTuple, Optional, Sequence, Set, Union

from .. import _core
from ..component import Component as _Component
from ..icons import for_file
from ..icons import icon as _icon
from ..theme import Theme, alpha, mix
from .base import _shared, _theme, hover_on, ink, kbd, key_focus, line_on, selected_on


def list_item(
    content: Any,
    on_press: Any = None,
    *,
    icon: Optional[str] = None,
    icon_color: Optional[str] = None,
    start: Any = None,
    end: Any = None,
    selected: bool = False,
    focused: bool = False,
    indent: float = 0,
    height: float = 26,
    color: Optional[str] = None,
    inset: bool = False,
    disabled: bool = False,
    on_right_press: Any = None,
    on_double_press: Any = None,
    description: Optional[str] = None,
    tooltip: Optional[str] = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """One row of a list (like Zed's ``ListItem``): optional icon, label and trailing slot.

    ``description`` adds a muted second line (the row grows to fit it unless ``height`` is
    set); ``on_double_press`` runs on a double click (open, rename...) and
    ``on_right_press`` on a right click (a context menu); ``tooltip`` shows on hover.

    Events:
        ``on_press()``: Message or callable sent on press. ``None`` disables the control.
        ``on_right_press()``: Right click.
        ``on_double_press()``: Sent on a double click (open, rename…).
    """
    t = _theme(theme)
    text_color = t.color(color) if color else (t.text_disabled if disabled else t.text)
    body = content if isinstance(content, _core.Widget) else _core.text(content, size=13.5, color=text_color, wrap=False)
    if description:
        body = _core.column([body, _core.text(description, size=12, color=t.text_muted, wrap=False)], spacing=1)
        if height == 26:
            height = 40
    parts = [
        _core.space(width=indent) if indent else None,
        start,
        _icon(icon, size=14, color=t.color(icon_color) if icon_color else t.icon_muted) if icon else None,
        _core.container(body, width="fill", clip=True),
        end,
    ]
    hover, chosen = _shared(t, ("row_colors",), lambda: (hover_on(t, "surface"), selected_on(t, "surface")))
    widget = _core.button(
        _core.container(_core.row(parts, spacing=6, align="center"), height="fill", align_y="center"),
        None if disabled else on_press,
        padding=(0, 8 if inset else 6),
        width="fill",
        height=height,
        bg=chosen if selected else "transparent",
        hover_bg=chosen if selected else hover,
        pressed_bg=t.ghost_active,
        color=text_color,
        border_color=t.border_focused if focused else None,
        border_width=1.0 if focused else 0.0,
        radius=t.radius_sm if inset else 0,
        focus_bg=chosen if selected else hover,
        focus_color=t.border_focused,
    )
    if on_right_press is not None:
        widget = _core.mouse_area(widget, on_right_press=on_right_press)
    if on_double_press is not None and not disabled:
        widget = widget.on(double_click=on_double_press)
    if tooltip:
        from .base import tooltip_text

        widget = tooltip_text(widget, tooltip, theme=t)
    return widget


def list_header(title: str, *, end: Any = None, theme: Optional[Theme] = None) -> _core.Widget:
    """A small muted section title for a list, with an optional ``end`` widget on the right."""
    t = _theme(theme)
    return _core.container(
        _core.row([_core.text(title, size=12, weight="medium", color=t.text_muted, wrap=False), _core.space(width="fill"), end],
                  align="center"),
        padding=(6, 8, 2, 8),
        width="fill",
    )


def virtual_list(
    items: Sequence[Any],
    render: Callable[[Any], Any],
    *,
    item_height: float = 26,
    spacing: float = 0,
    width: Any = "fill",
    height: Any = "fill",
    padding: Any = None,
    overscan: int = 4,
    reveal: Optional[int] = None,
    id: Optional[str] = None,
    on_scroll: Any = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A scrolling list that only builds the rows in view, for thousands or millions of items.

    ``render(item)`` returns the widget for one item (a ``ui.list_item``, a row...). It is
    called when the item scrolls into view, so building the list costs the same whatever
    its length. Every row is ``item_height`` tall. ``items`` is a list or any sequence.
    ``reveal`` is the index of a row to keep in view (the selected one): the list scrolls to
    it when it changes. To scroll to item ``i`` yourself, scroll the list's ``id`` to
    ``i * (item_height + spacing)``.

    Events:
        ``on_scroll(info)``: Callable that receives the scroll viewport, as in ``pz.scrollable``.
    """
    t = _theme(theme)
    if not isinstance(items, Sequence):
        items = list(items)
    rows = _core.virtual_column(len(items), lambda i: render(items[i]), item_height=item_height,
                                spacing=spacing, overscan=overscan, reveal=reveal)
    return _core.scrollable(rows, width=width, height=height, padding=padding, id=id, on_scroll=on_scroll,
                            scroller=t.scrollbar, scroller_hover=t.scrollbar_hover, scrollbar_width=6)


# ---------------------------------------------------------------------------
# Tree (project panel)
# ---------------------------------------------------------------------------


@dataclass
class TreeNode:
    """A file or folder. Folders have a ``children`` list (possibly empty)."""

    name: str
    children: Optional[List["TreeNode"]] = None
    id: Optional[str] = None
    status: Optional[str] = None  # "modified" | "created" | "deleted" | "conflict" | "ignored"
    icon: Optional[str] = None
    icon_color: Optional[str] = None

    @property
    def is_folder(self) -> bool:
        """Whether the node is a folder (it has a ``children`` list, even if empty)."""
        return self.children is not None

    @classmethod
    def from_paths(cls, paths: Iterable[str], status: Optional[dict] = None) -> List["TreeNode"]:
        """Builds a tree from ``"src/main.rs"``-style paths. Folders sort first."""
        status = status or {}
        root = cls("", children=[], id="")
        for path in paths:
            node = root
            parts = [p for p in path.split("/") if p]
            for i, part in enumerate(parts):
                is_last = i == len(parts) - 1
                node_id = "/".join(parts[: i + 1])
                existing = next((c for c in node.children if c.name == part), None)
                if existing is None:
                    existing = cls(part, children=None if is_last and not path.endswith("/") else [], id=node_id,
                                   status=status.get(node_id))
                    node.children.append(existing)
                node = existing
        root.sort()
        # Propagate status to folders like Zed does (a folder with changes is tinted).
        def bubble(n: "TreeNode") -> Optional[str]:
            if not n.is_folder:
                return n.status
            found = [bubble(c) for c in n.children]
            if n.status is None:
                for s in ("conflict", "deleted", "modified", "created"):
                    if s in found:
                        n.status = "modified" if s != "created" else "created"
                        break
            return n.status
        for c in root.children:
            bubble(c)
        return root.children

    def sort(self) -> None:
        """Sorts the children recursively: folders first, then by name ignoring case."""
        if self.children:
            self.children.sort(key=lambda c: (not c.is_folder, c.name.lower()))
            for c in self.children:
                c.sort()


def tree(
    nodes: Sequence[TreeNode],
    *,
    expanded: Set[str],
    selected: Any = None,
    on_toggle: Optional[Callable[[str], Any]] = None,
    on_select: Optional[Callable[[str], Any]] = None,
    on_open: Optional[Callable[[str], Any]] = None,
    on_context: Optional[Callable[[str], Any]] = None,
    on_focus: Optional[Callable[[str], Any]] = None,
    focused: Optional[str] = None,
    indent: float = 14,
    item_height: float = 24,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A collapsible file tree (Zed's project panel). Put it in a ``pz.scrollable``: only the rows in
    view are built, so a tree of thousands of files opens at once.

    ``on_toggle(id)`` is called for folders and ``on_select(id)`` for files; both may return a message.
    ``on_open(id)`` runs when a file is double-clicked and ``on_context(id)`` on a right
    click of any row (show a ``ui.menu`` there). ``selected`` is one id or a collection of
    them (multiple selection).

    A click or Tab gives it the keyboard focus. Then ↑/↓, Home and End move between the rows, →
    opens a folder or enters it, ← closes it or goes to its parent, typing jumps to a name, and
    Enter does what a click does (a second Enter on the selected file opens it). The tree remembers
    the row by itself; to hold it in your state, pass it as ``focused`` and keep what ``on_focus`` sends.

    Events:
        ``on_toggle(id)``: Called with the id of the clicked folder.
        ``on_select(id)``: Called with the id of the clicked file.
        ``on_open(id)``: Called with the id of a file that is double-clicked.
        ``on_context(id)``: Called with the id of a row that is right-clicked (show a ``ui.menu`` there).
        ``on_focus(id)``: Called with the id of the row the keyboard moves to.
    """
    if on_focus is None and focused is None and (on_toggle or on_select or on_open):
        # nobody holds the keyboard's row: a small component keeps it
        return _TreeKeys(nodes=nodes, options={
            "expanded": expanded, "selected": selected, "on_toggle": on_toggle, "on_select": on_select,
            "on_open": on_open, "on_context": on_context, "indent": indent, "item_height": item_height,
            "theme": theme})
    return _tree(nodes, expanded, selected, on_toggle, on_select, on_open, on_context, on_focus, focused, True,
                 indent, item_height, theme)


def _tree(nodes: Sequence[TreeNode], expanded: Any, selected: Any, on_toggle: Any, on_select: Any, on_open: Any,
          on_context: Any, on_focus: Any, focused: Optional[str], outlined: bool, indent: float, item_height: float,
          theme: Optional[Theme]) -> _core.Widget:
    t = _theme(theme)
    chosen = {selected} if isinstance(selected, str) or selected is None else set(selected)

    def status_color(status: Optional[str]) -> Optional[str]:
        return {
            "modified": t.modified,
            "created": t.created,
            "deleted": t.deleted,
            "conflict": t.conflict,
            "ignored": t.ignored,
        }.get(status or "")

    rows = _visible(nodes, expanded)

    def press(row: "_Row") -> Any:
        handler = on_toggle if row.node.is_folder else on_select
        return handler(row.id) if handler else None

    def build(index: int) -> _core.Widget:
        row = rows[index]
        node, node_id = row.node, row.id
        color = status_color(node.status)
        if node.is_folder:
            is_open = node_id in expanded
            chevron = _icon("chevron-down" if is_open else "chevron-right", size=12, color=t.icon_muted)
            icon_name = node.icon or ("folder-open" if is_open else "folder")
            icon_color = node.icon_color or t.icon_muted
        else:
            chevron = _core.space(width=12)
            default_icon, default_color = for_file(node.name)
            icon_name = node.icon or default_icon
            icon_color = node.icon_color or default_color or t.icon_muted
        return list_item(
            _core.text(node.name, size=13.5, color=color or t.text, wrap=False),
            (lambda: press(row)) if (on_toggle if node.is_folder else on_select) else None,
            start=chevron,
            icon=icon_name,
            icon_color=icon_color,
            indent=row.depth * indent,
            height=item_height,
            selected=node_id in chosen,
            focused=outlined and node_id == focused,
            on_double_press=(lambda: on_open(node_id)) if on_open and not node.is_folder else None,
            on_right_press=(lambda: on_context(node_id)) if on_context else None,
            theme=t,
        )

    here = next((i for i, row in enumerate(rows) if row.id == focused), None) if focused is not None else None
    column = _core.virtual_column(len(rows), build, item_height=item_height, reveal=here, width="fill")
    if on_focus is None or not rows:
        return column

    def key(combo: str) -> Any:
        current = here if here is not None else next((i for i, row in enumerate(rows) if row.id in chosen), None)
        if current is None and len(combo) > 1:
            return on_focus(rows[-1 if combo in ("up", "end") else 0].id)
        current = 0 if current is None else current
        row = rows[current]
        target = current
        if combo in ("up", "down"):
            target = current + (1 if combo == "down" else -1)
        elif combo in ("pageup", "pagedown"):
            target = current + (10 if combo == "pagedown" else -10)
        elif combo == "home":
            target = 0
        elif combo == "end":
            target = len(rows) - 1
        elif combo == "right":
            if row.node.is_folder and row.id not in expanded:
                return on_toggle(row.id) if on_toggle else None
            target = current + 1 if row.node.is_folder and row.node.children else current
        elif combo == "left":
            if row.node.is_folder and row.id in expanded:
                return on_toggle(row.id) if on_toggle else None
            target = row.parent if row.parent is not None else current
        elif combo == "enter" and on_open and not row.node.is_folder and row.id in chosen:
            return on_open(row.id)
        elif combo in ("enter", "space"):
            return press(row)
        elif len(combo) == 1:
            after = current + (here is not None)  # what was typed first can be the first row
            order = [*range(after, len(rows)), *range(0, after)]
            target = next((i for i in order if rows[i].node.name.lower().startswith(combo)), current)
        target = min(max(target, 0), len(rows) - 1)
        return None if target == current and here is not None else on_focus(rows[target].id)

    return key_focus(column, key, keys=_TREE_KEYS, radius=0, theme=t)


_TREE_KEYS = ("up", "down", "left", "right", "home", "end", "pageup", "pagedown", "enter", "space",
              *"abcdefghijklmnopqrstuvwxyz0123456789._")


class _Row(NamedTuple):
    """A row of a tree that shows: its node, its id, how deep it is and the index of its folder's row."""

    node: TreeNode
    id: str
    depth: int
    parent: Optional[int]


def _visible(nodes: Sequence[TreeNode], expanded: Any) -> List[_Row]:
    """The rows of a tree from top to bottom, without what closed folders hide."""
    rows: List[_Row] = []
    stack = [(iter(nodes), 0, None)]
    while stack:
        items, depth, parent = stack[-1]
        node = next(items, None)
        if node is None:
            stack.pop()
            continue
        node_id = node.id if node.id is not None else node.name
        rows.append(_Row(node, node_id, depth, parent))
        if node.children and node_id in expanded:
            stack.append((iter(node.children), depth + 1, len(rows) - 1))
    return rows


class _TreeKeys(_Component):
    """``tree`` remembering the row the keyboard is on, for callers that don't care."""

    nodes: Any = ()
    options: Any = None
    designer = False

    def setup(self) -> None:
        self.row: Optional[str] = None
        self.shown = False  # the outline only shows while the keyboard is in use

    def move(self, node_id: str) -> None:
        self.row, self.shown = node_id, True

    def clicked(self, handler: Any) -> Any:
        if handler is None:
            return None

        def run(node_id: str) -> Any:
            self.row, self.shown = node_id, False
            return handler(node_id)

        return run

    def render(self) -> Any:
        options = dict(self.options or {})
        for name in ("on_toggle", "on_select"):
            options[name] = self.clicked(options.get(name))
        return _tree(self.nodes, focused=self.row, on_focus=self.move, outlined=self.shown, **options).on(
            blur=self.left)

    def left(self) -> None:
        self.shown = False


# ---------------------------------------------------------------------------
# Context menu
# ---------------------------------------------------------------------------


@dataclass
class MenuItem:
    """One row of a ``ui.menu``: a label with an optional icon, shortcut, check mark or submenu chevron.

    Events:
        ``on_press()``: Message or callable sent when the row is clicked.
    """

    label: str
    on_press: Any = None
    icon: Optional[str] = None
    keys: Optional[str] = None
    disabled: bool = False
    danger: bool = False
    checked: Optional[bool] = None
    description: Optional[str] = None
    submenu: bool = False


SEPARATOR = "separator"


def menu(
    items: Sequence[Union[MenuItem, str]],
    *,
    width: float = 240,
    max_height: Optional[float] = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A floating context menu. Use ``ui.SEPARATOR`` between groups; a plain string is a header.

    A ``MenuItem`` with ``description`` shows a muted second line, and one with
    ``submenu=True`` ends with a chevron (open the next menu beside it in ``on_press``).
    ``max_height`` scrolls a long menu.

    In a ``ui.popover`` the keyboard works as soon as it opens: ↑/↓, Home and End move, typing
    jumps to an item by its first letters, Enter runs it and Escape closes the menu.
    """
    t = _theme(theme)
    options = [item for item in items if isinstance(item, MenuItem)]
    # One column for the check marks and the icons, two when an item has both, so the labels line up.
    slots = 2 if any(o.icon and o.checked is not None for o in options) else int(
        any(o.icon or o.checked is not None for o in options))
    rows: List[Any] = []
    for item in items:
        if isinstance(item, MenuItem):
            rows.append(_menu_row(t, item, slots))
        elif item == SEPARATOR:
            rows.append(_shared(t, ("menu_rule",), lambda: _core.container(
                _core.rule(thickness=1, color=line_on(t, "elevated")), padding=(4, 0))))
        else:
            rows.append(list_header(item, theme=t))
    body = _core.focus_group(_core.column(rows, width="fill"))
    if max_height is not None:
        body = _core.container(_core.scrollable(body, height="shrink", scroller=t.scrollbar,
                                                scroller_hover=t.scrollbar_hover, scrollbar_width=4),
                               max_height=max_height)
    return _core.container(
        body,
        width=width,
        padding=4,
        bg=t.elevated,
        border_color=t.border,
        border_width=1.0,
        radius=t.radius,
        shadow=(t.shadow, (0, 4), 16),
    )


def _menu_row(t: Theme, item: MenuItem, slots: int) -> _core.Widget:
    hover, danger = _shared(t, ("menu_colors",), lambda: (hover_on(t, "elevated"), ink(t, "error", 0.14, t.elevated)))
    if item.disabled:
        color = icon_color = t.text_disabled
    elif item.danger:
        color = icon_color = danger
        hover = alpha(t.error, 0.14)
    else:
        color, icon_color = t.text, t.icon_muted
    check = _icon("check", size=14, color=color) if item.checked else None
    glyph = _icon(item.icon, size=14, color=icon_color) if item.icon else None
    lead = [check, glyph] if slots == 2 else [check or glyph] if slots else []
    body = _core.text(item.label, size=13.5, color=color, wrap=False)
    if item.description:
        body = _core.column([body, _core.text(item.description, size=12, color=t.text_muted, wrap=False)], spacing=1)
    end = None
    if item.submenu:
        end = _icon("chevron-right", size=12, color=icon_color)
    elif item.keys:
        end = kbd(item.keys, theme=t, size="xs")
    return _core.button(
        _core.container(_core.row([*(part or _core.space(width=14) for part in lead),
                                   _core.container(body, width="fill", clip=True), end], spacing=8, align="center"),
                        height="fill", align_y="center"),
        None if item.disabled else item.on_press,
        padding=(0, 8),
        width="fill",
        height=42 if item.description else 28,
        bg="transparent",
        hover_bg=hover,
        pressed_bg=alpha(t.error, 0.22) if item.danger else mix(t.elevated, t.text, 0.14),
        color=color,
        radius=t.radius_sm,
        focus_bg=hover,
    )
