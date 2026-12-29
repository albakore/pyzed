"""Modals, the command palette, pickers and toasts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable, List, Optional, Sequence, Tuple

from .. import _core
from ..icons import icon as _icon
from ..theme import Theme, alpha, mix
from .base import _theme, hover_on, icon_button, kbd, line_on
from .inputs import input as _input
from .strings import text as _string


def layer(base: Any, overlay: Any = None, *, on_dismiss: Any = None, backdrop: Optional[str] = None,
          align_x: str = "center", align_y: str = "start", offset: float = 72,
          modal: Optional[bool] = None) -> _core.Widget:
    """Shows ``overlay`` (``ui.modal``, ``ui.command_palette``...) over ``base``.

    While it is open the focus is in it: it moves to the field in ``pz.autofocus`` (or to the first
    one) and back to where it was when it closes, Tab stays inside, and Escape or a click outside
    sends ``on_dismiss``. ``modal=False`` leaves ``base`` usable meanwhile; it is the default only
    without ``on_dismiss`` and ``backdrop``.

    With ``overlay=None`` only ``base`` shows. Wrap the view always, instead of only while something
    is open, wherever this is not the whole view of the window: ``base`` then keeps its scroll
    positions and what is being typed in it.

    Events:
        ``on_dismiss()``: Message or callable sent on close (Escape or a click outside).
    """
    if modal is None:
        modal = on_dismiss is not None or backdrop is not None
    return _core.layer(base, overlay, on_dismiss=on_dismiss, backdrop=backdrop, modal=modal, align_x=align_x,
                       align_y=align_y, padding=(offset, 16, 16, 16) if align_y == "start" else 16)


def modal(
    content: Any,
    *,
    title: Optional[str] = None,
    on_close: Any = None,
    width: Any = 480,
    footer: Iterable[Any] = (),
    description: Optional[str] = None,
    icon: Optional[str] = None,
    max_height: Optional[float] = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A dialog surface (use it as the ``overlay`` of ``ui.layer``).

    ``width`` is pixels or ``"sm"`` (360), ``"md"`` (480), ``"lg"`` (640) or ``"xl"`` (820).
    ``description`` is a muted line under the title and ``icon`` goes before it;
    ``max_height`` scrolls content taller than that, keeping the header and footer in view.
    The Escape key closes it too (it sends ``on_close``).

    Events:
        ``on_close()``: The close button or the Escape key.
    """
    t = _theme(theme)
    width = {"sm": 360, "md": 480, "lg": 640, "xl": 820}.get(width, width)
    header = None
    if title or on_close is not None:
        # a long title wraps: in one line it would push the close button out of the dialog
        heading = _core.text(title or "", size=15, weight="semibold", color=t.text, width="fill")
        if description:
            heading = _core.column([heading, _core.text(description, size=12.5, color=t.text_muted)], spacing=2,
                                   width="fill")
        header = _core.row(
            [
                _core.container(_icon(icon, size=16, color=t.icon), padding=(2 if description else 0, 0, 0, 0))
                if icon else None,
                heading,
                icon_button("x", on_close, size="sm", tooltip=_string("close"), keys="escape", theme=t)
                if on_close is not None else None,
            ],
            align="start" if description else "center",
            spacing=8,
        )
    footer = list(footer)
    if max_height is not None:
        content = _core.container(_core.scrollable(_core.container(content, padding=(0, 12, 0, 0)), height="shrink", scroller=t.scrollbar,
                                                   scroller_hover=t.scrollbar_hover, scrollbar_width=6),
                                  max_height=max_height)
    surface = _core.container(
        _core.column(
            [header, content, _core.row([_core.space(width="fill"), *footer], spacing=8) if footer else None],
            spacing=14,
        ),
        width=width,
        padding=16,
        bg=t.elevated,
        border_color=t.border,
        border_width=1.0,
        radius=t.radius + 4,
        shadow=(t.shadow, (0, 8), 28),
    )
    return surface if on_close is None else _core.focusable(surface, on_escape=on_close)


# ---------------------------------------------------------------------------
# Fuzzy matching (used by the command palette and file finder)
# ---------------------------------------------------------------------------


def fuzzy_match(query: str, candidate: str) -> Optional[Tuple[float, List[int]]]:
    """Returns ``(score, matched_positions)`` if every query char appears in order, else ``None``.

    Spaces in ``query`` are ignored. Runs of letters and starts of words score higher, and the
    matched letters are the closest together: "save" finds the "Save" of "Paste as new save".
    """
    if not query:
        return (0.0, [])
    q = query.lower().replace(" ", "")
    c = candidate.lower()
    whole = -1
    if len(c) == len(candidate):  # a few letters change length in lower case
        whole = c.find(q)
        while whole > 0 and c[whole - 1].isalnum():  # a word that starts with it is better
            later = c.find(q, whole + 1)
            if later < 0:
                whole = c.find(q)
                break
            whole = later
    if whole >= 0:
        positions = list(range(whole, whole + len(q)))
    else:
        positions = []
        start = 0
        for ch in q:
            found = c.find(ch, start)
            if found < 0:
                return None
            positions.append(found)
            start = found + 1
        # Going back from the last letter brings the others as close to it as they can be.
        end = positions[-1]
        for i in range(len(q) - 2, -1, -1):
            end = c.rfind(q[i], 0, end)
            if end > positions[i] and not _starts_word(candidate, positions[i]):
                positions[i] = end
            else:
                end = positions[i]
    score = 0.0
    for i, pos in enumerate(positions):
        if _starts_word(candidate, pos):
            score += 3
        if i and positions[i - 1] == pos - 1:
            score += 2  # consecutive
    score -= positions[-1] * 0.05 + len(candidate) * 0.01
    return (score, positions)


