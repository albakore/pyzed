"""The design surface: the form being edited, its dot grid, selection, handles and rubber band.

Layers, bottom to top (one ``stack`` sized like the form):

1. the form background and the dot grid (a cached ``canvas``);
2. every control, drawn by its component exactly as it will run, but inert;
3. one transparent hit box per control that selects, drags and double-clicks;
4. selection outlines, resize handles and the rubber band / new-control preview;
5. a grip tab on containers that hold controls, to select and drag the container itself
   (its own area is mostly covered by its children's hit boxes);
6. the control whose text is being written, over its own hit box (``text_edit``).

Hidden controls (dialogs, drawers, pages that code shows) are left out, so they do not pile up on the
form. Selecting one, here or in the outline, draws it in front of the dimmed form with a chip that
names it (``hidden_chip``); Esc or a click outside goes back. **View → Canvas → Show all hidden controls** draws
them all, dimmed, as before.

Non-visual components (timers, file watchers, processes...) are not drawn on the form: they sit in
the component tray under it, as in Visual Basic and Qt Designer (``tray``).

The stack sits in a ``mouse_area`` whose ``on_move`` reports the pointer in form
coordinates (where a click lands); the board around it (``_core.board``), which scrolls and zooms, reports
the pointer in its content's coordinates, whose deltas drive drags even past the form's edges.

Handles, tags and guides are drawn inside the form, so they are measured in ``u``: one pixel of the screen in
form coordinates (``CanvasView.unit``). They keep their size whatever the zoom.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, List, NamedTuple, Optional, Tuple

from .. import _core, draw, ui
from .. import style as _style
from ..ui import frame as _frame
from ..icons import icon as _icon
from ..theme import Theme, alpha
from . import canvas as _canvas
from . import component_view as _component_view
from . import components as _components
from . import layout as _layout
from . import quick_bar as _quick_bar
from . import roles as _roles
from . import sizes as _sizes
from . import styling
from . import tab_order as _tab_order
from .geometry import HANDLES, intersects
from .locale import tr
from .model import Control
from .binding import translate
from .runtime import theme_for
from .text_edit import END, START

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

CHROME_HEIGHT = 30.0
#: The soft outline around the form's window.
FRAME = 3.0
#: Space left around the form when it is fitted to the canvas.
MARGIN = 24.0
HANDLE = 8.0
#: The width of a character of the tags' monospaced font, for a font size of 1.
MONO_WIDTH = 0.6
GRIP_HEIGHT = 16.0
#: The height of the name and size tag over the selected control.
TAG_HEIGHT = 17.0
#: Width of a chip in the component tray, and the gap between chips.
TRAY_CHIP = 150.0
TRAY_GAP = 6.0

_grid_cache: dict = {}


def dot_grid(width: float, height: float, step: int, color: str) -> Any:
    """A canvas with a dot every ``step`` pixels. Memoized, widget included: forms rarely change size, and
    handing tens of thousands of dots to the canvas again at every redraw would cost milliseconds."""
    key = (width, height, step, color)
    grid = _grid_cache.get(key)
    if grid is None:
        step = max(int(step), 4)
        dots = [(x - 0.75, y - 0.75, 1.5, 1.5)
                for y in range(step, int(height), step) for x in range(step, int(width), step)]
        grid = _core.canvas([draw.rects(dots, fill=color)], width=width, height=height, id="designer-grid")
        _grid_cache.clear()
        _grid_cache[key] = grid
    return grid


def frame_style(d: "Designer") -> str:
    """The platform whose window frame the canvas shows around the form: the one picked in the designer, or
    this system's."""
    return d.preview_frame or ui.system_platform()


def _chrome(title: str, width: float, t: Theme, component: bool = False, style: str = "macos") -> Any:
    """The title bar over the form."""
    if component:  # not a window: no window buttons, and the bar says what it is
        return _core.container(
            _core.row([_icon("component", size=13, color=t.accent),
                       ui.label(f"{tr('Component')} · {title}", size="sm", color="accent", theme=t, wrap=False)],
                      spacing=6, align="center"),
            width=width, height=CHROME_HEIGHT, padding=(0, 10), align_y="center", bg=alpha(t.accent, 0.12),
        )
    # the title bar the form gets on that platform, drawn but inert
    return ui.window_title_bar(title, style=style, width=width, theme=t)


