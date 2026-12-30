"""Several sizes: the form on the canvas of the designer in more than one size at once."""

import pytest

from pyzed import designer
from pyzed.designer import canvas, component_view, components, menus, sizes, surface, try_mode
from pyzed.designer import layout as form_layout
from pyzed.designer.app import Designer
from pyzed.designer.model import Form
from pyzed.designer.scene import Scene, new_component

NARROW, LARGE = 0, 1


@pytest.fixture
def keys(monkeypatch):
    down = set()
    monkeypatch.setattr(canvas, "held", lambda *names: any(name in down for name in names))
    return down


def add(form, type_, name, x, y, w, h, parent=None, anchor=("left", "top")):
    control = components.get(type_).create(name, x, y, w, h)
    control.parent, control.anchor = parent, anchor
    return form.add(control)


@pytest.fixture
def app(tmp_path, keys):
    form = Form(name="main", width=600, height=400, grid=10)
    add(form, "heading", "head", 20, 20, 200, 30)
    add(form, "input", "field", 20, 70, 440, 30, anchor=("left", "right", "top"))
    add(form, "button", "send", 480, 70, 100, 30, anchor=("right", "top"))
    add(form, "panel", "box", 20, 120, 560, 200, anchor=("left", "right", "top"))
    add(form, "button", "inner", 440, 20, 100, 30, parent="box", anchor=("right", "top"))
    app = Designer(designer.save(form, tmp_path / "main"), language_servers=False)
    app.smart_guides = False
    app.dialog = None
    app.toggle_sizes()
    return app


def state(app):
    return sizes.state(app.doc)


def over(app, index, x, y):
    """The pointer goes to a point of the frame ``index``."""
    frame = state(app).frame(index)
    app.pointer_moved_view(frame.x + x, frame.y + y)
    sizes.moved(app, index, x, y)


def press(app, index, name):
    """Presses the middle of a control in the frame ``index``, as its box there does."""
    frame = state(app).frame(index)
    x, y, w, h = form_layout.resolve(app.doc.form, frame.size)[name]
    over(app, index, x + w / 2, y + h / 2)
    sizes.take(app, index)
    app.press_control(name)


def drag(app, dx, dy, steps=4):
    ox, oy = app.view_pointer
    for i in range(1, steps + 1):
        app.pointer_moved_view(ox + dx * i / steps, oy + dy * i / steps)


# -- the frames --------------------------------------------------------------------------------------


def test_it_starts_with_a_narrow_and_a_large_one(app):
    assert app.several_sizes
    assert sizes.starting((600, 400)) == [(390, 400), (1030, 400)]
    assert sizes.starting((400, 300)) == [(280, 300), (720, 300)]  # already narrow: narrower still
    design, narrow, large = state(app).frames()
    assert design.index is None and design.size == (600, 400)
    assert (narrow.size, large.size) == ((390, 400), (1030, 400))
    # the large one is as wide as the other two side by side, over them
    assert large.y < narrow.y == design.y and large.x == narrow.x == 0 and design.x == 390 + sizes.GAP
    assert app.doc.form.sizes == [] and not app.doc.dirty  # nothing to save until they are changed
    app.view()


def test_the_rows_show_them_as_large_as_they_fit():
    shown = {None: (400, 300), 0: (400, 300), 1: (400, 300)}
    rows, zoom = sizes.arrange(shown, (1400, 400))
    assert rows == [[None, 0, 1]] and zoom == 1
    rows, _zoom = sizes.arrange(shown, (450, 1200))
    assert rows == [[1], [0], [None]]
    rows, zoom = sizes.arrange({None: (560, 440), 0: (390, 440), 1: (990, 440)}, (1000, 800))
    assert rows == [[1], [0, None]] and 0.7 < zoom < 1


@pytest.mark.parametrize("size, index, name", [
    ((600, 400), None, "Design"), ((390, 844), 0, "Phone"), ((844, 390), 0, "Phone"), ((1280, 720), 0, "Laptop"),
    ((500, 400), 0, "Narrow"), ((700, 400), 0, "Large"), ((600, 500), 0, "Tall"), ((600, 300), 0, "Short"),
    ((600, 400), 0, "Same size"),
])
def test_a_size_is_called_by_what_it_is(size, index, name):
    assert sizes.name_of(size, (600, 400), index)[0] == name


