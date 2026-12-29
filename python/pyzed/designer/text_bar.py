"""The bar over the text being written on the canvas: how it looks, its translation and the data it shows.

It takes the place of the quick bar while a text is written (``text_edit``), with the same pieces.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, List, Optional

from .. import _core, i18n, ui
from ..theme import Theme
from ..ui.base import BUTTON_SIZES, TEXT_SIZES
from . import binding as _binding
from . import catalogs
from . import components as _components
from . import styling
from .geometry import Rect
from .locale import tr
from .model import Control
from .text_edit import Edit, spots

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer
    from .quick_bar import QuickBar

#: The font sizes offered.
SIZES = (10, 11, 12, 13, 14, 16, 18, 20, 24, 28, 32, 40, 48, 64, 80)
FONTS = {"": "Default", "sans": "Sans", "serif": "Serif", "mono": "Mono"}
ALIGN = (("left", "align-left", "Align left"), ("center", "align-center", "Center"),
         ("right", "align-right", "Align right"))
BIND_FIELD = "text-bind"


def size_of(c: Control) -> float:
    """The size the text of ``c`` is drawn with."""
    own = c.style.get("size")
    if own:
        return float(own)
    if c.type == "heading":
        try:
            level = int(float(c.props.get("level") or 1))
        except ValueError:
            level = 1
        return TEXT_SIZES[{1: "2xl", 2: "xl", 3: "lg"}.get(level, "md")]
    if c.type == "label":
        return TEXT_SIZES.get(str(c.props.get("size") or "md"), TEXT_SIZES["md"])
    return BUTTON_SIZES["md"][2] if c.type in ("button", "split_button") else TEXT_SIZES["md"]


def text_bar(d: "Designer", rects: dict, t: Theme) -> Optional["QuickBar"]:
    """The bar of the text being written, or ``None`` while it is being looked for."""
    from . import quick_bar

    edit = d.text_editor.edit
    if edit is None or edit.spot is None:
        return None
    c = d.text_editor.control
    if c is None:  # the title of the form: over its title bar
        from .surface import FRAME, form_origin

        bar = form_origin(d)[1] - FRAME
        area: Rect = (0.0, -bar, d.doc.form.width, bar)
        groups = [[_translate(d, edit, t)]]
    elif c.name in rects:
        area = rects[c.name]
        groups = [[_which(d, c, edit, t)], _look(d, c, t), _align(d, c, t), [_translate(d, edit, t), _bind(d, c, edit, t)]]
    else:
        return None
    groups.append([quick_bar._tool(d, "check", d.text_editor.finish, "Done (Enter)", t)])
    return quick_bar.QuickBar(quick_bar._bar(groups, t), area, (quick_bar.GAP, quick_bar.GAP))


def _which(d: "Designer", c: Control, edit: Edit, t: Theme) -> Any:
    """The text being written, when the control has several, to go to another."""
    from . import quick_bar

    spec = _components.spec(c.type)
    found = [(spot, prop) for spot in spots(c) if spot.part is None and (prop := spec.prop(spot.prop)) is not None]
    now = next((prop for spot, prop in found if spot == edit.spot), None)
    if len(found) < 2 or now is None:
        return None
    return quick_bar._menu(d, "text:which", quick_bar._drop(d, "text:which", tr(now.title), t, "The text to write"), [
        ui.MenuItem(tr(prop.title), lambda spot=spot: d.text_editor.open(c.name, spot=spot), checked=spot == edit.spot)
        for spot, prop in found], t)


def _look(d: "Designer", c: Control, t: Theme) -> List[Any]:
    from . import panels, quick_bar

    editor = d.text_editor
    font = str(c.style.get("font") or "")
    size = size_of(c)
    out = [
        quick_bar._menu(d, "text:font", quick_bar._drop(d, "text:font", tr(FONTS.get(font, font)), t, "Font"), [
            ui.MenuItem(tr(FONTS.get(name, name)), lambda name=name: editor.set_style("font", name or None),
                        checked=name == font) for name in styling.FONTS], t),
        quick_bar._menu(d, "text:size", quick_bar._drop(d, "text:size", f"{size:g}", t, "Font size"), [
            ui.MenuItem(tr("Default"), lambda: editor.set_style("size", None), checked=not c.style.get("size")),
            ui.SEPARATOR,
            *(ui.MenuItem(str(n), lambda n=n: editor.set_style("size", n), checked=c.style.get("size") == n)
              for n in SIZES)], t, width=130),
        quick_bar._tool(d, "bold", editor.toggle_bold, "Bold", t, shortcut="ctrl-b", selected=editor.bold),
        quick_bar._tool(d, "italic", editor.toggle_italic, "Italic", t, shortcut="ctrl-i", selected=editor.italic),
    ]
    if c.type == "label":
        swatch = panels.prop_swatch(d, c.props.get("color"), lambda v: d.doc.set_prop(c.name, "color", v),
                                    f"quick:{c.name}:color")
    else:
        swatch = panels._swatch(d, c.name, "color", c.style.get("color"))
    out.append(ui.tooltip(_core.container(swatch, width=26, height=24, center=True), tr("Text color"), theme=t))
    return out


def _align(d: "Designer", c: Control, t: Theme) -> List[Any]:
    from . import quick_bar

    prop = _components.spec(c.type).prop("align")
    if prop is None or "left" not in prop.choices:
        return []
    now = str(c.props.get("align", prop.default))
    return [quick_bar._tool(d, icon, lambda side=side: d.doc.set_prop(c.name, "align", side), tip, t,
                            selected=side == now) for side, icon, tip in ALIGN]


def _translate(d: "Designer", edit: Edit, t: Theme) -> Any:
    """The menu of the text's translations: making it one, or the languages it is written in."""
    from . import quick_bar

    if edit.spot is None or edit.spot.part is not None:
        return None
    editor = d.text_editor
    key = editor.key
    opened = d.quick_menu == "text:translate"
    button = quick_bar._tool(d, "languages", lambda: d.toggle_quick_menu("text:translate"), "Translate", t,
                             selected=opened or key is not None)
    if key is None:
        items: List[Any] = [ui.MenuItem(tr("Make it translatable"), editor.make_translatable, icon="languages")]
    else:
        shown = i18n.normalize(d.preview_language or i18n.language()).partition("_")[0]
        items = [f"@{key}", *(ui.MenuItem(catalogs.language_name(language),
                                          lambda language=language: editor.translate_to(language),
                                          checked=language == shown)
                              for language in catalogs.languages(edit.doc.path, shown)),
                 ui.MenuItem(tr("Add a language…"), editor.choose_language, icon="plus"),
                 ui.SEPARATOR, ui.MenuItem(tr("Stop translating it"), editor.stop_translating, icon="x")]
    return quick_bar._menu(d, "text:translate", button, items, t, width=210)


