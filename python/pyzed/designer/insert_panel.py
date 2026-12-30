"""The Insert panel: every component that can go on the form, drawn as it will look.

Press one and drag it onto the form, or click it and then the form (a drag there gives it its size); a double
click puts it in the middle. The search takes what the control is called here or in other tools ("combobox",
"textbox"), and what it is for ("pick a date"); Enter picks the first one found. The chips keep one kind of
component, and the button beside the search goes from pictures to a list of names, which shows more at once.

The pictures are the components themselves, rendered small and taking no input (``_core.board(inert=True)``).
What would be an empty box (a row, a panel) or has nothing to draw (a timer) shows its icon.
"""

from __future__ import annotations

import re
import unicodedata
from typing import TYPE_CHECKING, Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

from .. import _core, ui
from .. import component as _component
from ..icons import icon as _icon
from ..theme import Theme, alpha
from . import components as _components
from . import roles as _roles
from . import spacing
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer
    from .components import Component

SEARCH_ID = "insert-search"
#: The chips over the list: id -> (name, the toolbox categories it keeps).
KINDS: Dict[str, Tuple[str, Tuple[str, ...]]] = {
    "common": ("Common", ("Common",)),
    "forms": ("Forms", ("Forms", "Date & time")),
    "display": ("Display", ("Display",)),
    "layout": ("Layout", ("Containers", "Layout")),
    "navigation": ("Navigation", ("Navigation",)),
    "media": ("Media", ("Audio", "Media")),
    "system": ("System", ("System", "Components", "IoT")),
    "yours": ("Yours", ()),
}
#: How many of the last ones used come first.
RECENT = 4
#: Sizes of a tile: its picture, its name and the least width that keeps two in a row.
PICTURE, NAME, TILE = 58.0, 22.0, 104.0
GAP = 6.0


class Sample(NamedTuple):
    """How a component is drawn in its tile: the size it is given, the properties that make it tell (texts in the
    designer's language, lists one per line) and the part from its corner that is shown, when all of it would be
    too small to make out."""

    size: Tuple[float, float]
    props: Dict[str, Any] = {}
    part: Optional[Tuple[float, float]] = None


