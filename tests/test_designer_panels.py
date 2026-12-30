"""The side bar, the Insert and Layers panels and the quick bar of the designer."""

import ast
from pathlib import Path

import pytest

import pyzed as pz
from pyzed import _core, designer, ui
from pyzed.designer import commands, components, docks, insert_panel, layers_panel, locale, quick_bar, side_bar
from pyzed.designer.app import Carry, Designer
from pyzed.designer.docks import DockLayout
from pyzed.designer.model import Form
from pyzed.designer.preferences import DesignerSettings


@pytest.fixture
def app(tmp_path):
    form = Form(width=400, height=300, grid=10)
    add(form, "heading", "welcome", 20, 20, 200, 30, text="Welcome back")
    add(form, "input", "email", 20, 60, 200, 28, placeholder="you@example.com")
    add(form, "input", "password", 20, 100, 200, 28, secure=True)
    add(form, "panel", "box", 20, 140, 300, 120)
    add(form, "button", "ok", 10, 10, 100, 28, parent="box", text="Sign in")
    add(form, "timer", "clock", 0, 0, 100, 28, interval=1500)
    app = Designer(designer.save(form, tmp_path / "main"), language_servers=False)
    app.window_size = (1440, 900)
    return app


def add(form, type_, name, x, y, w, h, parent=None, **props):
    control = components.get(type_).create(name, x, y, w, h)
    control.parent = parent
    control.props.update(props)
    return form.add(control)


def types(specs):
    return [spec.type for spec in specs]


# -- the docks and the side bar --------------------------------------------------------


def test_a_layout_saved_before_the_layers_panel_keeps_it_next_to_the_components():
    old = DockLayout({"design": "right", "project": "left"}, order=["project", "design", "events"])
    assert old.docks["layers"] == "right" and old.home["layers"] == "right"
    assert old.order[:3] == ["project", "design", "layers"]
    assert DockLayout().docks["layers"] == "left"
    kept = DockLayout.from_snapshot({**old.snapshot(), "docks": {**old.docks, "layers": "bottom"}})
    assert kept.docks["layers"] == "bottom"


def test_the_side_bar_shows_and_hides_the_panels(app):
    assert app.left_tab == "design" and side_bar.replaces_tabs(app, "left") and not side_bar.replaces_tabs(app, "right")
    app.toggle_panel("layers")
    assert app.left_tab == "layers" and app.dock_visible("left")
    app.toggle_panel("layers")  # the icon of the panel shown closes the dock
    assert not app.dock_visible("left")
    assert side_bar.view(app, app.theme_obj) is not None  # the icons stay
    assert app.toggle_panel("search") is not None and app.layout.is_showing("search", app)  # to its text field
    app.open_panel_menu("project")
    assert app.layout.is_showing("project", app) and app.layout.menu == "left"
    app.toggle_panel("agent")
    assert app.layout.is_showing("agent", app)
    left = app.dock_windows.zone_rects()["left"]
    app.set_pref("side_bar", "tabs")
    assert side_bar.view(app, app.theme_obj) is None and not side_bar.replaces_tabs(app, "left")
    assert left[2] - app.dock_windows.zone_rects()["left"][2] == side_bar.WIDTH["labels"]
    assert not docks.PANELS["dependencies"].available(app) and docks.PANELS["dependencies"].short_title == "Packages"


def test_every_way_of_showing_the_left_dock_draws(app, tmp_path):
    for mode in side_bar.WIDTH:
        for panel in ("design", "layers"):
            for view, below in (("grid", False), ("list", True)):
                for key, value in (("side_bar", mode), ("insert_view", view), ("layers_below", below)):
                    app.set_pref(key, value)
                app.show_panel(panel)
                app.view()
                assert not app.logs.error
    assert not [entry for entry in app.logs.log.entries if entry.level == "error"]


def test_the_choices_of_the_panels_are_checked_when_they_are_read():
    prefs = DesignerSettings.from_dict({"side_bar": "wide", "insert_view": 3, "layers_order": "front",
                                        "recent_components": ["button"] * 40})
    assert (prefs.side_bar, prefs.insert_view, prefs.layers_order) == ("labels", "grid", "front")
    assert len(prefs.recent_components) == 12
    prefs.use_component("label")
    prefs.use_component("button")
    assert prefs.recent_components == ["button", "label"]