def _title_bar(d: "Designer", t: Theme, ft: Theme) -> Any:
    """The title bar over the form: a press selects the form and a double click writes its title."""
    form = d.doc.form
    writing = d.text_editor.on(None)
    title = translate(form.title, d.preview_language) if writing is None else f"{START}{writing.text}{END}"
    bar = _chrome(title, form.width, ft, getattr(d.doc, "is_scene", False), frame_style(d))
    if writing is not None:
        return d.text_editor.title(bar, t, ft)
    return _core.mouse_area(_core.stack([bar, _core.container(width=form.width, height=form_origin(d)[1] - FRAME)]),
                            on_press=d.press_title, on_double_click=lambda: d.text_editor.open(None))


def form_origin(d: "Designer") -> Tuple[float, float]:
    """Where the form's client area starts inside what the board shows: past the frame's outline and the title
    bar, or where the frame in hand is when there are several sizes."""
    if _sizes.shown(d.doc):
        frame = _sizes.state(d.doc).in_hand
        return (frame.x, frame.y)
    bar = CHROME_HEIGHT if getattr(d.doc, "is_scene", False) else _frame.HEIGHTS.get(frame_style(d), 32.0)
    return (FRAME, FRAME + bar)


#: The cursor over each handle: along the side it moves, or the diagonal of its corner.
CURSORS = {"n": "resize-vertical", "s": "resize-vertical", "e": "resize-horizontal", "w": "resize-horizontal",
           "nw": "resize-diagonal-down", "se": "resize-diagonal-down", "ne": "resize-diagonal-up",
           "sw": "resize-diagonal-up"}


def _handles(d: "Designer", rect: Tuple[float, float, float, float], t: Theme, u: float = 1.0) -> List[Any]:
    """The squares that resize the selected control. The ones in the middle of a side are left out where they
    would cover the control, but the whole side can still be dragged."""
    x, y, w, h = rect
    size = HANDLE * u
    out = []
    # the sides: invisible strips, under the squares
    for name, (sx, sy, sw, sh) in {"n": (x, y - size / 2, w, size), "s": (x, y + h - size / 2, w, size),
                                   "w": (x - size / 2, y, size, h), "e": (x + w - size / 2, y, size, h)}.items():
        out.append(_core.pin(_core.mouse_area(_core.container(width=max(sw, 1), height=max(sh, 1)),
                                              on_press=lambda n=name: d.press_handle(n), cursor=CURSORS[name]),
                             x=sx, y=sy))
    spots = {
        "nw": (x, y), "n": (x + w / 2, y), "ne": (x + w, y), "e": (x + w, y + h / 2),
        "se": (x + w, y + h), "s": (x + w / 2, y + h), "sw": (x, y + h), "w": (x, y + h / 2),
    }
    roomy = {"n": w >= 4 * size, "s": w >= 4 * size, "e": h >= 4 * size, "w": h >= 4 * size}
    for name in HANDLES:
        if not roomy.get(name, True):
            continue
        hx, hy = spots[name]
        box = _core.container(width=size, height=size, bg="#ffffff", border_color=t.accent,
                              border_width=1.5 * u, radius=2 * u)
        out.append(_core.pin(_core.mouse_area(box, on_press=lambda n=name: d.press_handle(n),
                                              cursor=CURSORS[name]),
                             x=hx - size / 2, y=hy - size / 2))
    return out


def _tag(text: str, t: Theme, u: float, bg: Optional[str] = None) -> Tuple[Any, float]:
    """A small label over the canvas and its width in form coordinates (``pin`` places its corner)."""
    size = 10.5 * u
    width = len(text) * size * MONO_WIDTH + 12 * u
    return _core.container(_core.text(text, size=size, font="mono", weight="medium", color=t.on_accent, wrap=False),
                           width=width, height=TAG_HEIGHT * u, center=True, radius=t.radius_sm * u,
                           bg=bg or t.accent), width


