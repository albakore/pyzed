"""Several sizes: the form in front on the canvas in more than one size at once.

Each size is a frame with the form as it is laid out in a window that large (the anchors, the rows and the grids
at work), next to the design. They are all the same form: what is selected, moved, written or changed in one is
in every other. The frame used last is the one *in hand*: it has the handles, the guides and the quick bar, and
``Designer.rects`` and ``Designer.pointer`` are about it.

``Sizes`` is the state of one document (``state(doc)``). The sizes themselves are saved with the form
(``Form.sizes``) once they are changed; until then there are two, picked from the design's (``starting``).
"""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING, Any, Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

from .. import _core, anchors, ui
from ..icons import icon as _icon
from ..theme import Theme
from ..ui.base import TEXT_SIZES
from . import canvas as _canvas
from . import components as _components
from . import layout as _layout
from . import prop_editors
from .locale import tr
from .model import Control, Form

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

Rect = Tuple[float, float, float, float]
Size = Tuple[float, float]

#: The sizes offered by name, with their icon.
PRESETS: Tuple[Tuple[str, str, Size], ...] = (
    ("Phone", "smartphone", (390, 844)),
    ("Tablet", "tablet", (820, 1180)),
    ("Laptop", "laptop", (1280, 720)),
    ("Desktop", "monitor", (1920, 1080)),
)
#: A form narrower than the first number is a phone, and than the second one a tablet.
PHONE, TABLET = 520.0, 900.0
#: From this width of the canvas the toolbar has room to say what several sizes are for.
ROOMY = 1080.0
#: How many sizes there can be besides the design's.
MOST = 7
#: The least and the largest size a frame can have.
SMALLEST: Size = (120.0, 80.0)
LARGEST: Size = (7680.0, 4320.0)
#: Space between two frames, and between a row of frames and the captions of the next.
GAP = 40.0
ROW_GAP = 28.0
#: The height of the caption over a frame, on the screen.
CAPTION = 30.0
#: How much larger than the frames the captions can be drawn, to be read when the canvas is far away.
LARGEST_CAPTION = 5.0
#: The width of a letter, in parts of the size of its text (a little more than most take), and the text of a
#: heading of each level: how far a text reaches is worked out with them.
LETTER = 0.6
HEADINGS = {"1": "2xl", "2": "xl", "3": "lg"}
MENU_WIDTH = 250
#: The height of the two fields over the menu of a frame.
HEAD = 36.0


class Frame(NamedTuple):
    """One of the sizes on the canvas: where it is in what the board shows, and how large."""

    #: Its place in the sizes; ``None`` is the design.
    index: Optional[int]
    x: float
    y: float
    width: float
    height: float

    @property
    def size(self) -> Size:
        return (self.width, self.height)