_MIDDLE = {"align": "center"}
#: Better pictures than a component's own size and defaults give at the size of a tile.
SAMPLES: Dict[str, Sample] = {
    "label": Sample((84, 24), {"text": "Text", **_MIDDLE}),
    "heading": Sample((130, 36), {"text": "Heading", **_MIDDLE}),
    "button": Sample((84, 28), {"text": "Button"}),
    "split_button": Sample((112, 28), {"text": "Action"}),
    "link": Sample((84, 22), {"text": "Learn more", **_MIDDLE}),
    "input": Sample((108, 28), {"placeholder": "Your name"}),
    "search": Sample((108, 28), {"placeholder": "Search"}),
    "text_area": Sample((110, 56), {"placeholder": "Notes"}),
    "checkbox": Sample((84, 24), {"text": "I agree", "checked": True}),
    "switch": Sample((84, 24), {"text": "Active", "checked": True}),
    "radio": Sample((84, 48), {"options": "One\nTwo", "selected": "One"}),
    "select": Sample((108, 28), {"placeholder": "Choose"}),
    "slider": Sample((100, 24), {"value": 60}),
    "range_slider": Sample((100, 24)),
    "number": Sample((100, 28), {"value": 5}),
    "segmented": Sample((112, 28), {"options": "Day\nWeek", "selected": "Day"}),
    "toggle_group": Sample((96, 30)),
    "list_box": Sample((120, 130), {"items": "First\nSecond\nThird", "selected": "First"}, (120, 58)),
    "sortable_list": Sample((120, 160), {"items": "First\nSecond\nThird"}, (120, 62)),
    "rating": Sample((110, 24), {"value": 3}),
    "tag_input": Sample((130, 60), {"tags": "one\ntwo"}, (130, 32)),
    "date_picker": Sample((130, 30)),
    "date_range": Sample((150, 30)),
    "time_picker": Sample((110, 30)),
    "calendar": Sample((252, 296), {}, (190, 100)),
    "progress": Sample((90, 8), {"value": 60}),
    "badge": Sample((60, 22), {"text": "New"}),
    "chip": Sample((70, 26), {"text": "Filter"}),
    "callout": Sample((160, 60), {"title": "Heads up", "text": "Something worth knowing."}),
    "empty_state": Sample((170, 84), {"size": "sm"}),
    "chart": Sample((150, 76)),
    "line_chart": Sample((200, 110)),
    "table": Sample((150, 180), {}, (150, 74)),
    "stat": Sample((140, 76)),
    "markdown": Sample((130, 66)),
    "panel": Sample((90, 44)),
    "card": Sample((110, 56), {"title": "Card"}),
    "group_box": Sample((110, 58), {"title": "Options"}),
    "tabs": Sample((150, 32), {"tabs": "One\nTwo", "selected": "One"}),
    "breadcrumbs": Sample((104, 24), {"parts": "Home\nFiles"}),
    "stepper": Sample((150, 32), {"steps": "One\nTwo", "current": 1}),
    "pagination": Sample((160, 28), {"page": 1, "pages": 3}),
    "tree": Sample((150, 220), {}, (130, 76)),
    "timeline": Sample((210, 300), {}, (140, 74)),
    "description_list": Sample((190, 160), {"label_width": 70}, (150, 74)),
    "file_input": Sample((150, 30)),
    "drop_zone": Sample((170, 84)),
    "facepile": Sample((90, 26)),
    "status_dot": Sample((66, 20), {"text": "Online"}),
    "diff_stat": Sample((100, 20)),
    "piano": Sample((240, 90), {}, (150, 74)),
    "fader": Sample((44, 110), {}, (44, 60)),
    "skeleton": Sample((110, 44), {"lines": 3, "animated": False}),
}
#: Shown by their icon: they move all the time, load something, have nothing to draw without data or are an empty
#: box until they have content.
ICON_ONLY = frozenset({
    "spinner", "webcam", "shader", "image", "image_viewer", "svg", "spreadsheet", "terminal", "icon_picker",
    "color_picker", "divider", "spacer", "row", "column", "grid", "dock", "dock_panel", "vu_meter", "waveform",
    "scope", "spectrum", "spectrogram", "step_sequencer", "pad", "led_button"})

#: What components are called in other tools, and in plain words, for the search.
WORDS = {
    "label": "text caption static qlabel textblock texto",
    "heading": "title header h1 titulo encabezado",
    "button": "commandbutton qpushbutton cta press boton pulsar",
    "link": "hyperlink url anchor linklabel enlace",
    "input": "textbox lineedit qlineedit entry field texto campo escribir nombre correo email password contrasena",
    "text_area": "memo textedit qtextedit richtextbox multiline notes notas comentario parrafo",
    "checkbox": "check tick boolean yes no aceptar si marcar",
    "switch": "toggle on off activar encender",
    "radio": "optionbutton radiobutton one of several opcion elegir",
    "select": "combobox combo dropdown qcombobox choose lista elegir",
    "slider": "trackbar range qslider volume volumen",
    "number": "spinbox numericupdown stepper amount quantity cantidad numero",
    "list_box": "listbox listview qlistwidget lista",
    "table": "grid datagrid qtablewidget rows spreadsheet filas columnas datos",
    "tree": "treeview qtreewidget folders carpetas",
    "tabs": "tabcontrol qtabwidget pages paginas",
    "panel": "frame groupbox container contenedor marco",
    "group_box": "frame fieldset grupo",
    "card": "surface box caja",
    "row": "hbox horizontal stack flex fila",
    "column": "vbox vertical stack flex",
    "progress": "progressbar loading bar carga avance",
    "spinner": "loading busy wait cargando espera",
    "image": "picture photo picturebox foto imagen",
    "timer": "interval clock every cada segundos reloj",
    "date_picker": "datetimepicker day birthday fecha dia cumpleanos",
    "date_range": "period from until fechas periodo desde hasta",
    "time_picker": "clock hour hora reloj",
    "calendar": "month agenda mes",
    "chart": "graph bars donut plot grafico barras",
    "line_chart": "graph plot trend grafico tendencia",
    "file_input": "open path browse abrir ruta archivo",
    "drop_zone": "drag upload soltar arrastrar subir",
    "http_request": "api rest fetch web servicio",
    "rating": "stars estrellas votar",
    "badge": "tag pill status etiqueta estado",
    "callout": "alert banner warning notice aviso alerta",
    "divider": "line separator hr linea separador",
}
#: Words of a question that say nothing about what is looked for.
_FILLER = frozenset("a an the to for of with and or i my in on that is de del la el los las un una para con que en "
                    "por y o mi se quiero necesito algo want need something".split())


