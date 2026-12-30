"""How the canvas is looked at and what the held keys do to its gestures.

``CanvasView`` is where one document's canvas is: its zoom and what was asked to be in view. The native
board (``_core.board``) scrolls and zooms on its own and only reports a new zoom, so the selection's handles
and labels, drawn inside the form, keep their size on screen (``CanvasView.unit``).

The keys work as in Figma: Shift or Ctrl adds to the selection, Shift keeps a move on one axis and a resize in
proportion, Alt duplicates what is dragged and measures the distance to other controls, and Ctrl turns
snapping off for a moment.
"""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set, Tuple

from .. import _core
from . import components as _components
from . import geometry

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

Rect = Tuple[float, float, float, float]

#: The zooms the zoom in and out commands stop at.
ZOOMS = (0.1, 0.25, 0.33, 0.5, 0.67, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 6.0, 8.0)
MIN_ZOOM, MAX_ZOOM = ZOOMS[0], ZOOMS[-1]
#: The largest zoom "Zoom to selection" goes to: a small button does not fill the window.
SELECTION_ZOOM = 3.0

_ids = itertools.count(1)


class CanvasView:
    """The zoom of one document's canvas and the last "show this" asked of its board."""

    def __init__(self) -> None:
        self.id = f"canvas:{next(_ids)}"
        self.zoom = 1.0
        #: Counts the times something was asked to be brought into view (the board acts when it changes).
        self.fit = 0
        #: What to bring into view, in form coordinates; ``None`` is the whole form.
        self.area: Optional[Rect] = None
        #: The largest zoom it is brought into view with.
        self.most = 1.0

    @property
    def unit(self) -> float:
        """One pixel of the screen in form coordinates: what must not grow with the zoom is measured in it."""
        return 1.0 / self.zoom

    @property
    def label(self) -> str:
        """The zoom as shown in the status bar (``"83%"``)."""
        return f"{self.zoom * 100:.0f}%"

    def show(self, area: Optional[Rect] = None, most: Optional[float] = None) -> None:
        """Brings ``area`` (the whole form when ``None``) into view, no larger than ``most``."""
        self.area = area
        self.most = most or (1.0 if area is None else SELECTION_ZOOM)
        self.fit += 1

    def step(self, direction: int) -> None:
        """Goes to the next larger (``1``) or smaller (``-1``) zoom of ``ZOOMS``; ``0`` goes back to 100%."""
        if direction > 0:
            self.zoom = next((z for z in ZOOMS if z > self.zoom + 0.005), MAX_ZOOM)
        elif direction < 0:
            self.zoom = next((z for z in reversed(ZOOMS) if z < self.zoom - 0.005), MIN_ZOOM)
        else:
            self.zoom = 1.0


def view(doc: Any) -> CanvasView:
    """The canvas view of document ``doc`` (made the first time it is shown). Its several sizes have their own."""
    sizes = doc.__dict__.get("_sizes")
    if sizes is not None and sizes.shown:
        return sizes.view
    found = doc.__dict__.get("_canvas_view")
    if found is None:
        found = doc._canvas_view = CanvasView()
    return found


def held(*names: str) -> bool:
    """Whether any of the modifier keys ``names`` (``"shift"``, ``"alt"``, ``"ctrl"``, ``"cmd"``) is down."""
    down = _core.modifiers()
    return any(name in down for name in names)


def adding() -> bool:
    """Whether a click adds to the selection (Shift, Ctrl or Cmd is down)."""
    return held("shift", "ctrl", "cmd")


def one_axis(dx: float, dy: float) -> Tuple[float, float]:
    """The move ``(dx, dy)`` kept on the axis it went furthest along."""
    return (dx, 0.0) if abs(dx) >= abs(dy) else (0.0, dy)


def keep_ratio(start: Rect, rect: Rect, handle: str) -> Rect:
    """``rect``, resized from ``start`` by ``handle``, with the proportions ``start`` had; the side or corner
    opposite to the handle stays put."""
    x, y, w, h = start
    if w <= 0 or h <= 0:
        return rect
    ratio = w / h
    nw, nh = rect[2], rect[3]
    if handle in ("e", "w"):
        nh = nw / ratio
    elif handle in ("n", "s"):
        nw = nh * ratio
    elif nw / w >= nh / h:
        nh = nw / ratio
    else:
        nw = nh * ratio
    nw, nh = round(nw), round(nh)
    nx = x + w - nw if "w" in handle else x
    ny = y + h - nh if "n" in handle else y
    return (nx, ny, nw, nh)


# -- measuring ------------------------------------------------------------------------------------


def control_at(d: "Designer", x: float, y: float, rects: Dict[str, Rect], skip: Set[str]) -> Optional[str]:
    """The front-most control drawn at the form point ``x``, ``y``, leaving out ``skip``."""
    found = None
    if not d.show_all_hidden:
        skip = skip | d.canvas_hidden()
    for c, _depth in d.doc.form.walk():
        if c.name in skip or c.name not in rects or not _components.spec(c.type).visual:
            continue
        cx, cy, cw, ch = rects[c.name]
        if cx <= x <= cx + cw and cy <= y <= cy + ch:
            found = c.name
    return found


def measures(d: "Designer") -> List[Tuple[Rect, float]]:
    """The distances shown while Alt is held: from the selection to the control under the pointer or, over an
    empty spot, to the sides of what holds it. Each one is a line ``(x1, y1, x2, y2)`` and its length."""
    doc = d.doc
    if not doc.selection or not d.over_form or d.drag is not None or not held("alt"):
        return []
    rects = d.rects
    boxes = [rects[n] for n in doc.selection if n in rects]
    if not boxes:
        return []
    x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x2, y2 = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
    skip = set(doc.selection)
    for name in doc.selection:
        skip.update(c.name for c in doc.form.descendants(name))
    target = control_at(d, *d.pointer, rects, skip)
    box = rects[target] if target is not None else (0.0, 0.0, *d.form_size)
    return geometry.distances((x1, y1, x2 - x1, y2 - y1), box)