class Sizes:
    """The several sizes of one document."""

    def __init__(self, doc: Any) -> None:
        self.doc = doc
        #: Whether they are asked for (they do not show while the form is being tried).
        self.on = False
        self.view = _canvas.CanvasView()
        #: The frame in hand; ``None`` is the design.
        self.hand: Optional[int] = None
        #: The frames in each row of the canvas, the widest row first.
        self.rows: List[List[Optional[int]]] = []
        #: How many times larger than on the screen the captions are drawn, to be read from where all fits.
        self.scale = 1.0
        #: Where the pointer is in a frame that is not in hand.
        self.over: Tuple[Optional[int], float, float] = (None, 0.0, 0.0)
        #: The open menu: of a frame (its index, ``None`` the design) or ``"add"``, and its place in the window.
        self.menu: Optional[Tuple[Any, float, float]] = None
        #: The design's size when it began to be dragged: the sizes picked from it wait until it is let go.
        self.held: Optional[Size] = None
        #: What does not fit in each frame, and what it was worked out from (see ``crowded``).
        self.crowded: Dict[Optional[int], Tuple[Any, List[str]]] = {}

    @property
    def shown(self) -> bool:
        """Whether the canvas shows them."""
        if not self.on:
            return False
        from .try_mode import trying

        return not trying(self.doc)

    # -- which sizes there are ---------------------------------------------------------------------
    def listed(self) -> List[Size]:
        """The sizes besides the design's."""
        form = self.doc.form
        if form.sizes:
            return [(float(w), float(h)) for w, h in form.sizes[:MOST]]
        return starting(self.held or (form.width, form.height))

    def frames(self) -> List[Frame]:
        """Every frame, the design first, where it is on the canvas."""
        form = self.doc.form
        sizes: Dict[Optional[int], Size] = {None: (form.width, form.height), **dict(enumerate(self.listed()))}
        if {i for row in self.rows for i in row} != set(sizes):
            self.rows, _zoom = arrange(sizes, (1000.0, 700.0))
        if self.hand not in sizes:
            self.hand = None
        found: Dict[Optional[int], Frame] = {}
        y = 0.0
        for row in self.rows:
            x = 0.0
            y += CAPTION * self.scale
            for index in row:
                width, height = sizes[index]
                found[index] = Frame(index, x, y, width, height)
                x += width + GAP
            y += max(sizes[index][1] for index in row) + ROW_GAP
        return [found[index] for index in sizes]

    def frame(self, index: Optional[int]) -> Frame:
        """The frame ``index`` (the design when it is not there)."""
        frames = self.frames()
        return next((f for f in frames if f.index == index), frames[0])

    @property
    def in_hand(self) -> Frame:
        """The frame in hand."""
        return self.frame(self.hand)

    def arrange(self, room: Size) -> None:
        """Puts the frames in the rows that show them largest in ``room``, the space of the canvas."""
        form = self.doc.form
        sizes: Dict[Optional[int], Size] = {None: (form.width, form.height), **dict(enumerate(self.listed()))}
        self.rows, zoom = arrange(sizes, (room[0] - 2 * _MARGIN, room[1] - 2 * _MARGIN))
        self.scale = min(max(1 / zoom, 1.0), LARGEST_CAPTION)

    def set(self, sizes: Sequence[Size]) -> None:
        """Keeps ``sizes`` as the ones of the form."""
        self.doc.form.sizes = [[round(w), round(h)] for w, h in sizes]


_MARGIN = 24.0


def state(doc: Any) -> Sizes:
    """The several sizes of document ``doc`` (made the first time)."""
    found = doc.__dict__.get("_sizes")
    if found is None:
        found = doc._sizes = Sizes(doc)
    return found


def shown(doc: Any) -> bool:
    """Whether the canvas of ``doc`` shows several sizes."""
    found = doc.__dict__.get("_sizes")
    return found is not None and found.shown


def hand(d: "Designer") -> Optional[Frame]:
    """The frame in hand of the document in front, or ``None`` when it is its design (or there is only one)."""
    found = d.doc.__dict__.get("_sizes")
    if found is None or found.hand is None or not found.shown:
        return None
    frame = found.in_hand
    return frame if frame.index is not None else None


def starting(design: Size) -> List[Size]:
    """The sizes a form starts with: a narrow one, and a large one as wide as the other two side by side."""
    width, height = design
    narrow = 390.0 if width >= PHONE else max(round(width * 0.7), SMALLEST[0])
    return [(narrow, height), (min(narrow + GAP + width, LARGEST[0]), height)]


def arrange(sizes: Dict[Optional[int], Size], room: Size) -> Tuple[List[List[Optional[int]]], float]:
    """The rows that show ``sizes`` largest in ``room``, and the zoom they show at: from narrow to wide, the
    widest on the first row."""
    order = sorted(sizes, key=lambda i: (sizes[i][0], sizes[i][1], -1 if i is None else i))
    best: Tuple[float, List[List[Optional[int]]]] = (0.0, [order])
    for count in range(len(order)):
        for cuts in combinations(range(1, len(order)), count):
            edges = [0, *cuts, len(order)]
            rows = [order[a:b] for a, b in zip(edges, edges[1:])]
            width = max(sum(sizes[i][0] for i in row) + GAP * (len(row) - 1) for row in rows)
            height = sum(max(sizes[i][1] for i in row) for row in rows) + ROW_GAP * (len(rows) - 1)
            zoom = min(room[0] / width, max(room[1] - CAPTION * len(rows), 1.0) / height, 1.0)
            if zoom > best[0] * 1.02:  # the same rows unless another way is clearly better
                best = (zoom, rows)
    return best[1][::-1], max(best[0], 0.01)