def tag_spot(rect: Tuple[float, float, float, float], width: float, others: List[Tuple[float, float, float, float]],
             size: Tuple[float, float], u: float = 1.0) -> Tuple[float, float]:
    """Where the size tag of the control at ``rect`` goes: centered under it, or over it when there it would
    cover another control (``others``) and above it would not. It always stays inside the form."""
    x, y, w, h = rect
    height, gap = TAG_HEIGHT * u, (HANDLE / 2 + 4) * u
    left = min(max(x + (w - width) / 2, 0.0), max(size[0] - width, 0.0))
    below, above = y + h + gap, y - gap - height

    def covers(top: float) -> bool:
        return any(intersects((left, top, width, height), r) for r in others)

    fits_below, fits_above = below + height <= size[1], above >= 0
    if fits_below and (not fits_above or not covers(below) or covers(above)):
        return left, below
    if fits_above:
        return left, above
    return left, max(y + h - height - gap, 0.0)  # as tall as the form: inside it


def size_tag(d: "Designer", c: Any, rects: Dict[str, Tuple[float, float, float, float]], t: Theme,
             u: float = 1.0) -> Tuple[Any, bool]:
    """The tag next to the selected control with its size (``344 × 32``), clear of the controls around it, and
    whether it is under the control."""
    rect = rects.get(c.name, c.rect)
    form = d.doc.form
    around = {a.name for a in form.ancestors(c.name)} | {x.name for x in form.descendants(c.name)} | {c.name}
    if not d.show_all_hidden:
        around |= d.canvas_hidden()
    others = [rects[o.name] for o in form.controls
              if o.name in rects and o.name not in around and _components.spec(o.type).visual]
    tag, width = _tag(f"{rect[2]:g} × {rect[3]:g}", t, u)
    x, y = tag_spot(rect, width, others, (form.width, form.height), u)
    return _core.pin(tag, x=x, y=y), y > rect[1]


def measure_layers(d: "Designer", t: Theme, u: float = 1.0) -> List[Any]:
    """The distances of ``canvas.measures``: a line for each and its length in the middle."""
    out = []
    for (x1, y1, x2, y2), length in d.measures:
        out.append(_core.pin(_core.container(width=max(x2 - x1, u), height=max(y2 - y1, u), bg=t.guide),
                             x=x1, y=y1))
        tag, width = _tag(f"{length:g}", t, u, t.guide)
        across = y2 - y1 > x2 - x1  # a vertical line: its length at its right
        at = ((x1 + 4 * u, (y1 + y2 - TAG_HEIGHT * u) / 2) if across else
              ((x1 + x2 - width) / 2, y1 + 4 * u))
        out.append(_core.pin(tag, x=max(at[0], 0), y=max(at[1], 0)))
    return out


def grips(d: "Designer", rects: Optional[Dict[str, Tuple[float, float, float, float]]] = None) -> List[Tuple[str, float, float]]:
    """``(name, x, y)`` of the grip tab for each container that holds controls and is selected,
    holds the selection or is under the pointer. The tab sits just above the container's top-left
    corner, or inside it when the container touches the top of the form, clear of the corner's
    resize handle."""
    doc = d.doc
    form = doc.form
    if d.tool or (d.drag is not None and d.drag.mode != "band") or d.carry is not None or d.text_editor.active:
        return []
    rects = rects if rects is not None else d.rects
    u = _canvas.view(doc).unit
    height = GRIP_HEIGHT * u
    wanted: set = set()
    for c in doc.selected:
        wanted.add(c.name)
        wanted.update(a.name for a in form.holders(c))
    if d.over_form:
        px, py = d.pointer
        for name, (x, y, w, h) in rects.items():
            if x <= px <= x + w and y - height <= py <= y + h:
                wanted.add(name)
    out = []
    for c, _depth in form.walk():
        if c.name not in wanted or c.name not in rects or _layout.kind(c) is None or not form.children(c.name):
            continue
        if not d.on_canvas(c):
            continue
        x, y, _w, _h = rects[c.name]
        out.append((c.name, x + HANDLE * u, y - height - u if y >= height + u else y + u))
    return out