def plain(text: str) -> str:
    """``text`` in lowercase and without accents, as the search compares it."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def score(spec: "Component", query: str) -> int:
    """How well ``spec`` answers the search ``query``: 0 when it has nothing to do with it."""
    text = plain(query).strip()
    if not text:
        return 1
    names = [plain(spec.label), plain(tr(spec.label)), spec.type.replace("_", " "), spec.type]
    if any(name.startswith(text) for name in names):
        return 100
    if any(text in name for name in names):
        return 80
    words = [w for w in re.findall(r"\w+", text) if w not in _FILLER] or text.split()
    others = WORDS.get(spec.type, "").split()
    about = re.findall(r"\w+", plain(f"{spec.description} {tr(spec.description) if spec.description else ''} "
                                     f"{tr(spec.category)}"))
    total = 0
    for word in words:
        if any(part.startswith(word) for name in names for part in name.split()):
            total += 40
        elif any(other.startswith(word) for other in others):
            total += 30
        elif len(word) > 2 and any(part.startswith(word) for part in about):
            total += 8
        elif len(words) == 1:
            return 0
    return total


def found(query: str, specs: Sequence["Component"]) -> List["Component"]:
    """The components of ``specs`` that answer ``query``, the best first, without the ones that barely do."""
    ranked = [(score(spec, query), spec) for spec in specs]
    best = max((points for points, _spec in ranked), default=0)
    ranked = [(points, spec) for points, spec in ranked if points and points * 3 >= best]
    return [spec for _points, spec in sorted(ranked, key=lambda pair: -pair[0])]


def kind_of(spec: "Component") -> str:
    """The chip ``spec`` belongs to: ``"yours"`` for what does not come with Pyzed."""
    return next((id_ for id_, (_name, categories) in KINDS.items() if spec.category in categories), "yours")


def kinds() -> List[str]:
    """The chips with something to show."""
    there = {kind_of(spec) for spec in _components.all_components()}
    return [id_ for id_ in KINDS if id_ in there or id_ == "yours"]


# -- pictures ---------------------------------------------------------------------------------------

_pictures: Dict[str, Tuple[tuple, Any]] = {}


def picture(spec: "Component", t: Theme) -> Any:
    """What the tile of ``spec`` shows: the component drawn small, or its icon."""
    key = (_component._token(), t.name, id(spec), t.accent)
    hit = _pictures.get(spec.type)
    if hit is None or hit[0] != key:
        hit = _pictures[spec.type] = (key, _picture(spec, t))
    return hit[1]


def _in_words(value: Any) -> Any:
    """A sample's text in the designer's language, line by line."""
    return "\n".join(tr(line) for line in value.split("\n")) if isinstance(value, str) else value


def _picture(spec: "Component", t: Theme) -> Any:
    empty = spec.container is not None and spec.type not in ("panel", "card", "group_box")
    if not spec.visual or empty or spec.type in ICON_ONLY:
        return _core.container(_icon(spec.icon, size=24, color=_roles.icon_color(spec, t)), width="fill",
                               height=PICTURE, center=True)
    size, props, part = SAMPLES.get(spec.type, Sample(spec.size))
    control = spec.create(spec.type, 0, 0, *size)
    control.props.update({name: _in_words(value) for name, value in props.items() if spec.prop(name) is not None})
    drawn = _core.container(_components.render(control, _components.RenderContext(t, "insert")), width=size[0],
                            height=size[1], color=t.text, clip=True)
    if part is not None:
        drawn = _core.scrollable(drawn, direction="both", width=part[0], height=part[1], scrollbar_width=0,
                                 scroller_width=0)
    return _core.container(_core.board(drawn, id=f"insert:{spec.type}", margin=8, inert=True), width="fill",
                           height=PICTURE, clip=True)


# -- the panel --------------------------------------------------------------------------------------


def view(d: "Designer", t: Theme) -> Any:
    """The panel. It is built again only when what it shows changes: the search, the chip, the folded sections,
    the picked component, the components there are, its width or the theme."""
    columns = max(int((d.layout.sizes.get(d.layout.docks["design"], 300) - 2 * spacing.GUTTER + GAP) // TILE), 2)
    prefs = d.prefs
    key = (_component._token(), t, d.toolbox_query, d.tool, d.insert_kind, frozenset(d.insert_folded),
           prefs.insert_view, d.insert_recent, columns, prefs.layers_below,
           tuple(_components.all_components()))
    cached = d.__dict__.get("_insert_drawn")
    if cached is not None and cached[0] == key:
        return cached[1]
    widget = _view(d, columns, t)
    d._insert_drawn = (key, widget)
    return widget


def tools(d: "Designer", t: Theme) -> List[Any]:
    """The buttons next to the panel's title: pictures or names, and the layers under them."""
    grid = d.prefs.insert_view == "grid"
    return [
        ui.icon_button("list" if grid else "layout-grid", lambda: d.set_pref("insert_view", "list" if grid else "grid"),
                       size="sm", tooltip=tr("Show as a list") if grid else tr("Show pictures"), theme=t),
        ui.icon_button("panel-bottom", lambda: d.set_pref("layers_below", not d.prefs.layers_below), size="sm",
                       selected=d.prefs.layers_below, tooltip=tr("Layers under the components"), theme=t),
    ]