def name_of(size: Size, design: Size, index: Optional[int] = 0) -> Tuple[str, str]:
    """What the frame of ``size`` is called next to the design's, and its icon."""
    if index is None:
        return "Design", "app-window"
    for name, icon, preset in PRESETS:
        if size in (preset, preset[::-1]):
            return name, icon
    width = size[0]
    icon = "smartphone" if width < PHONE else "tablet" if width < TABLET else "monitor"
    if width != design[0]:
        return ("Narrow" if width < design[0] else "Large"), icon
    if size[1] != design[1]:
        return ("Short" if size[1] < design[1] else "Tall"), icon
    return "Same size", icon


# -- turning them on and off, and what is done to them ------------------------------------------------------

def available(d: "Designer") -> bool:
    """Whether the document in front has sizes: a form or a component."""
    return not d.nothing_open and not getattr(d.doc, "is_shader", False)


def set_on(d: "Designer", on: bool) -> Any:
    """Shows the document in front in several sizes, or only the design. A form being tried goes back to it."""
    if not available(d):
        return None
    from . import try_mode

    ended = try_mode.stop(d) if try_mode.active(d) else None
    d.text_editor.finish()
    d.menu = d.drag = None
    found = state(d.doc)
    changed, found.on = found.on != on, on
    found.menu = None
    if on and changed:
        fit(d)
    d.focus = "canvas"
    return ended


def toggle(d: "Designer") -> Any:
    """Between several sizes and only the design."""
    return set_on(d, not (available(d) and shown(d.doc)))


def fit(d: "Designer") -> None:
    """Puts the frames where they show largest, and shows them all."""
    from .try_mode import canvas_size

    found = state(d.doc)
    found.arrange(canvas_size(d))
    found.view.show()


def take(d: "Designer", index: Optional[int]) -> None:
    """Something was pressed in the frame ``index``: it is the one in hand from now on."""
    found = state(d.doc)
    if found.hand == index:
        return
    d.text_editor.finish()
    found.hand = index
    if found.over[0] == index:
        d.pointer = found.over[1:]
    d.over_form = True


def moved(d: "Designer", index: Optional[int], x: float, y: float) -> Any:
    """The pointer moved over the frame ``index``, in its form's coordinates."""
    found = state(d.doc)
    if found.hand != index:
        found.over = (index, x, y)
        if d.carry is None or not d.carry.moved:
            return _core.UNCHANGED
        take(d, index)  # what is dragged out of a panel goes where it is let go
    return d.pointer_moved(x, y)


def entered(d: "Designer", index: Optional[int]) -> Any:
    """The pointer entered the frame ``index``."""
    if state(d.doc).hand != index:
        return _core.UNCHANGED
    return d.enter_form()


def left(d: "Designer", index: Optional[int]) -> Any:
    """The pointer left the frame ``index``."""
    if state(d.doc).hand != index:
        return _core.UNCHANGED
    return d.exit_form()


def nearest(d: "Designer", x: float, y: float) -> None:
    """A press on the canvas between the frames: the closest one is in hand."""
    def away(f: Frame) -> float:
        dx = max(f.x - x, 0.0, x - f.x - f.width)
        dy = max(f.y - y, 0.0, y - f.y - f.height)
        return dx * dx + dy * dy

    take(d, min(state(d.doc).frames(), key=away).index)


def _changed(d: "Designer", change: Callable[[List[Size]], Any]) -> None:
    """Changes the list of sizes as one step that can be undone, and shows them all again."""
    found = state(d.doc)
    sizes = found.listed()
    change(sizes)
    found.set(sizes)
    found.menu = None
    d.doc.commit()
    if found.shown:
        fit(d)


def add(d: "Designer", size: Size) -> None:
    """Adds a frame of ``size``."""
    if len(state(d.doc).listed()) < MOST:
        _changed(d, lambda sizes: sizes.append(size))


def remove(d: "Designer", index: int) -> None:
    """Takes the frame ``index`` away."""
    found = state(d.doc)
    if found.hand is not None and found.hand >= index:
        found.hand = None
    _changed(d, lambda sizes: sizes.pop(index))