def _grip(d: "Designer", name: str, t: Theme, u: float = 1.0) -> Any:
    selected = d.doc.is_selected(name)
    color = t.on_accent if selected else t.accent
    chip = _core.container(
        _core.row([_icon("grip-vertical", size=11 * u, color=color),
                   _core.text(name, size=11 * u, color=color, wrap=False)], spacing=3 * u, align="center"),
        height=GRIP_HEIGHT * u, padding=(0, 5 * u, 0, 3 * u), align_y="center", radius=3 * u,
        bg=t.accent if selected else t.background, border_color=t.accent, border_width=u,
    )
    return _core.mouse_area(chip, on_press=lambda: d.press_control(name),
                            on_right_press=lambda: d.open_context_menu(name), cursor="move")


def hidden_chip(d: "Designer", name: str, t: Theme) -> Any:
    """The chip over a revealed hidden control: its name, that it is hidden when the form runs, and a
    button back to the whole form."""
    return _core.container(
        _core.row([_icon("eye-off", size=12, color=t.accent),
                   ui.label(name, size="xs", weight="medium", theme=t, wrap=False),
                   ui.label(tr("hidden until code shows it"), size="xs", color="text_muted", theme=t, wrap=False),
                   ui.icon_button("x", d.select_form, size="xs", tooltip=tr("Back to the form (Esc)"), theme=t)],
                  spacing=6, align="center"),
        padding=(2, 2, 2, 8), radius=t.radius, bg=t.elevated, border_color=t.accent, border_width=1,
    )


class Client(NamedTuple):
    """The client area of the form as the canvas draws it."""

    widget: Any
    #: Where its controls are.
    rects: Dict[str, Tuple[float, float, float, float]]
    #: Whether the size tag of the selected control is under it.
    tag_under: bool = True
    #: What a selection dragged over it covers, in its coordinates.
    marquee: Optional[Tuple[float, float, float, float]] = None
    #: The hidden control drawn in front of the form, which a chip over the canvas names.
    revealed: Optional[str] = None