# -- insert ----------------------------------------------------------------------------


#: Pyzed's own components: other tests leave theirs registered, some with the same names.
KNOWN = [spec for spec in components.all_components() if spec.category != "Custom"]


@pytest.mark.parametrize("query, first", [
    ("button", "button"), ("combobox", "select"), ("textbox", "input"), ("QLineEdit", "input"), ("groupbox", "panel"),
    ("contraseña", "input"), ("casilla", "checkbox"), ("pick a date", "date_picker"), ("spinbox", "number"),
    ("progressbar", "progress"), ("DataGrid", "table"), ("stars", "rating"), ("boton", "button"),
])
def test_the_search_knows_other_names(query, first, monkeypatch):
    if query in ("contraseña", "casilla", "boton"):
        monkeypatch.setattr(insert_panel, "tr", lambda text, **_: locale._ES.get(text, text))
    assert first in types(insert_panel.found(query, KNOWN))[:2]


def test_the_search_finds_nothing_for_other_words():
    assert insert_panel.found("zzqx", components.all_components()) == []
    assert len(insert_panel.found("", components.all_components())) == len(components.all_components())


def test_enter_picks_the_first_component_found(app):
    assert app.pick_found() is None  # nothing searched
    app.doc.select("ok")
    app.focus = "canvas"
    app.set_toolbox_query("combobox")
    assert app.focus == "panel"  # Backspace and Delete are for the text
    app.pick_found()
    assert app.tool == "select" and app.toolbox_query == ""
    app.on_key("enter")  # the key that picked it: it does not open the button's code
    assert app.editing is None
    app.on_key("escape")
    assert app.tool is None
    app.set_toolbox_query("table")
    app.on_key("escape")
    assert app.toolbox_query == ""


def test_a_double_click_places_a_component_where_it_can_be_seen(app):
    app.press_tool("button")
    app.window_release()
    app.press_tool("button")
    app.place_component("button")
    app.window_release()
    first = app.doc.primary
    assert first.name == "button1" and app.tool is None and app.carry is None
    app.place_component("button")
    second = app.doc.primary
    assert (second.x, second.y) != (first.x, first.y) and second.parent is None
    app.doc.select("box")
    app.place_component("label")
    assert app.doc.primary.parent == "box"
    before = len(app.doc.form.controls)
    app.place_component("timer")  # its first click added it already
    assert len(app.doc.form.controls) == before


def test_the_recent_components_stay_still_while_placing(app):
    assert app.insert_recent == ()
    app.place_component("button")
    app.place_component("label")
    assert app.prefs.recent_components[:2] == ["label", "button"] and app.insert_recent == ()
    app.show_panel("design")
    assert app.insert_recent == ("label", "button")


def test_the_insert_panel_is_drawn_again_only_when_it_changes(app):
    t = app.theme_obj
    drawn = insert_panel.view(app, t)
    app.doc.select("ok")
    assert insert_panel.view(app, t) is drawn
    app.fold_insert("Forms")
    folded = insert_panel.view(app, t)
    assert folded is not drawn
    app.set_insert_kind("layout")
    assert insert_panel.view(app, t) is not folded and app.insert_kind == "layout"
    app.set_toolbox_query("button")
    assert app.found_components() == []  # a chip narrows the search too
    app.set_insert_kind("layout")  # pressed again: every kind
    assert types(app.found_components())[0] == "button"


def test_every_component_has_a_picture_and_a_kind(app):
    for spec in components.all_components():
        assert insert_panel.picture(spec, app.theme_obj) is insert_panel.picture(spec, app.theme_obj)
        assert insert_panel.kind_of(spec) in insert_panel.KINDS
    known = {spec.type for spec in components.all_components()}
    assert set(insert_panel.SAMPLES) | insert_panel.ICON_ONLY | set(insert_panel.WORDS) <= known
    for type_, sample in insert_panel.SAMPLES.items():
        assert [name for name in sample.props if components.get(type_).prop(name) is None] == [], type_


# -- layers ----------------------------------------------------------------------------


def test_the_layers_go_in_the_order_of_the_form_or_from_the_front(app):
    assert layers_panel.names(app) == ["welcome", "email", "password", "box", "ok", "clock"]
    app.set_pref("layers_order", "front")
    assert layers_panel.names(app) == ["box", "ok", "password", "email", "welcome", "clock"]