def test_they_have_a_zoom_of_their_own(app):
    several = app.canvas
    app.zoom_canvas(-1)
    app.toggle_sizes()
    assert not app.several_sizes and app.canvas is not several and app.canvas.zoom == 1
    app.toggle_sizes()
    assert app.canvas is several and several.fit >= 2


def test_the_command_and_its_menu(app):
    from pyzed.designer import commands

    action = commands.BY_ID["several_sizes"]
    assert action.checked(app)
    app.on_key("shift-f6")
    assert not app.several_sizes and not action.checked(app)
    sub = next(s for s in menus.MENUS["view"] if isinstance(s, menus.Sub) and s.id == "canvas")
    assert "several_sizes" in sub.entries


def test_the_frames_are_drawn_apart(app, monkeypatch):
    names = []
    render = components.render
    monkeypatch.setattr(surface._components, "render", lambda c, ctx: names.append((ctx.form_name, c.width)) or
                        render(c, ctx))
    app.view()
    fields = [(form, width) for form, width in names if width in (440, 230, 870)]
    assert fields == [("main", 440), ("main@0", 230), ("main@1", 870)]  # its anchors at work in each


# -- editing in any of them ------------------------------------------------------------------------------


def test_what_is_dragged_in_one_moves_in_all(app):
    press(app, NARROW, "send")
    assert state(app).hand == NARROW and app.form_size == (390, 400)
    assert app.rects["send"][0] == 270  # it follows the right side
    drag(app, -33, 32)
    assert app.rects["send"][:2] == (240, 100)  # it moves on the design's grid
    app.release()
    send = app.doc.form["send"]
    assert (send.x, send.y, send.parent) == (450, 100, None)
    assert form_layout.resolve(app.doc.form, (1030, 400))["send"][0] == 880
    app.undo()
    assert app.doc.form["send"].x == 480


def test_nothing_leaves_the_design(app):
    press(app, LARGE, "head")
    drag(app, 700, 0)
    app.release()
    assert app.doc.form["head"].x == 400  # the design has 600 pixels


def test_a_handle_stretches_it_as_much_in_all(app):
    press(app, NARROW, "field")
    app.release()
    app.press_handle("e")
    drag(app, -50, 0)
    app.release()
    assert app.doc.form["field"].width == 390
    assert app.rects["field"][2] == 180


def test_a_drop_inside_a_container_lands_where_it_is_let_go(app):
    box = app.doc.form["box"]
    press(app, LARGE, "send")
    assert app.rects["box"] == (20, 120, 990, 200)
    drag(app, -200, 90)
    where = app.rects["send"]
    assert app.drop_name == "box"
    app.release()
    send = app.doc.form["send"]
    assert send.parent == "box" and app.rects["send"] == where
    assert send.x + send.width <= box.width  # and in the design it is inside too


def test_a_new_control_goes_where_it_is_placed(app):
    app.tool = "button"
    over(app, NARROW, 100, 350)
    sizes.take(app, NARROW)
    app.press_empty()
    drag(app, 80, 40)
    app.release()
    placed = app.doc.primary
    assert placed.rect == (100, 350, 80, 40) and state(app).hand == NARROW


def test_a_control_out_of_a_panel_goes_to_the_size_under_the_pointer(app):
    app.press_tool("checkbox")
    app.window_moved(400, 400)
    app.window_moved(420, 400)
    over(app, LARGE, 300, 360)
    assert state(app).hand == LARGE
    app.window_release()
    assert app.doc.primary.type == "checkbox" and app.doc.primary.rect[:2] == (300, 360)


def test_a_band_selects_what_it_covers_in_its_size(app):
    frame = state(app).frame(LARGE)
    app.press_canvas(frame.x - 5, frame.y + 60)  # beside the large one
    assert state(app).hand == LARGE
    drag(app, 460, 30)
    app.release()
    assert app.doc.selection == ["field"]
    frame = state(app).frame(NARROW)
    app.press_canvas(frame.x + 395, frame.y + 60)
    drag(app, -30, 30)
    app.release()
    assert state(app).hand == NARROW and app.doc.selection == ["send"]