def form_client(d: "Designer", t: Theme, ft: Theme, frame: Optional["_sizes.Frame"] = None) -> Client:
    """The client area of the form with the designer's layers on top. ``frame`` is one of several sizes: only the
    one in hand has what edits the selection (its handles, its size, the guides), and the others outline it."""
    doc = d.doc
    form = doc.form
    index = frame.index if frame is not None else None
    in_hand = frame is None or index == _sizes.state(doc).hand
    ctx = _components.RenderContext(ft, form.name if index is None else f"{form.name}@{index}")
    ctx.preview = d.motion_preview
    ctx.language = d.preview_language
    ctx.form = form
    w, h = frame.size if frame is not None else (form.width, form.height)
    u = _canvas.view(doc).unit

    def here(action: Any) -> Any:
        """``action``, after which this frame is the one in hand."""
        if frame is None:
            return action

        def act() -> Any:
            _sizes.take(d, index)
            return action()

        return act

    layers: List[Any] = [_core.container(width="fill", height="fill", bg=ft.background)]
    painted = styling.background_layer(form.style, ft)
    if painted is not None:
        layers.append(painted)
    if d.show_grid and index is None:  # what is moved snaps to the design's grid
        layers.append(dot_grid(w, h, form.grid, alpha(ft.text_muted, 0.35)))

    # 2. the controls, as they will look, containers before what they hold
    rects = d.rects if in_hand else _layout.resolve(form, frame.size if index is not None else None,
                                                    free=d.dragged)
    # the Animation panel's playhead: control properties its tracks change, and the player of the rest
    animated = d.timeline.canvas_overrides()
    # a component draws its bindings with the values tried in the inspector (no logic runs)
    bound = _component_view.canvas_props(d)
    # A hidden control (a dialog, a drawer, a page that code shows) stays off the canvas, so they do not
    # pile up on the form; selecting it, or something inside it, brings it up in front of the dimmed form.
    front = d.revealed[0]
    in_front = {front, *(c.name for c in form.descendants(front))} if front else set()
    shown = []
    drawn: List[Any] = []
    raised: List[Any] = []
    # The control whose text is being written goes over the hit boxes, and what is inside it with it.
    writing = d.text_editor.control if in_hand else None
    over = {writing.name, *(c.name for c in form.descendants(writing.name))} if writing is not None else set()
    written: List[Any] = []
    hidden = d.canvas_hidden()
    for c, _depth in form.walk():
        if not _components.spec(c.type).visual:
            continue  # in the tray under the form
        if c.name in hidden and not d.show_all_hidden:
            continue
        x, y, cw, ch = rects[c.name]
        placed = c  # a copy when it is drawn with anything else than its own values
        if cw != c.width or ch != c.height or c.name in bound or c.name in animated or c is writing:
            placed = Control(**{**c.__dict__, "width": cw, "height": ch})
        if c.name in bound:
            placed.props = {**placed.props, **bound[c.name]}
        if c.name in animated:
            placed.props = {**placed.props, **animated[c.name]}
        if c is writing:
            placed.props = {**placed.props, **d.text_editor.marked(c)}
        widget = _components.render(placed, ctx)
        if form.direction == "rtl":
            # what is inside each control reads from the right; the controls stay where they are edited, and the
            # running form places them from the right edge
            widget = _core.direction(widget, "rtl")
        played = d.timeline.targets(c.name)
        if played:
            widget = widget.animate(*played)
        if c.name in hidden:
            widget = _core.container(widget, width=cw, height=ch, bg=alpha(ft.background, 0.5))
        if c is writing:
            widget = d.text_editor.wrap(c, widget, t, ft, (x, y, cw, ch))
        (written if c.name in over else raised if c.name in in_front else drawn).append(_core.pin(widget, x=x, y=y))
        shown.append(c)
    # the form's global style: texts inside take its font, color and size
    layers.append(styling.apply_global(_core.stack(drawn, width=w, height=h), form.style, ft, background=False))
    if raised:
        layers.append(_core.container(width="fill", height="fill", bg=alpha("#000000", 0.4)))
        layers.append(styling.apply_global(_core.stack(raised, width=w, height=h), form.style, ft,
                                           background=False))
        shown.sort(key=lambda c: c.name in in_front)  # its hit boxes above the dimmed form's

    # the container a dragged control (or the one being placed) will drop into
    target = d.drop_target if in_hand else None
    if target is not None and target.name in rects:
        tx, ty, tw, th = rects[target.name]
        layers.append(_core.pin(_core.container(width=tw, height=th, bg=alpha(t.accent, 0.06),
                                                border_color=t.accent, border_width=2 * u, radius=2 * u), x=tx, y=ty))

    # 3. hit boxes: select, drag, double-click to write its text or open its code, right-click menu
    def hit_box(c: Control) -> Any:
        x, y, cw, ch = rects[c.name]
        return _core.pin(_core.mouse_area(
            _core.container(width=cw, height=ch),
            on_press=here(lambda: d.press_control(c.name)),
            on_double_click=here(lambda: d.open_control(c.name)),
            on_right_press=here(lambda: d.open_context_menu(c.name)),
            cursor="crosshair" if d.tool else ("default" if c.locked else "move"),
        ), x=x, y=y)

    layers.extend(hit_box(c) for c in shown)
    # 6. the text being written, and the boxes of what is inside its control again over it
    if written:
        layers.append(styling.apply_global(_core.stack(written, width=w, height=h), form.style, ft, background=False))
        layers.extend(hit_box(c) for c in shown if c.name in over and c is not writing)

    # 4. selection, handles, rubber band
    selected = [c for c in doc.selected if _components.spec(c.type).visual
                and (d.show_all_hidden or c.name not in hidden)]
    main = doc.primary
    for c in selected:
        primary = c is main
        x, y, cw, ch = rects.get(c.name, c.rect)
        width = (1 if c is writing or not primary else 1.5) * u
        layers.append(_core.pin(_core.container(
            width=cw + 2 * u, height=ch + 2 * u,
            border_color=t.accent if primary else alpha(t.accent, 0.6), border_width=width,
        ), x=x - u, y=y - u))
        if c.locked:
            layers.append(_core.pin(_icon("lock", size=11 * u, color=t.accent), x=x + cw - 12 * u, y=y - 14 * u))
    marquee = None
    tag_under = True
    for name in bound if in_hand else ():  # a link on the controls that follow the component's properties
        if name in rects and any(c.name == name for c in shown):
            x, y, cw, _ch = rects[name]
            layers.append(_core.pin(link_badge(t), x=x + cw - 9, y=y - 7))
    # only what is in hand is edited, and not while its size is being changed
    editing = in_hand and (d.drag is None or d.drag.mode not in ("form", "size"))
    if editing and len(selected) == 1 and selected[0] is doc.primary and not doc.primary.locked \
            and not d.tab_order_mode and not d.text_editor.active:  # type: ignore[union-attr]
        layers.extend(_handles(d, rects.get(doc.primary.name, doc.primary.rect), t, u))  # type: ignore[union-attr]
    if editing and len(selected) == 1 and not d.tab_order_mode and not d.measures and not d.text_editor.active:
        tag, tag_under = size_tag(d, selected[0], rects, t, u)
        layers.append(tag)
    # 5. grip tabs on containers, above everything they hold
    if in_hand:
        d.shown_grips[id(doc)] = grips(d, rects)
    for name, gx, gy in d.shown_grips[id(doc)] if in_hand else ():
        layers.append(_core.pin(_grip(d, name, t, u), x=gx, y=gy))
    band = d.band_rect if in_hand else None
    if band is not None and d.drag is not None and d.drag.mode == "band":
        marquee = band  # drawn by the board: it can start and end outside the form
    elif band is not None:  # the control being placed, with the size it will have
        bx, by, bw, bh = band
        layers.append(_core.pin(_core.container(
            width=max(bw, 1), height=max(bh, 1), bg=alpha(t.accent, 0.08),
            border_color=t.accent, border_width=u,
        ), x=bx, y=by))
        tag, tag_width = _tag(f"{bw:g} × {bh:g}", t, u)
        tx, ty = tag_spot(band, tag_width, [], (w, h), u)
        layers.append(_core.pin(tag, x=tx, y=ty))
    for guide in d.guides if in_hand else ():
        gx1, gy1, gx2, gy2 = guide
        layers.append(_core.pin(_core.container(
            width=u if gx2 - gx1 <= 1 else gx2 - gx1, height=u if gy2 - gy1 <= 1 else gy2 - gy1, bg=t.guide),
            x=gx1, y=gy1))
    if in_hand:
        layers.extend(measure_layers(d, t, u))
    if d.tab_order_mode and in_hand:  # 6. Edit tab order: the number of every field
        layers.extend(tab_order_layers(d, rects, {c.name for c in shown}, t, u))

    moves = (d.pointer_moved, d.enter_form, d.exit_form) if frame is None else (
        lambda x, y: _sizes.moved(d, index, x, y), lambda: _sizes.entered(d, index), lambda: _sizes.left(d, index))
    client = _core.mouse_area(
        _core.container(_core.stack(layers, width=w, height=h), width=w, height=h, clip=True, color=ft.text),
        on_move=moves[0],
        on_enter=moves[1],
        on_exit=moves[2],
        on_press=here(d.press_empty),
        on_right_press=d.close_menu,
        cursor="crosshair" if d.tool else None,
    )
    return Client(client, rects, tag_under, marquee, front if raised else None)