@pytest.mark.parametrize("order, zone, expected", [
    ("form", "after", ["email", "welcome", "password", "box"]), ("form", "before", ["welcome", "email", "password", "box"]),
    ("front", "after", ["welcome", "email", "password", "box"]), ("front", "before", ["email", "welcome", "password", "box"]),
])
def test_a_layer_is_dropped_where_the_line_shows(app, order, zone, expected):
    app.set_pref("layers_order", order)
    app.drop_in_outline(["welcome"], "email", zone)
    assert [c.name for c in app.doc.form.children(None) if c.name != "clock"] == expected


def test_the_layers_say_what_each_control_shows(app):
    form = app.doc.form
    assert layers_panel.note(form["welcome"]) == "“Welcome back”"
    assert layers_panel.note(form["email"]) == "“you@example.com”"
    assert layers_panel.note(form["password"]) == "••••••"
    assert layers_panel.note(form["clock"]) == "every 1.5 s"
    app.doc.set_prop("clock", "interval", 40)
    assert layers_panel.note(form["clock"]) == "every 40 ms"


def test_searching_the_layers_keeps_what_holds_a_result(app):
    app.folded = {"box"}
    app.set_layers_query("sign")
    assert layers_panel.names(app) == ["box", "ok"]
    layers_panel.view(app, app.theme_obj)
    app.set_layers_query("text box")
    assert layers_panel.names(app) == ["email", "password"]
    app.set_layers_query("nothing")
    assert layers_panel.names(app) == [] and app.reveal_row() is None
    layers_panel.view(app, app.theme_obj)
    app.start_rename("welcome")  # its row has to be there
    assert app.layers_query == "" and app.left_tab == "layers" and app.renaming == "welcome"


def test_the_layers_can_go_under_the_components(app):
    app.set_pref("layers_below", True)
    assert not docks.PANELS["layers"].available(app) and app.layers_place == "design"
    app.start_rename("welcome")
    assert app.left_tab == "design"


# -- the quick bar ---------------------------------------------------------------------


def bar(app):
    return quick_bar.quick_bar(app, app.rects, app.theme_obj)


def test_the_quick_bar_goes_next_to_the_selection(app):
    assert bar(app) is None
    app.doc.select("ok")
    app._selection_changed()
    assert bar(app).area == (30, 150, 100, 28)
    app.doc.select(["welcome", "email"])
    assert bar(app).area == (20, 20, 200, 68)
    app.tool = "label"
    assert bar(app) is None  # out of the way while placing
    app.tool = None
    app.carry = Carry("outline", ["welcome"], (0, 0))
    assert bar(app) is not None
    app.carry.moved = True
    assert bar(app) is None
    app.carry = None
    app.doc.select("clock")
    assert bar(app) is None  # it is not on the canvas
    app.doc.select("ok")
    commands.run("quick_bar", app)
    assert not app.prefs.quick_bar and bar(app) is None


def test_the_quick_bar_menus_close_with_the_selection(app):
    app.doc.select("ok")
    app.toggle_quick_menu("type")
    app.view()
    assert app.quick_menu == "type"
    app.doc.select("welcome")
    app._selection_changed()
    assert app.quick_menu is None
    app.toggle_quick_menu("level")
    app.set_quick("welcome", "level", "2")
    assert app.doc.form["welcome"].props["level"] == "2" and app.quick_menu is None


def test_a_control_becomes_another_type_with_what_both_have(app):
    doc = app.doc
    assert "link" in quick_bar.types_for("button") and quick_bar.types_for("timer") == []
    doc.wire("ok", "click")
    app.change_type("ok", "link")
    link = doc.form["ok"]
    assert (link.type, link.props["text"], link.parent) == ("link", "Sign in", "box")
    assert link.events == {"click": "ok_click"} and "variant" not in link.props
    app.change_type("ok", "badge")  # it has no click event
    assert doc.form["ok"].events == {} and doc.form["ok"].props["text"] == "Sign in"
    doc.undo()
    assert doc.form["ok"].type == "link" and doc.form["ok"].events == {"click": "ok_click"}
    app.change_type("box", "card")
    assert doc.form["ok"].parent == "box" and doc.form["box"].type == "card"


def test_asking_the_agent_names_the_controls(app):
    app.ask_agent(["welcome", "email"])
    assert app.layout.is_showing("agent", app)