def _view(d: "Designer", columns: int, t: Theme) -> Any:
    grid = d.prefs.insert_view == "grid"
    search = ui.search_input(d.toolbox_query, d.set_toolbox_query, placeholder=tr("Search or say what you need…"),
                             size="sm", id=SEARCH_ID, on_submit=d.pick_found, theme=t)
    if not grid:  # the icons of the names have the colors of the components' roles
        from .panels import role_legend

        search = _core.row([_core.container(search, width="fill"), role_legend(t)], spacing=6, align="center")
    chips = _core.scrollable(_core.row([_chip(d, "", tr("All"), t),
                                        *(_chip(d, id_, tr(KINDS[id_][0]), t) for id_ in kinds())], spacing=5),
                             direction="horizontal", width="fill", scrollbar_width=0, flip_wheel=True)
    rows = _found_rows(d, grid, columns, t) if d.toolbox_query.strip() else _all_rows(d, grid, columns, t)
    from .panels import scroll_panel

    return _core.column([
        _core.container(_core.column([search, chips], spacing=spacing.BLOCK, width="fill"),
                        padding=(spacing.BLOCK, spacing.GUTTER, spacing.BLOCK, spacing.GUTTER)),
        scroll_panel(_core.column(rows, width="fill", padding=(0, 0, 12, 0))),
    ], width="fill", height="fill")


def _chip(d: "Designer", kind: str, label: str, t: Theme) -> Any:
    on = d.insert_kind == kind
    return _core.button(_core.text(label, size=11.5, color=t.text if on else t.text_muted, wrap=False),
                        lambda: d.set_insert_kind(kind), padding=(3, 9), radius=20,
                        bg=alpha(t.accent, 0.2) if on else t.element, hover_bg=alpha(t.accent, 0.28) if on else t.element_hover,
                        border_color=t.accent if on else t.border_variant, border_width=1.0)


def _all_rows(d: "Designer", grid: bool, columns: int, t: Theme) -> List[Any]:
    """The components by category, each of which can be folded, after the ones used last."""
    rows: List[Any] = []
    kind = d.insert_kind
    if not kind:
        known = {spec.type: spec for spec in _components.all_components()}
        recent = [known[type_] for type_ in d.insert_recent if type_ in known]
        if recent:
            rows += _section(d, "Recent", recent, grid, columns, t)
    for category, items in _components.categories().items():
        shown = [spec for spec in items if not kind or kind_of(spec) == kind]
        if shown:
            rows += _section(d, category, shown, grid, columns, t)
    if kind in ("", "yours"):  # a reusable component of your own joins the panel once it is created
        rows.append(_core.container(ui.tooltip(
            ui.button(tr("New component…"), d.new_component, icon="plus", variant="ghost", size="sm", theme=t),
            tr("A reusable piece for forms and other components, not a window"), position="right", theme=t),
            padding=(spacing.BLOCK, spacing.GUTTER - 4)))
    return rows