def _bind(d: "Designer", c: Control, edit: Edit, t: Theme) -> Any:
    """The field of ``form.data`` shown instead of the text when the form runs."""
    from . import quick_bar

    assert edit.spot is not None
    if getattr(d.doc, "is_scene", False) or _binding.bound_prop(c.type) != edit.spot.prop:
        return None

    def toggle() -> Any:
        d.toggle_quick_menu("text:bind")
        return _core.Command.focus(BIND_FIELD) if d.quick_menu == "text:bind" else None

    opened = d.quick_menu == "text:bind"
    button = quick_bar._tool(d, "database", toggle, "Show data instead of this text", t, selected=opened or bool(c.bind))
    content = None
    if opened:
        two_way = _binding.two_way(c.type)
        content = _core.container(_core.column([
            ui.label(tr("Show from form.data"), size="sm", weight="medium", theme=t),
            ui.input(c.bind, lambda v: d.doc.set_bind(c.name, v), id=BIND_FIELD, size="sm", mono=True, theme=t,
                     placeholder="customer.name" if two_way else 'f"{first} {last}"', on_submit=d.close_quick_menu),
            ui.label(tr("The text written here is what the form shows until it has data"), size="xs",
                     color="text_muted", theme=t),
        ], spacing=6), width=250, padding=10, radius=t.radius, bg=t.elevated, border_color=t.border, border_width=1,
            shadow=(t.shadow, (0, 4), 14))
    return _core.popup(button, content, on_dismiss=d.close_quick_menu, gap=6, modal=True)