def _starts_word(text: str, index: int) -> bool:
    """Whether a word starts at ``index``: after a space or a sign, or the capital of "saveAs"."""
    if index >= len(text):
        return False
    if index == 0 or not text[index - 1].isalnum():
        return True
    return text[index].isupper() and text[index - 1].islower()


def fuzzy_filter(query: str, items: Sequence[Any], key: Callable[[Any], str] = str):
    """Filters and sorts ``items`` by fuzzy score. Returns ``[(item, positions), ...]``."""
    scored = []
    for order, item in enumerate(items):
        result = fuzzy_match(query, key(item))
        if result is not None:
            scored.append((-result[0], order, item, result[1]))
    if query:
        scored.sort(key=lambda s: (s[0], s[1]))
    return [(item, positions) for _, _, item, positions in scored]


def highlighted(text: str, positions: Sequence[int], *, color: str, match_color: str, size: float = 13.5,
                weight: Optional[str] = None) -> _core.Widget:
    """Text with the characters at ``positions`` emphasized (fuzzy match highlights)."""
    if not positions:
        return _core.text(text, size=size, color=color, weight=weight, ellipsis=True)
    marks = set(positions)
    runs: List[Tuple[str, bool]] = []
    for i, ch in enumerate(text):
        hit = i in marks
        if runs and runs[-1][1] == hit:
            runs[-1] = (runs[-1][0] + ch, hit)
        else:
            runs.append((ch, hit))
    return _core.row(
        [
            _core.text(run, size=size, color=match_color if hit else color, weight="semibold" if hit else weight,
                       wrap=False, ellipsis=i == len(runs) - 1)
            for i, (run, hit) in enumerate(runs)
        ]
    )


@dataclass
class PaletteItem:
    """One result of a ``ui.command_palette`` or ``ui.picker``: a label with optional shortcut, icon and detail.

    Events:
        ``on_press()``: Message or callable sent when the item is chosen.
    """

    label: str
    on_press: Any = None
    keys: Optional[str] = None
    icon: Optional[str] = None
    detail: Optional[str] = None


