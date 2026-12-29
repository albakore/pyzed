"""The components used with the keyboard and the pointer, in a real window drawn off-screen."""

from __future__ import annotations

import datetime as dt
import sys

import pytest

import pyzed as pz
from pyzed import _core, ui

#: What selects a whole field: Cmd+A on macOS, Ctrl+A elsewhere.
SELECT_ALL = "cmd-a" if sys.platform == "darwin" else "ctrl-a"


class Screen(pz.App):
    """An app whose view is ``make(app)``: its attributes are the state and ``log`` what happened."""

    def __init__(self, make, **state):
        self.make = make
        self.log = []
        self.errors = []
        vars(self).update(state)

    def view(self):
        try:
            content = self.make(self)
        except Exception as error:
            self.errors.append(error)
            return pz.text("error")
        return pz.container(content, padding=10, width="fill", height="fill", align_x="start", align_y="start")

    def keep(self, name):
        """A handler that stores what it gets in ``name``."""
        return lambda value: setattr(self, name, value)

    def note(self, *what):
        return lambda *args: self.log.append((*what, *args) if len(what) + len(args) > 1 else (*what, *args)[0])


def use(app, *steps, size=(420, 360)):
    """Runs ``steps``: a string is a key (``"down"``, ``"shift-tab"``), a tuple a recorder command,
    ``(x, y)`` a click and a function a look at the app at that moment."""
    seen = []

    def script():
        for step in steps:
            if callable(step):
                seen.append(step(app))
            elif isinstance(step, str):
                mods, _, key = step.rpartition("-")
                yield ("key", key, *([mods] if mods else []))
            elif isinstance(step[0], (int, float)):
                yield ("move", *step)
                yield ("down", "left")
                yield ("up", "left")
            else:
                yield step
            yield ("advance", 0.02)  # a frame, as on the screen

    _core.record(app, script(), size=size, scale=1.0)
    if app.errors:
        raise app.errors[0]
    return seen


def value_to(app, name):
    """A handler for the ``change`` event of a component: stores its value in ``name``."""
    return lambda event: setattr(app, name, event.value)


def buttons(app, *names):
    return [pz.button(name, app.note(name)) for name in names]


# --- Focus --------------------------------------------------------------------------------------


def test_buttons_take_the_focus_and_run_with_enter_and_space():
    app = Screen(lambda a: pz.row(buttons(a, "one", "two", "three")))
    use(app, "tab", "enter", "tab", "space", "shift-tab", "enter")
    assert app.log == ["one", "two", "one"]


def test_a_button_can_stay_out_of_the_tab_order():
    app = Screen(lambda a: pz.row([pz.button("x", a.note("x"), focusable=False), *buttons(a, "ok")]))
    use(app, "tab", "enter")
    assert app.log == ["ok"]


def test_a_disabled_button_and_a_read_only_field_are_skipped_by_tab():
    app = Screen(lambda a: pz.column([
        pz.button("off", None), pz.text_input("fixed"), ui.input("", None, disabled=True), *buttons(a, "ok")]))
    use(app, "tab", "enter")
    assert app.log == ["ok"]


def test_a_focus_group_is_one_tab_stop_that_the_arrows_move_through():
    app = Screen(lambda a: pz.row([
        pz.focus_group(pz.row(buttons(a, "a", "b", "c")), axis="horizontal", current=1), *buttons(a, "after")]))
    use(app, "tab", "enter", "right", "enter", "home", "enter", "end", "enter", "tab", "enter", "shift-tab", "enter")
    # it is entered on the current one, going back too
    assert app.log == ["b", "c", "a", "c", "after", "b"]


def test_only_tabs_to_fields_when_the_app_asks_for_it():
    app = Screen(lambda a: pz.column([*buttons(a, "skip"), ui.input(a.text, a.keep("text"))]), text="")
    app.tab_focus = "fields"
    use(app, "tab", ("type", "hi"))
    assert app.text == "hi" and app.log == []


def test_autofocus_gives_the_focus_to_the_field_that_appears():
    app = Screen(lambda a: pz.autofocus(ui.input(a.text, a.keep("text"))) if a.open else pz.button("open", lambda: (
        setattr(a, "open", True))), text="", open=False)
    use(app, "tab", "enter", ("type", "abc"))
    assert app.text == "abc"


