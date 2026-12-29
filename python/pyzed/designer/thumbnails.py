"""Small pictures of forms, drawn by the controls themselves: the templates of the "New form" dialog."""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from .. import _core
from ..theme import Theme, alpha
from . import components as _components
from . import layout as _layout
from . import styling
from .model import Control, Form
from .runtime import theme_for


def picture(form: Form, theme: Optional[Theme] = None, size: Optional[Tuple[float, float]] = None) -> Any:
    """``form`` as it looks when it runs, at its own size (or laid out for ``size``), without its window's frame.
    Nothing in it does anything."""
    ft = theme or theme_for(form)
    ctx = _components.RenderContext(ft, form.name)
    ctx.form = form  # type: ignore[attr-defined]
    w, h = size or (form.width, form.height)
    rects = _layout.resolve(form, size)
    drawn = []
    for c, _depth in form.walk():
        if c.name not in rects or not _components.spec(c.type).visual or not _layout.visible(form, c):
            continue
        x, y, cw, ch = rects[c.name]
        placed = Control(**{**c.__dict__, "width": cw, "height": ch})
        drawn.append(_core.pin(_components.render(placed, ctx), x=x, y=y))
    layers = [_core.container(width="fill", height="fill", bg=ft.background), styling.background_layer(form.style, ft),
              styling.apply_global(_core.stack(drawn, width=w, height=h), form.style, ft, background=False)]
    return _core.container(_core.stack([layer for layer in layers if layer is not None], width=w, height=h), width=w,
                           height=h, clip=True, color=ft.text)


def thumbnail(content: Any, t: Theme, *, height: float, id: str) -> Any:  # noqa: A002
    """``content`` made small enough to fit in a box ``height`` tall, as a picture that takes no input."""
    framed = _core.container(content, border_color=t.border, border_width=1, radius=t.radius, clip=True)
    return _core.container(_core.board(framed, id=id, margin=10, inert=True), width="fill", height=height,
                           bg=alpha(t.shadow, 0.25), radius=t.radius_sm, clip=True)


_templates: Dict[Tuple[str, str], Any] = {}


def template(name: str, t: Theme, *, height: float = 96) -> Any:
    """The thumbnail of the form template ``name``."""
    from . import new

    key = (name, t.name)
    if key not in _templates:
        form = new.create("Form1", title="", template=name).form
        _templates[key] = picture(form, t)
    return thumbnail(_templates[key], t, height=height, id=f"template:{name}")