def test_only_the_one_in_hand_has_the_field_of_a_text(app, monkeypatch):
    wrapped = []
    wrap = app.text_editor.wrap
    monkeypatch.setattr(app.text_editor, "wrap", lambda c, *rest: wrapped.append(c.name) or wrap(c, *rest))
    press(app, NARROW, "head")
    app.release()
    app.open_control("head")
    assert app.text_editor.active
    app.text_editor.write("Hello")
    app.view()
    assert wrapped == ["head"] and app.doc.form["head"].props["text"] == "Hello"
    press(app, LARGE, "send")  # going on in another one ends it
    assert not app.text_editor.active


def test_a_pointer_passing_over_another_one_changes_nothing(app):
    press(app, NARROW, "send")
    app.release()
    over(app, LARGE, 10, 10)
    sizes.entered(app, LARGE)
    sizes.left(app, NARROW)
    assert state(app).hand == NARROW and not app.over_form
    sizes.entered(app, NARROW)
    sizes.left(app, LARGE)  # told late: the pointer is over the one in hand
    assert app.over_form


# -- the sizes themselves ----------------------------------------------------------------------------------


def test_dragging_a_side_gives_it_another_size(app, tmp_path):
    before = state(app).frames()
    over(app, NARROW, 390, 200)
    sizes.press_edge(app, NARROW, "e")
    drag(app, -90.4, 60)
    assert app.doc.form.sizes == [[300, 400], [1030, 400]]  # only its width
    assert [f.y for f in state(app).frames()] == [f.y for f in before]  # they stay in their rows
    app.release()
    app.doc.save()
    again = designer.load(tmp_path / "main.pzform")
    assert again.sizes == [[300, 400], [1030, 400]]
    app.undo()
    assert app.doc.form.sizes == []


def test_escape_gives_a_side_back(app):
    sizes.press_edge(app, LARGE, "se")
    drag(app, 100, 100)
    assert app.doc.form.sizes[LARGE] == [1130, 500]
    app.on_key("escape")
    assert app.doc.form.sizes == [] and app.drag is None


def test_the_design_has_its_sides_too(app):
    sizes.press_edge(app, None, "s")
    drag(app, 50, 80)
    assert (app.doc.form.width, app.doc.form.height) == (600, 480)
    assert state(app).listed() == [(390, 400), (1030, 400)]  # the others wait until it is let go
    app.release()
    assert state(app).listed() == [(390, 480), (1030, 480)]
    sizes.press_edge(app, None, "e")
    drag(app, 100, 0)
    assert app.rects["send"][0] == 580  # its controls follow
    app.release()


def test_the_menu_of_a_size(app):
    phone, tablet = (390, 844), (820, 1180)
    sizes.pick(app, NARROW, phone)
    assert app.doc.form.sizes[NARROW] == [390, 844]
    sizes.add(app, tablet)
    assert len(state(app).frames()) == 4 and app.doc.form.sizes[-1] == [820, 1180]
    app.press_title()
    state(app).menu = (2, 10, 10)
    app.view()
    app.on_key("escape")
    assert state(app).menu is None
    sizes.make_design(app, NARROW)
    form = app.doc.form
    assert (form.width, form.height) == phone and form.sizes[NARROW] == [600, 400]
    assert form["send"].x == 270  # it kept its distance to the right side
    app.undo()
    assert (form.width, app.doc.form.width) != phone and app.doc.form.width == 600
    sizes.take(app, 2)
    sizes.remove(app, 2)
    assert len(app.doc.form.sizes) == 2 and state(app).hand is None


def test_there_is_room_for_so_many(app):
    for _ in range(sizes.MOST + 3):
        sizes.add(app, (500, 500))
    assert len(state(app).listed()) == sizes.MOST
    app.view()


def test_the_fields_of_the_menu_join_into_a_step(app):
    steps = app.doc.history.steps
    for width in (400, 410, 420):
        sizes.resize(app, NARROW, (width, 400), group="size:0:0")
    assert app.doc.form.sizes[NARROW] == [420, 400] and app.doc.history.steps == steps + 1
    sizes.resize(app, NARROW, (5, 90000))
    assert app.doc.form.sizes[NARROW] == [120, 4320]