def form_surface(d: "Designer", t: Theme) -> Any:
    """The form frame (title bar + client area) with every designer layer on top, or a frame for each of its
    several sizes."""
    ft = theme_for(d.doc.form, d.preview_theme)
    if _sizes.shown(d.doc):
        content, client = several(d, t, ft)
    else:
        w = d.doc.form.width
        client = form_client(d, t, ft)
        frame = framed(_title_bar(d, t, ft), client.widget, t,
                       t.accent if getattr(d.doc, "is_scene", False) else None)
        # A size grip under the bottom-right corner resizes the form itself.
        grip = _core.mouse_area(
            _core.container(_icon("move-diagonal-2", size=12, color=t.icon_muted), width=16, height=16, center=True),
            on_press=d.press_form_grip, cursor="resize-diagonal-down",
        )
        content = _core.column([frame, _core.row([_core.space(width=w + 2), grip]), tray(d, w, t)], spacing=0)
    ox, oy = form_origin(d)
    floating: Dict[str, Any] = {}
    bar = _quick_bar.quick_bar(d, client.rects, t, tag_under=client.tag_under)
    if bar is not None:  # placed by the board, which keeps it next to the selection while the canvas moves
        bx, by, bw, bh = bar.area
        floating = {"floating": bar.widget, "floating_at": (bx + ox, by + oy, bw, bh), "floating_gap": bar.gap}
    band = client.marquee
    marquee = (band[0] + ox, band[1] + oy, band[2], band[3]) if band is not None else None
    shown = board(d, content, t, **floating, marquee=marquee, marquee_color=t.accent, on_press=d.press_canvas,
                  on_right_press=lambda _x, _y: d.close_menu(), on_move=d.pointer_moved_view, on_release=d.release)
    # What is going on with the form, at the top of the canvas wherever the form is and whatever the zoom.
    chip = _tab_order.banner(d, t) if d.tab_order_mode else (
        hidden_chip(d, client.revealed, t) if client.revealed is not None else None)
    layers = [shown] if chip is None else [
        shown, _core.container(chip, width="fill", padding=(8, 0, 0, 0), align_x="center")]
    return _core.stack(layers, width="fill", height="fill")