def picker(
    query: str,
    on_query: Any,
    items: Sequence[Tuple[PaletteItem, Sequence[int]]],
    *,
    selected: int = 0,
    placeholder: Optional[str] = None,
    input_id: str = "picker",
    on_submit: Any = None,
    on_move: Optional[Callable[[int], Any]] = None,
    width: float = 560,
    max_height: float = 340,
    empty_text: Optional[str] = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A searchable list in a floating surface (base of the command palette and file finder).

    ``items`` are ``(PaletteItem, matched_positions)`` pairs, e.g. from ``fuzzy_filter``. Only the
    rows in view are built, so the list can have thousands, and the ``selected`` one is always in view.
    With ``on_move`` the arrow keys (and Page Up/Down) move the selection while the field has the
    focus; keep the index it sends in ``selected``.

    Events:
        ``on_query(text)``: Callable that receives the new text.
        ``on_submit()``: Message or callable sent when Enter is pressed.
        ``on_move(index)``: Callable that receives the row the arrow keys move to.
    """
    t = _theme(theme)
    items = list(items)
    hover, chosen = hover_on(t, "elevated"), mix(t.elevated, t.text, 0.12)

    def row(index: int) -> _core.Widget:
        item, positions = items[index]
        left = _core.row(
            [
                _icon(item.icon, size=14, color=t.icon_muted) if item.icon else None,
                highlighted(item.label, positions, color=t.text, match_color=t.text_accent),
                _core.text(item.detail, size=12.5, color=t.text_muted, ellipsis=True) if item.detail else None,
            ],
            spacing=8,
            align="center",
        )
        return _core.button(
            _core.container(
                _core.row([_core.container(left, width="fill", clip=True),
                           kbd(item.keys, theme=t, size="xs") if item.keys else None], spacing=8, align="center"),
                height="fill",
                align_y="center",
            ),
            item.on_press,
            padding=(0, 10),
            width="fill",
            height=30,
            bg=chosen if index == selected else "transparent",
            hover_bg=chosen if index == selected else hover,
            color=t.text,
            radius=t.radius_sm,
            focusable=False,  # the arrow keys move the selection from the field
        )

    if items:
        found = _core.scrollable(
            _core.virtual_column(len(items), row, item_height=30, spacing=1, width="fill",
                                 reveal=selected if 0 <= selected < len(items) else None),
            height="shrink", scrollbar_width=6, scroller=t.scrollbar, scroller_hover=t.scrollbar_hover)
    else:
        nothing = _string("no_matches") if empty_text is None else empty_text
        found = _core.container(_core.text(nothing, size=13.5, color=t.text_muted), padding=(8, 10))
    search = _core.container(
        _input(query, on_query, placeholder=_string("search") if placeholder is None else placeholder, id=input_id,
               on_submit=on_submit, borderless=True, size="lg", theme=t),
        padding=(6, 6),
        width="fill",
    )

    def key(event: Any) -> Any:
        step = {"up": -1, "down": 1, "pageup": -10, "pagedown": 10}.get(event.key)
        if step is None or not items:
            return None
        if abs(step) == 1:
            return on_move((selected + step) % len(items))  # past the last row comes the first
        return on_move(max(0, min(selected + step, len(items) - 1)))

    surface = _core.container(
        _core.column(
            [
                search,
                _core.rule(thickness=1, color=line_on(t, "elevated")),
                _core.container(found, max_height=max_height, padding=6, width="fill"),
            ]
        ),
        width=width,
        bg=t.elevated,
        border_color=t.border,
        border_width=1.0,
        radius=t.radius + 2,
        shadow=(alpha("#000000", 0.35 if t.is_dark else 0.15), (0, 8), 32),
        clip=True,
    )
    return surface if on_move is None else surface.on(key_down=key)


def command_palette(
    query: str,
    on_query: Any,
    commands: Sequence[PaletteItem],
    *,
    selected: int = 0,
    on_submit: Any = None,
    on_move: Optional[Callable[[int], Any]] = None,
    placeholder: Optional[str] = None,
    input_id: str = "command-palette",
    theme: Optional[Theme] = None,
    **kwargs,
) -> _core.Widget:
    """Zed's command palette: fuzzy-filters ``commands`` by ``query`` and shows their key bindings.

    Events:
        ``on_query(text)``: Callable that receives the new text.
        ``on_submit()``: Message or callable sent when Enter is pressed.
        ``on_move(index)``: Callable that receives the row the arrow keys move to.
    """
    matches = fuzzy_filter(query, commands, key=lambda c: c.label)
    return picker(query, on_query, matches, selected=selected,
                  placeholder=_string("command") if placeholder is None else placeholder, input_id=input_id,
                  on_submit=on_submit, on_move=on_move, theme=theme, **kwargs)


# ---------------------------------------------------------------------------
# Toasts
# ---------------------------------------------------------------------------

_KIND_ICONS = {"info": "info", "success": "circle-check", "warning": "triangle-alert", "error": "circle-x"}


def toast(
    title: str,
    message: Optional[str] = None,
    *,
    kind: str = "info",
    icon: Optional[str] = None,
    on_dismiss: Any = None,
    actions: Iterable[Any] = (),
    width: float = 340,
    progress: Optional[float] = None,
    on_press: Any = None,
    theme: Optional[Theme] = None,
) -> _core.Widget:
    """A notification card. kind: "info" | "success" | "warning" | "error".

    ``progress`` (0 to 1) draws a thin bar at the bottom: the time left before it closes,
    or a download. ``on_press`` makes the card clickable (open what it is about).

    Events:
        ``on_dismiss()``: Message or callable sent on close.
        ``on_press()``: Makes the card clickable.
    """
    t = _theme(theme)
    color = t.color(kind)
    actions = list(actions)
    bar = None
    if progress is not None:
        bar = _core.progress_bar(max(0.0, min(progress, 1.0)), min=0.0, max=1.0, width="fill", height=2,
                                 accent=color, bg=alpha(t.text, 0.08), radius=1)
    inside = _core.row(
            [
                _core.container(_icon(icon or _KIND_ICONS.get(kind, "bell"), size=16, color=color), padding=(1, 0, 0, 0)),
                _core.column(
                    [
                        _core.text(title, size=13.5, weight="medium", color=t.text),
                        _core.text(message, size=12.5, color=t.text_muted) if message else None,
                        _core.row(actions, spacing=6) if actions else None,
                        bar,
                    ],
                    spacing=6,
                    width="fill",
                ),
                icon_button("x", on_dismiss, size="xs", tooltip=_string("close"), theme=t)
                if on_dismiss is not None else None,
            ],
            spacing=10,
        )
    look = dict(width=width, padding=12, bg=t.elevated, border_color=t.border, border_width=1.0, radius=t.radius + 2,
                shadow=(t.shadow, (0, 4), 18))
    if on_press is None:
        return _core.container(inside, **look)
    return _core.button(inside, on_press, color=t.text, hover_bg=mix(t.elevated, t.text, 0.04),
                        pressed_bg=mix(t.elevated, t.text, 0.07), focus_color=t.border_focused, **look)


def toasts(base: Any, items: Sequence[Any], *, spacing: float = 8) -> _core.Widget:
    """Shows ``items`` (usually ``toast(...)``) stacked in the bottom-right corner over ``base``."""
    column = _core.column(list(items), spacing=spacing, align="end") if items else None
    return _core.layer(base, column, modal=False, align_x="end", align_y="end", padding=(16, 16, 40, 16))