# --- Layers, dialogs and menus ------------------------------------------------------------------


def dialog_app(on_close):
    def view(a):
        page = pz.row([*buttons(a, "page"), pz.button("open", lambda: setattr(a, "open", True))])
        dialog = ui.modal(pz.row(buttons(a, "yes", "no")), title="Sure?", on_close=lambda: on_close(a))
        return ui.dialog_layer(page, dialog if a.open else None)

    return Screen(view, open=False)


def test_a_dialog_keeps_the_focus_inside():
    app = dialog_app(on_close=lambda a: a.log.append("close"))
    use(app, "tab", "tab", "enter", *["tab", "enter"] * 6)
    assert app.log.count("yes") == app.log.count("no") == app.log.count("close") == 2  # Tab goes round in it


def test_escape_closes_a_dialog_and_gives_the_focus_back():
    app = dialog_app(on_close=lambda a: setattr(a, "open", False))
    looks = use(app, "tab", "tab", "enter", "escape", lambda a: a.open, "enter", lambda a: a.open)
    assert looks == [False, True]


def menu_app():
    def view(a):
        items = [ui.MenuItem("Copy", a.note("copy")), ui.MenuItem("Cut", None, disabled=True), ui.SEPARATOR,
                 ui.MenuItem("Paste", a.note("paste")),
                 ui.MenuItem("Rename", a.note("rename"))]
        opened = ui.menu(items) if a.open else None
        return ui.popover(pz.button("menu", lambda: setattr(a, "open", True)), opened,
                          on_dismiss=lambda: setattr(a, "open", False))

    return Screen(view, open=False)


def test_a_menu_moves_with_the_arrows_and_the_first_letters():
    app = menu_app()
    use(app, "tab", "enter", "down", "down", "enter")
    assert app.log == ["paste"]  # the disabled item was skipped
    app = menu_app()
    use(app, "tab", "enter", "r", "enter")
    assert app.log == ["rename"]
    app = menu_app()
    assert use(app, "tab", "enter", lambda a: a.open, "escape", lambda a: a.open) == [True, False]


def test_the_keys_of_a_popup_are_those_its_content_does_not_use():
    def view(a):
        content = pz.column([ui.input(a.text, a.keep("text")), *buttons(a, "ok")])
        return pz.popup(pz.button("open"), content, on_dismiss=a.note("closed"), modal=True,
                        keys={"left": a.note("left"), "right": a.note("right")})

    app = Screen(view, text="")
    use(app, ("type", "ab"), "left", ("type", "x"), "tab", "right", "escape")
    assert app.text == "axb"  # the field has the focus and uses ← to move its caret
    assert app.log == ["right", "closed"]


def test_the_menu_bar_moves_between_its_menus():
    def view(a):
        menus = [ui.Menu("File", [ui.MenuItem("Open", a.note("open"))]),
                 ui.Menu("Edit", [ui.MenuItem("Undo", a.note("undo")), ui.MenuItem("Redo", a.note("redo"))])]
        return ui.window_frame(pz.text("page"), menus=menus, menu_button=False, style="windows")

    app = Screen(view)
    use(app, "tab", "enter", "right", "down", "down", "enter")
    assert app.log == ["redo"]


# --- Fields -------------------------------------------------------------------------------------


def test_a_number_field_steps_with_the_arrows_and_keeps_what_is_being_typed():
    app = Screen(lambda a: ui.number_field(a.n, a.keep("n"), min=0, max=100), n=5)
    use(app, "tab", "up", "up", "down")
    assert app.n == 6
    use(app, "tab", SELECT_ALL, ("type", "250"), "enter")
    assert app.n == 100


def test_a_number_can_be_typed_with_decimals():
    app = Screen(lambda a: ui.number_field(a.n, a.keep("n"), step=0.1), n=7.0)
    seen = use(app, "tab", SELECT_ALL, ("type", "2."), lambda a: a.n, ("type", "5"))
    assert seen == [2.0] and app.n == 2.5  # "2." stays as it was typed instead of turning into "2"