def _found_rows(d: "Designer", grid: bool, columns: int, t: Theme) -> List[Any]:
    """What the search finds, the best first, and the agent for what is not there."""
    query = d.toolbox_query.strip()
    specs = d.found_components()
    rows = _items(d, specs, grid, columns, t)
    if not specs:
        rows.append(_core.container(ui.label(tr("No component is called that."), size="sm", color="text_muted", theme=t),
                                    padding=(spacing.BLOCK, spacing.GUTTER)))
    ask = _core.button(_core.row([
        _icon("sparkles", size=14, color=t.accent),
        ui.label(tr("Ask the agent for “{query}”", query=query), size="sm", width="fill", theme=t),
    ], spacing=8, align="center"), lambda: d.agent.compose(tr("Add to the form: {query}", query=query)), width="fill",
        padding=(6, 10), radius=t.radius, bg="transparent", hover_bg=t.ghost_hover, border_color=t.border_variant,
        border_width=1.0)
    rows.append(_core.container(ask, padding=(spacing.BLOCK, spacing.GUTTER)))
    return rows


def _section(d: "Designer", title: str, specs: List["Component"], grid: bool, columns: int, t: Theme) -> List[Any]:
    folded = title in d.insert_folded
    head = _core.button(_core.row([
        _core.text(tr(title), size=12, weight="medium", color=t.text_muted, wrap=False), _core.space(width="fill"),
        _icon("chevron-right" if folded else "chevron-down", size=12, color=t.icon_muted)], align="center"),
        lambda: d.fold_insert(title), width="fill", padding=(5, spacing.GUTTER), bg="transparent", hover_bg=t.ghost_hover)
    return [_core.container(head, padding=(4, 0, 0, 0)), *([] if folded else _items(d, specs, grid, columns, t))]


def _items(d: "Designer", specs: List["Component"], grid: bool, columns: int, t: Theme) -> List[Any]:
    if not grid:
        return [_line(d, spec, t) for spec in specs]
    rows = []
    for at in range(0, len(specs), columns):
        tiles = [_tile(d, spec, t) for spec in specs[at:at + columns]]
        tiles += [_core.space(width="fill")] * (columns - len(tiles))
        rows.append(_core.container(_core.row(tiles, spacing=GAP, width="fill"),
                                    padding=(GAP / 2, spacing.GUTTER), width="fill"))
    return rows


def _tip(spec: "Component") -> str:
    from .panels import plain_doc

    about = plain_doc(tr(spec.description)) if spec.description else tr(spec.label)
    return f"{_roles.name(_roles.of(spec))} · {about}"


def _tile(d: "Designer", spec: "Component", t: Theme) -> Any:
    """A component's picture over its name. Press and drag it onto the form, or click it and then the form."""
    picked = d.tool == spec.type
    name = _core.container(_core.text(tr(spec.label), size=11.5, color=t.text if picked else t.text_muted,
                                      ellipsis=True), width="fill", height=NAME, padding=(0, 6, 4, 6), center=True)
    body = _core.container(_core.column([picture(spec, t), name], width="fill"), width="fill", height=PICTURE + NAME,
                           radius=t.radius, bg=alpha(t.accent, 0.12) if picked else t.background,
                           border_color=t.accent if picked else t.border_variant, border_width=1, clip=True)
    if not picked:  # the widget itself highlights it under the pointer
        body = body.style(hover={"background": t.ghost_hover, "border_color": t.border})
    return ui.tooltip(_core.mouse_area(body, on_press=lambda: d.press_tool(spec.type),
                                       on_double_click=lambda: d.place_component(spec.type), cursor="grab"),
                      _tip(spec), position="right", theme=t)


def _line(d: "Designer", spec: "Component", t: Theme) -> Any:
    """A component in the list of names."""
    from .panels import press_row

    return ui.tooltip(press_row(d, f"tool:{spec.type}", tr(spec.label), lambda: d.press_tool(spec.type), t,
                                icon=spec.icon, selected=d.tool == spec.type, icon_color=_roles.icon_color(spec, t),
                                on_double_click=lambda: d.place_component(spec.type)),
                      _tip(spec), position="right", theme=t)