def test_every_text_of_the_bar_and_the_pictures_is_translated():
    texts = {name for name, _categories in insert_panel.KINDS.values()}
    texts |= {panel.short or panel.name for panel in docks.PANELS.values()}
    for sample in insert_panel.SAMPLES.values():
        texts |= {line for key, value in sample.props.items() if isinstance(value, str) and key not in ("align", "size")
                  for line in value.split("\n")}
    for node in ast.walk(ast.parse(Path(quick_bar.__file__).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) in ("_tool", "_drop"):
            texts |= {a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)
                      and a.value[:1].isupper()}
    assert len(texts) > 60
    assert sorted(text for text in texts if text not in locale._ES) == []


# -- what floats on the board ----------------------------------------------------------


@pytest.mark.parametrize("area, zoom, expected", [
    ((100, 100, 60, 20), 1.0, (110, 70)),  # over it, 10 pixels away
    ((100, 100, 60, 20), 2.0, (40, 20)),  # its size and distance do not follow the zoom
    ((100, 10, 60, 20), 1.0, (110, 36)),  # no room over it: under it
    ((0, 0, 400, 300), 1.0, (180, 8)),  # it takes all the height: inside its top edge
    ((0, 100, 20, 20), 1.0, (8, 70)),  # never past the edges
])
def test_what_floats_goes_next_to_its_area(area, zoom, expected, tmp_path):
    Image = pytest.importorskip("PIL.Image")

    class Board(pz.App):
        def view(self):
            content = _core.container(width=400, height=300)
            tag = _core.container(width=40, height=20, bg="#ff0000")
            return _core.board(content, id=f"floats-{area}-{zoom}", zoom=zoom, margin=0,
                               floating=tag, floating_at=area, floating_gap=(10, 6))

    path = tmp_path / "board.png"
    Board().screenshot(path, size=(400, 300), scale=1)
    red = Image.open(path).convert("RGB")
    dots = [(x, y) for y in range(300) for x in range(400) if red.getpixel((x, y))[0] > 200]
    assert dots and dots[0] == expected and len(dots) == 800


@pytest.mark.parametrize("zoom, width, shown", [(1.0, 40, True), (0.3, 40, False), (1.0, 390, False)])
def test_what_floats_hides_where_it_would_cover_everything(zoom, width, shown, tmp_path):
    """Over a tiny picture of the content, or in a board narrower than it."""
    Image = pytest.importorskip("PIL.Image")

    class Board(pz.App):
        def view(self):
            tag = _core.container(width=width, height=20, bg="#ff0000")
            return _core.board(_core.container(width=400, height=300), id=f"cramped-{zoom}-{width}", zoom=zoom,
                               margin=0, floating=tag, floating_at=(100, 100, 60, 20))

    path = tmp_path / "board.png"
    Board().screenshot(path, size=(400, 300), scale=1)
    colors = {color[0] > 200 for _count, color in Image.open(path).convert("RGB").getcolors(65536)}
    assert (True in colors) is shown


def test_a_board_says_what_is_wrong_with_what_floats():
    with pytest.raises((TypeError, ValueError)):
        _core.board(ui.label("a"), id="b", floating=ui.label("b"), floating_at=(1, 2))


# -- narrow windows and panels ---------------------------------------------------------


def test_the_title_bar_leaves_room_for_the_window_buttons(app, monkeypatch):
    seen = []
    monkeypatch.setattr(ui, "icon_button", lambda icon, *a, **k: seen.append(icon) or _core.space())
    for width, as_icon in ((1440, False), (1000, True)):
        app.window_size = (width, 700)
        seen.clear()
        app.title_center(app.theme_obj)
        assert ("search" in seen) is as_icon


def test_the_about_box_is_as_tall_as_what_it_says(tmp_path):
    Image = pytest.importorskip("PIL.Image")

    class Box(pz.App):
        def view(self):
            return _core.column([ui.about("Notes", "1.2", "A small app.", links=[("Website", None)]),
                                 _core.container(width="fill", height=4, bg="#ff0000")])

    path = tmp_path / "about.png"
    Box().screenshot(path, size=(300, 600), scale=1)
    picture = Image.open(path).convert("RGB")
    under = next(y for y in range(600) if picture.getpixel((150, y))[0] > 200 and picture.getpixel((150, y))[1] < 40)
    assert under < 260