def resize(d: "Designer", index: Optional[int], size: Size, group: Optional[str] = None) -> None:
    """Gives the frame ``index`` another size; the design's is the one of the form itself, whose controls follow
    their anchors. ``group`` joins the steps of the same field into one."""
    size = bounded(size)
    form, found = d.doc.form, state(d.doc)
    if index is not None:
        sizes = found.listed()
        sizes[index] = size
        found.set(sizes)
    else:
        before = (form.width, form.height)
        form.width, form.height = size
        d.doc.reflow(None, before)
    d.doc.commit(group=group)


def bounded(size: Size) -> Size:
    """``size`` within what a frame can have."""
    return (min(max(size[0], SMALLEST[0]), LARGEST[0]), min(max(size[1], SMALLEST[1]), LARGEST[1]))


def pick(d: "Designer", index: Optional[int], size: Size) -> None:
    """A size chosen in the menu of the frame ``index``."""
    resize(d, index, size)
    state(d.doc).menu = None
    fit(d)


def make_design(d: "Designer", index: int) -> None:
    """The design gets the size of the frame ``index``, which stays with the one the design had."""
    found, form = state(d.doc), d.doc.form
    sizes = found.listed()
    before = (form.width, form.height)
    size, sizes[index] = sizes[index], before
    found.set(sizes)
    form.width, form.height = size
    d.doc.reflow(None, before)
    d.doc.commit()
    found.hand = None
    found.menu = None
    fit(d)


def closer(d: "Designer", index: Optional[int]) -> None:
    """Shows the frame ``index`` as large as it fits."""
    found = state(d.doc)
    found.menu = None
    take(d, index)
    frame = found.in_hand
    over = CAPTION * found.scale
    found.view.show((0.0, -over, frame.width, frame.height + over), most=1.0)


# -- dragging them ----------------------------------------------------------------------------------------

def press_edge(d: "Designer", index: Optional[int], edge: str) -> None:
    """Mouse press on the right side (``"e"``), the bottom (``"s"``) or the corner (``"se"``) of a frame."""
    take(d, index)
    if index is None:
        d.press_form_grip(edge)
        return
    d.focus = "canvas"
    frame = state(d.doc).in_hand
    d._start("size", handle=edge, rects={"": (0.0, 0.0, frame.width, frame.height)})
    assert d.drag is not None
    d.drag.sizes = [list(size) for size in d.doc.form.sizes]


def drag_edge(d: "Designer", dx: float, dy: float) -> None:
    """The edge of the frame in hand follows the pointer."""
    drag, found = d.drag, state(d.doc)
    if drag is None or found.hand is None:
        return
    _x, _y, width, height = drag.rects[""]
    edge = drag.handle or "se"
    sizes = found.listed()
    sizes[found.hand] = bounded((width + (dx if "e" in edge else 0), height + (dy if "s" in edge else 0)))
    found.set(sizes)


def to_design(form: Form, control: Control, frame: Size, rects: Dict[str, Rect]) -> None:
    """``control`` was put at a place of the frame of size ``frame``, whose rectangles are ``rects``: moves it to
    where the design has it for its anchors to take it there."""
    parent = form.get(control.parent) if control.parent else None
    design = (parent.width, parent.height) if parent is not None else (form.width, form.height)
    actual = rects[parent.name][2:] if parent is not None and parent.name in rects else frame
    x, y, _w, _h = anchors.place(control.rect, control.anchor, design, actual, min_size=control.min_size,
                                 max_size=control.max_size, pivot=control.pivot)
    control.x = _within(2 * control.x - x, control.width, design[0])
    control.y = _within(2 * control.y - y, control.height, design[1])


def _within(at: float, length: float, room: float) -> int:
    """``at``, or the closest place in the design when there it would be out of sight."""
    if at >= room or at + length <= 0:
        at = min(max(at, 0.0), max(room - length, 0.0))
    return round(at)


