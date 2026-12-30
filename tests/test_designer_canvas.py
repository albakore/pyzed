"""The canvas of the designer (zoom, multiple selection, held keys, measuring) and editing several controls."""

import pytest

from pyzed import _core, designer, ui
from pyzed.designer import canvas, commands, components, geometry, layers_panel, menus, panels, surface, thumbnails
from pyzed.designer.app import Designer
from pyzed.designer.document import Document
from pyzed.designer.model import Form
from pyzed.ui.base import format_keys


@pytest.fixture
def keys(monkeypatch):
    """The modifier keys held down: a set the test changes."""
    down = set()
    monkeypatch.setattr(canvas, "held", lambda *names: any(name in down for name in names))
    return down


@pytest.fixture
def app(tmp_path):
    form = Form(width=400, height=300, grid=10)
    for name, x, y in (("a", 20, 20), ("b", 150, 20), ("c", 20, 120)):
        add(form, "button", name, x, y, 100, 40)
    add(form, "panel", "box", 200, 100, 180, 150)
    add(form, "label", "inner", 10, 10, 60, 20, parent="box")
    add(form, "label", "deep", 10, 60, 60, 20, parent="box")
    app = Designer(designer.save(form, tmp_path / "main"), language_servers=False)
    app.smart_guides = False
    return app


def add(form, type_, name, x, y, w, h, parent=None):
    control = components.get(type_).create(name, x, y, w, h)
    control.parent = parent
    return form.add(control)


def drag(app, dx, dy, steps=1):
    """Moves the pointer by ``dx``, ``dy`` from where the drag started."""
    ox, oy = app.drag.origin
    for i in range(1, steps + 1):
        app.view_pointer = (ox + dx * i / steps, oy + dy * i / steps)
        app._drag_to()


def spot(app, name):
    c = app.doc.form[name]
    return c.x, c.y


# -- the view ------------------------------------------------------------------------


def test_zoom_steps_and_fit(app):
    view = app.canvas
    assert view is canvas.view(app.doc) and view.label == "100%" and view.unit == 1
    app.zoom_canvas(1)
    assert view.zoom == 1.1
    app.zoom_canvas(0)
    app.zoom_canvas(-1)
    assert view.zoom == 0.9
    app.canvas_zoomed(app.canvas, 0.52)  # the wheel stops anywhere; the commands go on from there
    app.zoom_canvas(1)
    assert view.zoom == 0.67
    for _ in canvas.ZOOMS:
        app.zoom_canvas(1)
    assert view.zoom == canvas.MAX_ZOOM
    asked = view.fit
    app.zoom_to_fit()
    assert view.fit == asked + 1 and view.area is None
    app.doc.select(["a", "b"])
    app.zoom_to_selection()
    assert view.fit == asked + 2 and view.area == (20, 20, 230, 40)
    app.doc.select(None)
    app.zoom_to_selection()  # nothing selected: the whole form
    assert view.area is None


def test_every_document_keeps_its_own_zoom(app):
    other = Document(Form())
    canvas.view(other).zoom = 2.0
    assert app.canvas.zoom == 1.0 and canvas.view(other).id != app.canvas.id


def test_board_arguments():
    content = _core.space(width=10, height=10)
    _core.board(content, id="b", zoom=0.5, fit=1, fit_area=(0, 0, 5, 5), marquee=(1, 1, 4, 4))
    with pytest.raises(TypeError):
        _core.board(content, id="b", marquee="everything")


def test_canvas_draws_at_any_zoom(app, tmp_path):
    app.doc.select(["a", "b"])
    for zoom in (0.25, 1.0, 3.0):
        app.canvas.zoom = zoom
        app.screenshot(tmp_path / "canvas.png", size=(1200, 760), scale=1)


# -- selection -----------------------------------------------------------------------