def several(d: "Designer", t: Theme, ft: Theme) -> Tuple[Any, Client]:
    """The form in each of its sizes, and the client area of the one in hand."""
    found = _sizes.state(d.doc)
    frames = found.frames()
    u = min(d.canvas.unit, _sizes.LARGEST_CAPTION)
    layers: List[Any] = []
    held: Optional[Client] = None
    viewport = _style._viewport
    try:
        for frame in frames:
            _style._viewport = frame.size
            client = form_client(d, t, ft, frame)
            if frame.index == found.hand:
                held = client
            layers.append(_core.pin(_core.container(client.widget, radius=t.radius, clip=True), x=frame.x, y=frame.y))
    finally:
        _style._viewport = viewport
    for frame in frames:
        layers += [_sizes.outline(frame, t, u), _sizes.caption(d, frame, t), *_sizes.edges(d, frame, t)]
    width = max(f.x + f.width for f in frames)
    height = max(f.y + f.height for f in frames)
    edge = _sizes.GAP * 0.8  # for the corner that resizes the last one
    board_content = _core.stack(layers, width=width + edge, height=height + edge)
    assert held is not None
    return _core.column([board_content, tray(d, width, t)], spacing=0), held


def framed(bar: Any, client: Any, t: Theme, color: Optional[str] = None) -> Any:
    """The form's window on the canvas: its title ``bar`` over its ``client`` area, with a border of ``color``."""
    # A soft outline instead of a blurred shadow: wgpu redraws blurred shadows of a scrolled
    # layer over its content while a later layer (the code editor's completion list) is shown.
    return _core.container(
        _core.container(_core.column([bar, client]), border_color=color or t.border, border_width=1, radius=t.radius,
                        clip=True),
        padding=FRAME, radius=t.radius + FRAME, border_color=alpha(t.shadow, 0.5), border_width=FRAME)


def board(d: "Designer", content: Any, t: Theme, **options: Any) -> Any:
    """``content`` on the canvas of the document in front: centered, and scrolled and zoomed with the mouse.
    ``options`` are the events and the ``marquee`` of ``_core.board``."""
    doc = d.doc
    shown = _canvas.view(doc)
    area = None
    if shown.area is not None:  # form coordinates: past the frame and the title bar
        ox, oy = form_origin(d)
        area = (shown.area[0] + ox, shown.area[1] + oy, shown.area[2], shown.area[3])
    return _core.board(content, id=shown.id, zoom=shown.zoom, fit=shown.fit, fit_area=area,
                       fit_max=shown.most, min_zoom=_canvas.MIN_ZOOM,
                       max_zoom=_canvas.MAX_ZOOM, margin=MARGIN, scrollbar_color=t.scrollbar,
                       on_zoom=lambda zoom: d.canvas_zoomed(shown, zoom), **options)