def crowded(doc: Any, frame: Frame) -> List[str]:
    """The controls that do not fit in ``frame``: they leave what holds them or cover another one, and in the
    design they do not. An anchor (or a row) is what they need. Worked out again when the form changes, not while
    something in it is being dragged."""
    if frame.index is None:
        return []
    found = state(doc).crowded
    key = (doc.history.snapshot, frame.size)
    if frame.index not in found or found[frame.index][0] != key:
        found[frame.index] = (key, does_not_fit(doc.form, frame.size))
    return found[frame.index][1]


def does_not_fit(form: Form, size: Size) -> List[str]:
    """The controls of ``form`` that in a window of ``size`` leave what holds them or cover another one, and in
    the design do not. The designer marks them on the canvas and ``check_form`` of the MCP server tells of them."""
    before, now = _layout.resolve(form), _layout.resolve(form, size)
    groups: Dict[Optional[str], List[Control]] = {}
    for c in form.controls:
        if c.name in now and _components.spec(c.type).visual and _layout.visible(form, c) \
                and not _layout.managed(form, c):
            groups.setdefault(c.parent, []).append(c)
    out: Dict[str, None] = {}
    for parent, controls in groups.items():
        room, had = (now[parent], before[parent]) if parent in now else (
            (0.0, 0.0, *size), (0.0, 0.0, form.width, form.height))
        for c in controls:
            if _outside(_inked(form, c, now[c.name]), room) and not _outside(_inked(form, c, before[c.name]), had):
                out[c.name] = None
        inked = sorted(((_inked(form, c, now[c.name]), c) for c in controls), key=lambda pair: pair[0][0])
        for i, (a, first) in enumerate(inked):
            for b, second in inked[i + 1:]:
                if b[0] >= a[0] + a[2]:  # from here on, all are at its right
                    break
                if _overlap(a, b) and not _overlap(_inked(form, first, before[first.name]),
                                                   _inked(form, second, before[second.name])):
                    out[first.name] = out[second.name] = None
    return [c.name for c in form.controls if c.name in out]


def misfits(form: Form) -> Dict[Size, List[str]]:
    """What ``does_not_fit`` in each size of the form that has something so: its own ``sizes``, or the narrow one
    every form starts with. ``{}`` for a window that keeps its size."""
    if not form.resizable:
        return {}
    checked = [(float(w), float(h)) for w, h in form.sizes[:MOST]] or starting((form.width, form.height))[:1]
    found = {size: does_not_fit(form, size) for size in checked}
    return {size: names for size, names in found.items() if names}


def _inked(form: Form, c: Control, rect: Rect) -> Rect:
    """The part of a control's box that shows something: a short text in a wide box leaves the rest of it empty,
    and there another control covers nothing."""
    if c.type not in ("label", "heading"):
        return rect
    if (c.style or {}).get("background"):
        return rect
    size = (c.style or {}).get("size") or (
        HEADINGS.get(str(c.props.get("level")), "md") if c.type == "heading" else c.props.get("size", "md"))
    points = TEXT_SIZES.get(size, 14.0) if isinstance(size, str) else float(size)
    width = max(map(len, str(c.props.get("text", "")).split("\n"))) * points * LETTER
    x, y, w, h = rect
    if width >= w:
        return rect
    align = c.props.get("align", "left")
    if form.direction == "rtl":
        align = {"left": "right", "right": "left"}.get(align, align)
    return (x + {"center": (w - width) / 2, "right": w - width}.get(align, 0.0), y, width, h)


def _outside(rect: Rect, room: Rect) -> bool:
    x, y, w, h = room
    return rect[0] < x - 1 or rect[1] < y - 1 or rect[0] + rect[2] > x + w + 1 or rect[1] + rect[3] > y + h + 1


def _overlap(a: Rect, b: Rect) -> bool:
    return a[0] + 1 < b[0] + b[2] and b[0] + 1 < a[0] + a[2] and a[1] + 1 < b[1] + b[3] and b[1] + 1 < a[1] + a[3]


# -- what is drawn over and around the frames ---------------------------------------------------------------