def test_shift_click_adds_and_removes(app, keys):
    app.press_control("a")
    app.release()
    keys.add("shift")
    app.press_control("b")
    app.release()
    assert set(app.doc.selection) == {"a", "b"}
    app.press_control("a")  # it leaves when released without moving...
    assert "a" in app.doc.selection
    app.release()
    assert app.doc.selection == ["b"]
    app.press_control("a")
    app.release()
    app.press_control("a")  # ...and stays when it is dragged
    keys.clear()
    drag(app, 30, 0)
    app.release()
    assert set(app.doc.selection) == {"a", "b"} and spot(app, "a") == (50, 20)


def test_band_adds_with_shift(app, keys):
    app.doc.select("c")
    keys.add("shift")
    app.pointer = app.view_pointer = (5, 5)
    app.press_empty()
    drag(app, 140, 40)
    app.release()
    assert set(app.doc.selection) == {"c", "a"}
    keys.clear()
    app.pointer = app.view_pointer = (5, 5)
    app.press_empty()
    assert app.doc.selection == []
    drag(app, 390, 290)
    app.release()
    assert set(app.doc.selection) == {"a", "b", "c", "box"}  # what is in the box moves with it


def test_walk_the_selection(app):
    app.doc.select("deep")
    app.select_parent()
    assert app.doc.selection == ["box"]
    app.select_parent()
    assert app.doc.selection == []
    app.select_step(1)
    assert app.doc.selection == ["a"]
    app.select_step(1)
    assert app.doc.selection == ["b"]
    app.select_step(-1)
    app.select_step(-1)  # before the first, the last
    assert app.doc.selection == ["c"]
    app.doc.select("inner")
    app.select_step(1)
    assert app.doc.selection == ["deep"]


# -- held keys while dragging --------------------------------------------------------


def test_alt_drag_moves_a_copy(app, keys):
    app.doc.clipboard = ["kept"]
    keys.add("alt")
    app.press_control("a")
    drag(app, 0, 60, steps=3)
    app.release()
    assert spot(app, "a") == (20, 20)
    (copy,) = app.doc.selection
    assert copy != "a" and spot(app, copy) == (20, 80)
    assert app.doc.clipboard == ["kept"]
    app.undo()  # one step: the copy and its move
    assert app.doc.form.get(copy) is None and len(app.doc.form.controls) == 6


def test_escape_takes_the_copy_back(app, keys):
    keys.add("alt")
    app.press_control("a")
    drag(app, 0, 60)
    assert len(app.doc.form.controls) == 7
    app.focus = "canvas"
    app.on_key("escape")
    assert app.drag is None and len(app.doc.form.controls) == 6 and app.doc.selection == ["a"]
    assert spot(app, "a") == (20, 20)


def test_shift_keeps_a_move_on_one_axis(app, keys):
    app.press_control("a")
    keys.add("shift")
    drag(app, 14, 52)
    assert spot(app, "a") == (20, 70)
    drag(app, 60, 21)
    assert spot(app, "a") == (80, 20)


def test_ctrl_turns_snapping_off(app, keys):
    app.press_control("a")
    drag(app, 13, 0)
    assert spot(app, "a") == (30, 20)
    keys.add("ctrl")
    drag(app, 13, 3)
    assert spot(app, "a") == (33, 23)


def test_shift_resizes_in_proportion(app, keys):
    app.doc.select("a")
    app.press_handle("se")
    keys.add("shift")
    drag(app, 50, 0)
    c = app.doc.form["a"]
    assert (c.width, c.height) == (150, 60)
    assert canvas.keep_ratio((10, 10, 100, 50), (10, 10, 200, 50), "e") == (10, 10, 200, 100)
    assert canvas.keep_ratio((10, 10, 100, 50), (-90, 10, 200, 50), "nw") == (-90, -40, 200, 100)


# -- measuring -----------------------------------------------------------------------


def test_distances_between_rectangles():
    apart = geometry.distances((0, 0, 10, 10), (30, 0, 10, 10))
    assert [(line, length) for line, length in apart] == [((10, 5, 30, 5), 20)]
    inside = dict((length, line) for line, length in geometry.distances((10, 20, 30, 30), (0, 0, 100, 100)))
    assert set(inside) == {10, 60, 20, 50}
    assert geometry.distances((0, 0, 10, 10), (0, 0, 10, 10)) == []