def test_files_with_odd_sizes_open():
    data = Form(name="main").to_dict()
    assert "sizes" not in data["form"]
    data["form"]["sizes"] = [[390, 844], [0, 5], "wide", [1, 2, 3], [True, 4], None, [10**9, 1], [500, 300]]
    assert Form.from_dict(data).sizes == [[390, 844], [500, 300]]
    data["form"]["sizes"] = 3
    assert Form.from_dict(data).sizes == []


def test_components_have_them_too(tmp_path):
    scene = new_component("rating").scene
    assert "sizes" not in scene.to_dict()["component"]
    scene.sizes = [[300, 100]]
    assert Scene.from_json(scene.to_json()).sizes == [[300, 100]]


# -- what does not fit ---------------------------------------------------------------------------------------


def test_what_does_not_fit_is_named(app):
    narrow = state(app).frame(NARROW)
    assert sizes.crowded(app.doc, narrow) == []
    add(app.doc.form, "label", "note", 420, 20, 100, 20)  # past the right side when it is narrow
    add(app.doc.form, "label", "total", 300, 20, 60, 20, anchor=("right", "top"))  # and over the heading
    app.doc.form["head"].props["text"] = "The heading of this form"
    app.doc.commit()
    assert sizes.crowded(app.doc, narrow) == ["head", "note", "total"]
    assert sizes.crowded(app.doc, state(app).frame(LARGE)) == []
    assert sizes.crowded(app.doc, state(app).frame(None)) == []
    app.view()
    app.doc.form["head"].props["text"] = "Hi"  # its box is under the total, but not its text
    app.doc.commit()
    assert sizes.crowded(app.doc, narrow) == ["note"]
    app.doc.form["head"].props["align"] = "center"
    app.doc.commit()
    assert sizes.crowded(app.doc, narrow) == ["head", "note", "total"]
    app.doc.form["head"].width = 420  # past the right side, but not its text
    app.doc.form["head"].props["align"] = "left"
    app.doc.commit()
    assert sizes.crowded(app.doc, narrow) == ["note"]
    app.doc.form["head"].width = 200
    app.doc.form["head"].props["align"] = "center"
    app.doc.form["note"].visible = False
    app.doc.commit()
    assert sizes.crowded(app.doc, narrow) == ["head", "total"]


# -- with the rest of the designer -----------------------------------------------------------------------------


def test_trying_the_form_and_going_back(app, monkeypatch):
    monkeypatch.setattr(app.trust, "allow", lambda then: True)
    several = app.canvas
    app.toggle_try()
    assert try_mode.active(app) and not app.several_sizes and app.canvas is not several
    app.view()
    app.on_key("escape")
    assert app.several_sizes and app.canvas is several
    app.toggle_try()
    app.toggle_sizes()  # from trying straight to the sizes
    assert not try_mode.active(app) and app.several_sizes


def test_a_component_in_several_sizes(tmp_path):
    app = Designer(new_component("card").save(tmp_path / "card.pzcomp"), language_servers=False)
    app.dialog = None
    app.toggle_sizes()
    assert component_view.is_component(app) and len(state(app).frames()) == 3
    app.view()


def test_every_document_has_its_own(app, tmp_path):
    first = app.doc
    app.open_path(designer.save(Form(name="other"), tmp_path / "other"))
    assert app.doc is not first and not app.several_sizes and sizes.shown(first)


def test_zoom_to_one_and_to_the_selection(app):
    sizes.closer(app, LARGE)
    view = app.canvas
    assert view.area[2] == 1030 and view.most == 1.0 and state(app).hand == LARGE
    assert surface.form_origin(app) == (state(app).frame(LARGE).x, state(app).frame(LARGE).y)
    app.doc.select("send")
    app.zoom_to_selection()
    assert view.area == (910, 70, 100, 30) and view.most == canvas.SELECTION_ZOOM
    app.zoom_to_fit()
    assert view.area is None and view.most == 1.0