def caption(d: "Designer", frame: Frame, t: Theme) -> Any:
    """The name and the size over a frame, always as large on the screen; pressing it selects the form."""
    found, form = state(d.doc), d.doc.form
    u = min(found.view.unit, found.scale)
    name, icon = name_of(frame.size, (form.width, form.height), frame.index)
    design = frame.index is None
    room = frame.width / u
    bad = crowded(d.doc, frame)
    size_text = f"{frame.width:g} × {frame.height:g}"
    title = tr(name)
    whole = room > (110 if bad else 70) + len(title) * 7.5 + len(size_text) * 7.4

    def press() -> None:
        take(d, frame.index)
        d.press_title()

    def open_menu() -> None:
        press()
        found.menu = (frame.index, *d.window_pointer)

    row = _core.row([
        _icon(icon, size=14 * u, color=t.accent if design else t.icon_muted),
        _core.text(title, size=13 * u, weight="medium", color=t.text, wrap=False, ellipsis=True),
        _core.text(size_text, size=12 * u, font="mono", color=t.text_muted, wrap=False) if whole else None,
    ], spacing=7 * u, align="center")
    label = _core.mouse_area(_core.container(row, height=CAPTION * u, width="fill", align_y="center", clip=True),
                             on_press=press, on_double_click=lambda: closer(d, frame.index), on_right_press=open_menu)
    def select_bad() -> None:
        press()
        d.doc.select([name for name in bad if d.doc.form.get(name) is not None])
        d._selection_changed()

    warning = None
    if bad:
        named = ", ".join(bad[:6]) + (f" +{len(bad) - 6}" if len(bad) > 6 else "")
        warning = ui.tooltip(
            _core.button(_core.row([_icon("triangle-alert", size=13 * u, color=t.warning),
                                    _core.text(str(len(bad)), size=12 * u, color=t.warning, wrap=False)],
                                   spacing=4 * u, align="center"),
                         select_bad, padding=(3 * u, 5 * u), bg="transparent", hover_bg=t.ghost_hover,
                         radius=t.radius_sm * u),
            tr("They do not fit in this size: {names}. Press to select them; their anchors say what they follow.",
               names=named), position="top", theme=t)
    more = _core.button(_icon("ellipsis", size=15 * u, color=t.icon_muted), open_menu, padding=(3 * u, 5 * u),
                        bg="transparent", hover_bg=t.ghost_hover, radius=t.radius_sm * u)
    return _core.pin(_core.row([label, warning, more], width=frame.width, height=CAPTION * u, align="center"),
                     x=frame.x, y=frame.y - CAPTION * u - 2 * u)


def edges(d: "Designer", frame: Frame, t: Theme) -> List[Any]:
    """The sides and the corner of a frame, which are dragged to give it another size."""
    u = min(d.canvas.unit, LARGEST_CAPTION)
    x, y, width, height = frame.x, frame.y, frame.width, frame.height
    strip, corner = min(8 * u, GAP / 3), min(16 * u, GAP * 0.8)

    def area(edge: str, w: float, h: float, cursor: str, content: Any = None) -> Any:
        return _core.mouse_area(_core.container(content, width=w, height=h, center=True),
                                on_press=lambda: press_edge(d, frame.index, edge), cursor=cursor)

    return [
        _core.pin(area("e", strip, height, "resize-horizontal"), x=x + width, y=y),
        _core.pin(area("s", width, strip, "resize-vertical"), x=x, y=y + height),
        _core.pin(area("se", corner, corner, "resize-diagonal-down",
                       _icon("move-diagonal-2", size=corner * 0.75, color=t.icon_muted)), x=x + width, y=y + height),
    ]


def outline(frame: Frame, t: Theme, u: float) -> Any:
    """The border of a frame: the design's is the one with color."""
    design = frame.index is None
    line = (1.5 if design else 1.0) * u
    return _core.pin(_core.container(width=frame.width + 2 * line, height=frame.height + 2 * line,
                                     radius=t.radius + line, border_width=line,
                                     border_color=t.accent if design else t.border), x=frame.x - line, y=frame.y - line)