def test_alt_measures_to_what_is_under_the_pointer(app, keys):
    app.doc.select("a")
    app.over_form = True
    app.pointer = (160, 30)
    assert canvas.measures(app) == []
    keys.add("alt")
    assert [length for _line, length in canvas.measures(app)] == [30]  # from a to b
    app.pointer = (390, 290)  # an empty spot: to the sides of the form
    assert sorted(length for _line, length in canvas.measures(app)) == [20, 20, 240, 280]


def test_size_tag_leaves_the_neighbors_alone():
    rect, form = (100, 100, 80, 30), (400, 300)
    assert surface.tag_spot(rect, 50, [], form)[1] > 130  # under it
    assert surface.tag_spot(rect, 50, [(90, 130, 200, 40)], form)[1] < 100  # something there: over it
    x, y = surface.tag_spot((0, 0, 400, 300), 50, [], form)
    assert 0 <= x and 0 < y < 300  # as tall as the form: inside it


# -- arranging -----------------------------------------------------------------------


def test_align_controls_of_different_containers(app):
    app.doc.select(["a", "inner"])
    app.align("left")
    assert app.rects["inner"][0] == app.rects["a"][0]


def test_align_and_center_in_the_container(app):
    app.doc.select("inner")
    app.align("right")
    assert app.doc.form["inner"].x == 180 - 60
    app.center("vertical")
    assert app.doc.form["inner"].y == (150 - 20) / 2
    app.doc.select("a")
    app.center("horizontal")
    assert app.doc.form["a"].x == 150


# -- several controls at once --------------------------------------------------------


def test_an_edit_reaches_every_selected_control(app):
    form = app.doc.form
    app.doc.select(["a", "b"])
    prop = next(p for p in components.get("button").props if p.name == "text")
    app.prop_setter("a", prop)("Go")
    assert form["a"].props["text"] == form["b"].props["text"] == "Go" and form["c"].props.get("text") != "Go"
    app.set_style("a", "radius", 12)
    assert form["a"].style["radius"] == form["b"].style["radius"] and "radius" not in form["c"].style
    app.undo()
    app.undo()
    assert app.doc.form["b"].props.get("text") != "Go" and "radius" not in app.doc.form["a"].style


def test_rows_know_what_was_changed(app):
    form = app.doc.form
    prop = next(p for p in components.get("button").props if p.name == "icon")
    app.doc.select("a")
    assert not panels.prop_state(app, form["a"], prop).changed
    app.prop_setter("a", prop)("star")
    state = panels.prop_state(app, form["a"], prop)
    assert state.changed and not state.mixed
    app.doc.select(["a", "b"])
    state = panels.prop_state(app, form["a"], prop)
    assert state.changed and state.mixed
    state.on_reset()
    assert not panels.prop_state(app, form["a"], prop).changed
    app.set_style("a", "radius", 4)
    state = panels.style_state(app, "a", ("radius",))
    assert state.changed and not state.mixed
    state.on_reset()
    assert "radius" not in form["a"].style and "radius" not in form["b"].style


def test_values_are_not_shared_between_controls(app):
    items = ["one"]
    app.doc.set_props(["a", "b"], "items", items)
    app.doc.form["a"].props["items"].append("two")
    assert app.doc.form["b"].props["items"] == ["one"] == items


def test_shared_properties():
    names = [p.name for p in panels.shared_props([components.get("button"), components.get("button")])]
    assert "text" in names
    mixed = [p.name for p in panels.shared_props([components.get("button"), components.get("checkbox")])]
    assert set(mixed) < set(names)


def test_filter_properties(app, monkeypatch):
    app.doc.select("a")
    t = app.theme_obj
    everything = _titles_shown(app, t, monkeypatch)
    app.set_prop_query("Rotation")
    found = _titles_shown(app, t, monkeypatch)
    assert found and len(found) < len(everything) and all("rotation" in title for title in found)
    app.set_prop_query("no such thing")
    assert _titles_shown(app, t, monkeypatch) == []
    app.set_prop_query("")
    assert panels._titles is None