def link_badge(t: Theme) -> Any:
    """The small link on a control whose properties follow the component's (its bindings)."""
    return ui.tooltip(_core.container(_icon("link", size=9, color=t.on_accent), width=14, height=14, center=True,
                                      radius=7, bg=t.accent),
                      tr("Bound to the component's properties"), position="top")


def tab_order_layers(d: "Designer", rects: Dict[str, Tuple[float, float, float, float]], shown: set,
                     t: Theme, u: float = 1.0) -> List[Any]:
    """The tab order badges: a numbered circle at the top-left corner of each field drawn on the canvas, which
    numbers it next when clicked."""
    editor = d.tab_editor
    out = []
    for number, name in enumerate(_tab_order.sequence(d.doc.form), start=1):
        if name not in shown or name not in rects:
            continue
        x, y, cw, ch = rects[name]
        out.append(_core.pin(_core.container(width=cw, height=ch, border_color=t.accent, border_width=u,
                                             radius=2 * u), x=x, y=y))
        out.append(_core.pin(_core.mouse_area(_tab_order.badge(number, name in editor.clicked, t, u),
                                              on_press=lambda n=name: d.press_control(n), cursor="pointer"),
                             x=x - _tab_order.BADGE * u / 3, y=y - _tab_order.BADGE * u / 3))
    return out


def tray_rows(names: List[str], width: float) -> List[List[str]]:
    """``names`` split into the rows of chips that fit in ``width``."""
    per_row = max(int((width + TRAY_GAP) // (TRAY_CHIP + TRAY_GAP)), 1)
    return [names[i:i + per_row] for i in range(0, len(names), per_row)]


def tray(d: "Designer", width: float, t: Theme) -> Any:
    """The component tray under the form: a chip for each non-visual component (press to select it,
    double-click to open its main event, right-click for its menu). ``None`` when there is none."""
    doc = d.doc
    names = [c.name for c in doc.form.controls if not _components.spec(c.type).visual]
    if not names:
        return None

    def chip(name: str) -> Any:
        control = doc.form[name]
        spec = _components.spec(control.type)
        selected = doc.is_selected(name)
        body = tray_chip(spec, name, t, selected=selected, muted=not control.enabled)
        if not selected:  # the widget itself highlights it under the pointer
            body = body.style(hover={"background": t.ghost_hover})
        return ui.tooltip(_core.mouse_area(
            body, on_press=lambda: d.press_tray(name), on_double_click=lambda: d.open_default_event(name),
            on_right_press=lambda: d.open_context_menu(name)), tr(spec.label), position="bottom", theme=t)

    return tray_frame(names, chip, width, t)


def tray_chip(spec: Any, name: str, t: Theme, *, selected: bool = False, muted: bool = False, end: Any = None) -> Any:
    """The chip of a non-visual component, with ``end`` at its right."""
    return _core.container(
        _core.row([_icon(spec.icon, size=14, color=_roles.icon_color(spec, t)),
                   _core.container(_core.text(name, size=12.5, color=t.text_muted if muted else t.text, wrap=False),
                                   width="fill", clip=True), end], spacing=6, align="center"),
        width=TRAY_CHIP, height=28, padding=(0, 8), align_y="center", radius=t.radius_sm,
        bg=t.ghost_selected if selected else t.element,
        border_color=t.accent if selected else t.border_variant, border_width=1.5 if selected else 1)


def tray_frame(names: List[str], chip: Any, width: float, t: Theme) -> Any:
    """The tray with ``chip(name)`` for each of ``names``, in as many rows as they need."""
    rows = [_core.row([chip(n) for n in row], spacing=TRAY_GAP) for row in tray_rows(names, width)]
    return _core.container(_core.column([
        _core.row([_icon("box", size=12, color=t.icon_muted),
                   ui.label(tr("Non-visual components"), size="xs", color="text_muted", theme=t)],
                  spacing=6, align="center"),
        *rows,
    ], spacing=TRAY_GAP), width=width + 8, padding=(10, 8), bg=alpha(t.panel, 0.6), radius=t.radius,
        border_color=t.border_variant, border_width=1)