def menu_at(d: "Designer", t: Theme) -> Optional[Tuple[Any, float, float]]:
    """The open menu of a frame, or the one that adds a size, and where it goes in the window."""
    if not menu_open(d):
        return None
    found = state(d.doc)
    assert found.menu is not None
    index, x, y = found.menu
    form = d.doc.form
    design = (form.width, form.height)
    sizes = found.listed()
    if index == "add":
        head = None
        rows: List[Any] = [ui.MenuItem(_sized(tr(name), size), lambda s=size: add(d, s), icon=icon)
                           for name, icon, size in PRESETS]
        rows += [ui.SEPARATOR,
                 ui.MenuItem(_sized(tr("Like the design"), design), lambda: add(d, design), icon="app-window")]
    else:
        if index is not None and index >= len(sizes):
            return None
        size = design if index is None else sizes[index]

        def setter(axis: int) -> Callable[[float], Any]:
            def change(value: float) -> None:
                now = [form.width, form.height] if index is None else list(found.listed()[index])
                now[axis] = float(value)
                resize(d, index, (now[0], now[1]), group=f"size:{index}:{axis}")
            return change

        head = prop_editors.pair(
            prop_editors.number(size[0], setter(0), t, min=SMALLEST[0], max=LARGEST[0], tag="W", tip="Width"),
            prop_editors.number(size[1], setter(1), t, min=SMALLEST[1], max=LARGEST[1], tag="H", tip="Height"))
        rows = [ui.MenuItem(_sized(tr(name), preset), lambda s=preset: pick(d, index, s), icon=icon,
                            disabled=size == preset) for name, icon, preset in PRESETS]
        rows += [
            ui.MenuItem(_sized(tr("Rotate"), size[::-1]), lambda: pick(d, index, size[::-1]), icon="rotate-cw",
                        disabled=size[0] == size[1]),
            ui.SEPARATOR,
            ui.MenuItem(tr("Zoom in on it"), lambda: closer(d, index), icon="zoom-in"),
        ]
        if index is not None:
            rows += [
                ui.MenuItem(tr("Use it for the design"), lambda: make_design(d, index), icon="pencil-ruler"),
                ui.SEPARATOR,
                ui.MenuItem(tr("Remove"), lambda: remove(d, index), icon="trash-2", danger=True,
                            disabled=len(sizes) < 2),
            ]
    lines = sum(1 for row in rows if row == ui.SEPARATOR)
    tall = (len(rows) - lines) * 28 + lines * 10 + 12 + (HEAD if head is not None else 0)
    content = ui.menu(rows, width=MENU_WIDTH, theme=t)
    if head is not None:
        content = _core.container(_core.column([
            _core.container(head, padding=(8, 8, 2, 8), height=HEAD), content.style(
                {"border_width": 0, "background": "transparent", "shadow": None})]),
            width=MENU_WIDTH, bg=t.elevated, border_color=t.border, border_width=1, radius=t.radius,
            shadow=(t.shadow, (0, 4), 16))
    width, height = d.panes.window_size()
    if x + MENU_WIDTH > width - 4:
        x = max(x - MENU_WIDTH, 4)
    if y + tall > height - 4:
        y = max(height - tall - 4, 4)
    return content, x, y


def _sized(name: str, size: Size) -> str:
    return f"{name} · {size[0]:g} × {size[1]:g}"


def menu_open(d: "Designer") -> bool:
    """Whether the menu of a frame, or the one that adds a size, is open."""
    return shown(d.doc) and state(d.doc).menu is not None


def close_menu(d: "Designer") -> None:
    """Closes the menu of the frames."""
    state(d.doc).menu = None


def toolbar_tools(d: "Designer", t: Theme, *, hint: bool = True) -> List[Any]:
    """What the toolbar has while there are several sizes: a button that adds one and, with ``hint``, what they
    are for."""
    found = state(d.doc)

    def open_menu() -> None:
        found.menu = ("add", *d.window_pointer)

    full = len(found.listed()) >= MOST
    tools = [ui.button(tr("Size"), open_menu, icon="plus", size="sm", variant="ghost", disabled=full,
                       tooltip=tr("Add another size"), theme=t)]
    if hint:
        tools += [_core.space(width=8), _icon("info", size=13, color=t.icon_muted), _core.space(width=6),
                  ui.label(tr("What you change in one shows in all"), size="xs", color="text_muted", wrap=False,
                           theme=t)]
    return tools