def _titles_shown(app, t, monkeypatch):
    """The names of the rows left by the filter of the Properties panel."""
    shown = []
    matching = panels._matching

    def spy(groups, query, titles):
        out = matching(groups, query, titles)
        shown.extend(titles[id(row)] for _title, rows in out for row in rows if id(row) in titles)
        return out

    with monkeypatch.context() as patch:
        patch.setattr(panels, "_matching", spy)
        panels.properties(app, t)
        if not app.prop_query:  # unfiltered: count the rows instead
            rows = panels.control_properties(app, t)
            return [r for r in rows if not isinstance(r, panels.Group)]
    return shown


# -- the outline ---------------------------------------------------------------------


def test_rename_in_the_outline(app):
    app.start_rename("a")
    assert app.renaming == "a" and app.focus == "rename" and app.doc.selection == ["a"]
    app.set_name_buffer("save")
    app.on_key("enter")
    assert app.renaming is None and app.focus == "canvas"
    assert app.doc.form.get("save") is not None and app.doc.selection == ["save"]
    app.start_rename("save")
    app.set_name_buffer("other")
    app.on_key("escape")
    assert app.doc.form.get("save") is not None and app.doc.form.get("other") is None
    app.start_rename("save")
    app.set_name_buffer("go")
    app.press_control("save")  # pressing it meanwhile: it is called go now
    assert app.doc.selection == ["go"]


def test_f2_renames(app):
    app.doc.select("b")
    app.focus = "canvas"
    app.on_key("f2")
    assert app.renaming == "b"
    app.view()


def test_the_outline_scrolls_to_the_selection(app):
    for i in range(40):
        add(app.doc.form, "label", f"row{i}", 0, 0, 20, 10)
    app.folded = {"box"}
    names = layers_panel.names(app)
    assert "inner" not in names and len(names) == 44
    app.outline_scrolled({"y": 0, "height": 200})
    app.doc.select(names[0])
    assert app.reveal_row() is None  # in sight
    app.doc.select(names[-1])
    assert app.reveal_row() is not None
    app.doc.select("inner")
    app.reveal_row()
    assert "box" not in app.folded  # what holds it is unfolded


# -- menus, thumbnails and fields ----------------------------------------------------


def test_menus_name_commands_that_exist(app):
    def check(entries):
        for entry in entries:
            if isinstance(entry, menus.Sub):
                assert entry.build is not None or entry.entries, entry.id
                check(entry.entries)
            elif entry != menus.LINE:
                assert entry in commands.BY_ID, entry

    for name, entries in menus.MENUS.items():
        check(entries)
        for sub in (e for e in entries if isinstance(e, menus.Sub)):
            app.open_submenu(sub.id)
            menus.view(app, name, app.theme_obj, before=name != "file")


def test_open_a_submenu_and_close_the_menu(app):
    app.toggle_app_menu("file")
    app.open_submenu("edit")
    assert app.app_menu == "file" and app.submenu == "edit"
    app.close_app_menu()
    assert app.app_menu is None
    app.toggle_app_menu("view")
    assert app.submenu is None


def test_thumbnails(app):
    from pyzed.designer import new

    picture = thumbnails.picture(app.doc.form)
    assert isinstance(thumbnails.thumbnail(picture, app.theme_obj, height=90, id="x"), _core.Widget)
    for template in new.templates():
        thumbnails.template(template.name, app.theme_obj)


def test_new_dialog_shows_the_templates(app, tmp_path):
    app.new()
    app.screenshot(tmp_path / "new.png", size=(1200, 800), scale=1)


def test_number_field_without_a_value():
    seen = []
    ui.number_field(None, seen.append, placeholder="Auto", start=8)
    ui.number_field(3, seen.append)


def test_keys_with_a_minus():
    assert [chord[-1] for chord in format_keys("ctrl-- ctrl-= -")] == ["-", "=", "-"]
    assert [len(chord) for chord in format_keys("ctrl-- ctrl-= -")] == [2, 2, 1]


def test_narrow_toolbar(app):
    app.doc.select("a")
    app.window_size = (1000, 700)
    app.view()
    app.window_size = (1600, 900)
    app.view()