@pytest.mark.parametrize("make, keys, expected", [
    (lambda a: ui.slider(a.v, a.keep("v"), min=0, max=10, step=1), ["right", "right", "left"], 6),
    (lambda a: ui.slider(a.v, a.keep("v"), min=0, max=10, step=1), ["end"], 10),
    (lambda a: ui.rating(a.v, a.keep("v")), ["left"], 4),
    (lambda a: ui.segmented([(4, "four"), (5, "five"), (6, "six")], a.v, a.keep("v")), ["right"], 6),
    (lambda a: ui.radio_group([(4, "four"), (5, "five"), (6, "six")], a.v, a.keep("v")), ["up"], 4),
    (lambda a: ui.audio.Knob(value=a.v, min=0, max=10, on_change=value_to(a, "v")), ["home"], 0),
])
def test_controls_change_with_the_keys(make, keys, expected):
    app = Screen(make, v=5)
    use(app, "tab", *keys)
    assert app.v == pytest.approx(expected)


def test_a_range_slider_moves_each_end():
    app = Screen(lambda a: ui.range_slider(a.v, a.keep("v"), min=0, max=10, step=1), v=(2, 8))
    use(app, "tab", "right", "tab", "left", "left")
    assert app.v == (3, 6)


def test_checkbox_and_switch_flip_with_space():
    app = Screen(lambda a: pz.column([ui.checkbox(a.a, a.keep("a"), label="A"), ui.switch(a.b, a.keep("b"), label="B")]),
                 a=False, b=True)
    use(app, "tab", "space", "tab", "space")
    assert (app.a, app.b) == (True, False)


def test_tags_are_added_with_enter_and_the_last_one_removed_with_backspace():
    app = Screen(lambda a: ui.tag_input(a.tags, a.keep("tags")), tags=["one"])
    use(app, "tab", ("type", "two"), "enter", ("type", "three"), "enter", "backspace")
    assert app.tags == ["one", "two"]


# --- Lists --------------------------------------------------------------------------------------


NODES = [ui.TreeNode("docs", children=[ui.TreeNode("guide.md", id="docs/guide.md")], id="docs"),
         ui.TreeNode("readme.md", id="readme.md"), ui.TreeNode("setup.py", id="setup.py")]


def tree_app():
    def toggle(a, folder):
        a.expanded = a.expanded ^ {folder}

    return Screen(lambda a: pz.scrollable(ui.tree(NODES, expanded=a.expanded, selected=a.file, on_select=a.keep("file"),
                                                  on_toggle=lambda i: toggle(a, i), on_open=a.note("open"))),
                  expanded=set(), file=None)


def test_a_tree_is_walked_with_the_keyboard():
    app = tree_app()
    seen = use(app, "tab", "home", "right", lambda a: set(a.expanded), "right", "enter", lambda a: a.file,
               "left", "left", lambda a: set(a.expanded), "end", "enter", lambda a: a.file, "enter")
    assert seen == [{"docs"}, "docs/guide.md", set(), "setup.py"]
    assert app.log == ["setup.py"] or app.log == [("open", "setup.py")]
    app = tree_app()
    use(app, "tab", "r", "enter")
    assert app.file == "readme.md"  # typing jumps to a name


def test_a_table_sorts_and_presses_rows_with_the_keyboard():
    rows = [{"name": n} for n in ("a", "b", "c")]
    app = Screen(lambda a: ui.table(["name"], rows, on_sort=a.note("sort"), on_row_press=a.note("row")))
    use(app, "tab", "enter", "tab", "down", "enter")
    assert app.log == [("sort", "name"), ("row", rows[1])]


def test_a_picker_moves_its_selection_from_the_search_box():
    items = [(ui.PaletteItem(str(i), f"item {i}"), ()) for i in range(200)]
    app = Screen(lambda a: ui.picker("", a.note("query"), items, selected=a.at, on_move=a.keep("at")), at=0)
    assert use(app, "tab", "down", "down", "up", lambda a: a.at, "pagedown", lambda a: a.at > 5, size=(620, 420)) == [1, True]


def test_a_virtual_list_shows_the_row_to_reveal():
    built = []

    def row(item):
        built.append(item)
        return pz.text(str(item))

    app = Screen(lambda a: pz.column([pz.button("go", lambda: setattr(a, "at", 700)),
                                      ui.virtual_list(range(1000), row, item_height=20, height=200, reveal=a.at)]), at=0)
    use(app, ("snap",), lambda a: built.clear(), "tab", "enter", ("snap",))
    assert 700 in built and len(set(built)) < 60


def test_pages_and_steps_are_one_tab_stop():
    app = Screen(lambda a: pz.column([
        ui.pagination(a.page, 9, a.keep("page")), ui.stepper(["a", "b", "c"], 1, a.note("step"), linear=False)]), page=4)
    use(app, "tab", "end", "enter", "enter", "tab", "right", "enter")
    assert app.page == 6 and app.log == [("step", 2)]


def test_the_wheel_moves_a_tab_bar_sideways():
    tabs = [ui.Tab(str(i), f"a long tab name {i}") for i in range(20)]
    app = Screen(lambda a: ui.tab_bar(tabs, "0", on_select=a.keep("active")), active=None)
    use(app, (30, 25), lambda a: a.log.append(a.active), ("scroll", 0, -400), (60, 25))
    assert app.log == ["0"] and int(app.active) > 1


# --- Dates, colors, icons and files ---------------------------------------------------------------


def test_a_calendar_is_one_tab_stop_that_the_arrows_move_through():
    app = Screen(lambda a: pz.column([ui.Calendar(a.day, on_change=value_to(a, "day"), key="c"), *buttons(a, "ok")]),
                 day=dt.date(2026, 3, 10))
    use(app, "tab", "right", "down", "enter")
    assert app.day == dt.date(2026, 3, 18)


def test_a_date_field_opens_with_the_arrow_and_gives_the_focus_to_the_calendar():
    app = Screen(lambda a: ui.DatePicker(a.day, on_change=value_to(a, "day")), day=dt.date(2026, 3, 10))
    use(app, "tab", "alt-down", "right", "enter")
    assert app.day == dt.date(2026, 3, 11)


def test_the_time_columns_move_with_the_arrows():
    app = Screen(lambda a: ui.TimePicker(a.at, on_change=value_to(a, "at")), at=dt.time(9, 30))
    use(app, "tab", "alt-down", "down", "enter")
    assert app.at in (dt.time(10, 30), "10:30")


def test_the_color_picker_moves_its_markers_with_the_arrows():
    app = Screen(lambda a: ui.ColorPicker(a.color, on_change=value_to(a, "color")), color="#ff0000")
    seen = use(app, "tab", "tab", "left", "shift-left", lambda a: a.color, "tab", "right", lambda a: a.color, "tab",
               "end", "shift-left", size=(320, 480))
    assert seen[0] == "#ff1c1c"  # eleven steps less saturated
    assert seen[1] != seen[0] and app.color.startswith(seen[1]) and app.color.endswith("e6")


def test_the_icon_grid_moves_and_picks():
    names = ["house", "star", "heart", "bell", "cloud"]
    app = Screen(lambda a: ui.icon_grid(names, columns=3, cursor=a.at, on_move=a.keep("at"), on_pick=a.note()), at=None)
    use(app, "tab", "right", "right", "down", "left", "enter")
    assert app.log == ["bell"]


def test_the_drop_zone_opens_its_dialog_and_removes_files(monkeypatch):
    opened = []
    monkeypatch.setattr(ui.DropZone, "open_dialog", lambda self: opened.append(True))
    app = Screen(lambda a: ui.DropZone(files=a.files, on_files=value_to(a, "files")), files=["/a.txt", "/b.txt"])
    use(app, "tab", "enter", "delete")
    assert opened == [True] and list(app.files) == ["/a.txt"]


def test_a_step_sequencer_writes_with_space():
    app = Screen(lambda a: ui.audio.StepSequencer(a.steps, on_change=value_to(a, "steps")), steps=[[False] * 8, [False] * 8])
    use(app, "tab", "right", "right", "down", "space")  # the first arrow shows the cursor
    assert app.steps[1][1] and sum(map(bool, app.steps[0] + app.steps[1])) == 1
