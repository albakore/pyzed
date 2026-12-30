"""Writing the texts of a form on the designer's canvas: the field drawn in the place of a text (``_core.text_edit``),
what a double click opens, the bar over it and its translations."""

import copy
import dataclasses
import json
import re
import sys
from pathlib import Path

import pytest

import pyzed as pz
from pyzed import _core, designer, i18n
from pyzed.designer import catalogs, components, dialogs, locale, panels, quick_bar, side_bar, surface, text_bar, text_edit
from pyzed.designer.app import Designer
from pyzed.designer.model import Form
from pyzed.designer.text_edit import LISTS, TEXTS, Spot, spots
from pyzed.theme import PYZED_DARK

SIZE = (1360, 850)
#: The modifier of the shortcuts.
CMD = "cmd" if sys.platform == "darwin" else "ctrl"
#: Each control shows at least one text of these, whatever its properties are at first.
WORDS = "Words"
#: The components as they come: other tests load examples whose components take the name of some of them.
BUILT_IN = dict(components._REGISTRY)


def add(form, type_, name, x, y, w, h, parent=None, **props):
    control = components.get(type_).create(name, x, y, w, h)
    control.parent = parent
    control.props.update(props)
    return form.add(control)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(i18n, "_catalogs", copy.deepcopy(i18n._catalogs))
    monkeypatch.setattr(components, "_REGISTRY", dict(BUILT_IN))
    form = Form(width=560, height=420, grid=10, title="Sign up")
    add(form, "heading", "head", 20, 20, 260, 36, text="Create your account")
    add(form, "label", "hint", 20, 60, 120, 22, text="It takes a minute")
    add(form, "input", "email", 20, 90, 240, 28, placeholder="you@example.com")
    add(form, "button", "go", 20, 130, 90, 30, text="Sign up")
    add(form, "tabs", "pages", 300, 20, 240, 34, tabs="General\nAdvanced\nAbout", selected="Advanced")
    add(form, "callout", "note", 300, 70, 240, 80)
    add(form, "table", "people", 300, 160, 240, 130, data="Name, Role\nAda, Engineer\nGrace, Admiral")
    add(form, "panel", "box", 20, 180, 240, 120)
    add(form, "button", "pay", 10, 40, 100, 28, parent="box", text="Pay now")
    app = Designer(designer.save(form, tmp_path / "main"), language_servers=False)
    app.window_size = SIZE
    return app


def record(app, script, size=SIZE):
    def steps():
        yield ("advance", 0.05)
        yield ("advance", 0.05)
        yield from script()

    _core.record(app, steps(), size=size, scale=1.0)


def at(app, name, dx=None, dy=None):
    """The point (dx, dy) of a control in the window (its middle by default): the canvas centers the form between
    the panels."""
    sizes = {dock: app.layout.sizes[dock] if app.layout.panels_in(dock, app) else 0.0 for dock in ("left", "right")}
    left = sizes["left"] + side_bar.width(app)
    form = app.doc.form
    fx, fy = surface.form_origin(app)
    tall = fy + form.height + surface.FRAME + 16
    ox = left + (SIZE[0] - left - sizes["right"] - form.width - 18) / 2 + fx
    oy = 100 + (SIZE[1] - 28 - 100 - tall) / 2 + fy
    x, y, w, h = app.rects[name] if name else (0, -18, form.width, 0)
    return ox + x + (w / 2 if dx is None else dx), oy + y + (h / 2 if dy is None else dy)


def click(point, times=1):
    yield ("move", *point)
    for _ in range(times):
        yield ("down", "left")
        yield ("up", "left")
    yield ("advance", 0.1)
    yield ("advance", 0.1)


def key(name, modifiers=""):
    yield ("key", name, modifiers) if modifiers else ("key", name)
    yield ("advance", 0.1)


def write(text):
    yield ("type", text)
    yield ("advance", 0.1)


def props(app, name):
    return app.doc.form[name].props


# -- the field in the place of the text ---------------------------------------------------------------


class Shown(pz.App):
    """One control of a form as the canvas draws it while a text of it is written."""

    def __init__(self, d, name):
        self.d, self.name = d, name

    def view(self):
        c = copy.copy(self.d.doc.form[self.name])
        c.props = {**c.props, **self.d.text_editor.marked(c)}
        ft = PYZED_DARK
        t = dataclasses.replace(ft, accent="#ff00ff")
        widget = components.render(c, components.RenderContext(ft, "form"))
        cover = dataclasses.replace(ft, surface="#00ff00")
        return pz.container(self.d.text_editor.wrap(c, widget, t, cover, c.rect), width=c.width, height=c.height)


def test_every_text_is_written_where_it_is_shown(app, monkeypatch):
    """The text of every control turns into a field in its place: nothing shows the marks around it, and the field
    is not under the control, which is where it goes when the control does not show it."""
    Image = pytest.importorskip("PIL.Image")
    monkeypatch.setattr(text_edit, "FILLED", frozenset())  # the selection is of a color of its own in all of them
    editor = app.text_editor
    for type_ in dict.fromkeys([*TEXTS, *LISTS]):
        size = components.get(type_).size
        c = add(app.doc.form, type_, f"one_{type_}", 0, 0, *size)
        for name in TEXTS.get(type_, ()):
            if not c.props.get(name) and type_ not in text_edit.FIELDS:
                c.props[name] = WORDS
        found = spots(c)
        assert found, type_
        for spot in found:
            assert editor.open(c.name, spot=spot)
            shown = Shown(app, c.name)
            images = []

            def script():
                size = yield ("size",)
                images.append(Image.frombytes("RGBA", size, (yield ("snap",))).convert("RGB"))

            record(shown, script, (int(size[0]) + 20, int(size[1]) + 20))
            colors = {color for _, color in images[0].getcolors(1 << 24)}
            if type_ == "markdown":  # its source goes over it, on the color of what is not in its place
                assert (0, 255, 0) in colors
                continue
            assert (0, 255, 0) not in colors, f"{type_}: {spot} is not in its place"
            assert [c for c in colors if c[0] > 70 and c[2] > 70 and c[1] < min(c[0], c[2]) - 30], f"{type_}: {spot}"
            editor.finish()


def test_the_selection_is_seen_on_a_button_of_the_accent(app):
    Image = pytest.importorskip("PIL.Image")
    editor = app.text_editor
    add(app.doc.form, "button", "go", 0, 0, 200, 40, text="Continue", variant="solid")
    editor.open("go")
    images = []

    class Button(Shown):
        def view(self):
            c = copy.copy(self.d.doc.form["go"])
            c.props = {**c.props, **editor.marked(c)}
            return editor.wrap(c, components.render(c, components.RenderContext(PYZED_DARK, "form")), PYZED_DARK,
                               PYZED_DARK, c.rect)

    def script():
        size = yield ("size",)
        images.append(Image.frombytes("RGBA", size, (yield ("snap",))).convert("RGB"))

    record(Button(app, "go"), script, (200, 40))
    counts = sorted(images[0].getcolors(1 << 24), reverse=True)
    (_, fill), (many, selection) = counts[:2]  # the button, and what is selected in it
    assert many > 300 and sum(selection) > sum(fill) + 90


def test_marks(app):
    editor = app.text_editor
    editor.open("pages", spot=Spot("tabs", 1))
    marked = editor.marked(app.doc.form["pages"])
    assert marked["tabs"] == f"General\n{text_edit.START}Advanced{text_edit.END}\nAbout"
    assert marked["selected"] == f"{text_edit.START}Advanced{text_edit.END}"  # the tab chosen stays chosen
    editor.open("email")
    assert editor.marked(app.doc.form["email"]) == {
        "text": "", "placeholder": f"{text_edit.START}you@example.com{text_edit.END}"}
    add(app.doc.form, "tree", "files", 0, 0, 200, 100, items="src/\n  main.py", expanded="")
    editor.open("files", spot=Spot("items", 1))
    assert "src" in editor.marked(app.doc.form["files"])["expanded"]  # the item written in is seen


# -- what a double click opens ------------------------------------------------------------------------


def test_double_click_writes_the_text_under_the_pointer(app):
    def script():
        editor = app.text_editor
        yield from click(at(app, "pages", 120), 2)
        assert (editor.edit.control, editor.edit.spot) == ("pages", Spot("tabs", 1))
        yield from write("More")
        yield from key("Enter")
        assert (props(app, "pages")["tabs"], props(app, "pages")["selected"]) == ("General\nMore\nAbout", "More")

        yield from click(at(app, "note", 100, 40), 2)
        assert editor.edit.spot == Spot("text")
        yield from click(at(app, "people", 170, 72), 2)  # ends the one before
        assert editor.edit.spot == Spot("data", 5)
        yield from write("Captain, retired")
        yield from click(at(app, "hint"))
        assert not editor.active and app.doc.selection == ["hint"]
        assert props(app, "people")["data"].endswith("Grace, Captain\\, retired")

        yield from click(at(app, None), 2)
        assert editor.edit.control is None and app.doc.selection == []
        yield from write("Welcome")
        yield from key("Enter")
        assert app.doc.form.title == "Welcome"

    record(app, script)


def test_keys(app):
    def script():
        editor = app.text_editor
        yield from click(at(app, "hint"), 2)
        yield from write("Hello")
        yield from key("b", CMD)
        yield from key("i", CMD)
        style = app.doc.form["hint"].style
        assert (style["weight"], style["italic"]) == ("bold", True) and editor.bold and editor.italic
        yield from key("z", CMD)  # in the text, not in the form
        assert props(app, "hint")["text"] == "It takes a minute" and app.doc.form["hint"].style
        yield from key("Escape")
        assert not editor.active and not app.doc.form["hint"].style and not app.doc.dirty
        assert app.doc.history.steps == 0

        yield from click(at(app, "hint"), 2)
        yield from write("One")
        yield from key("Tab")
        assert editor.edit.control == "email" and props(app, "hint")["text"] == "One"
        yield from key("Tab", "shift")
        assert editor.edit.control == "hint" and editor.edit.text == "One"
        yield from key("End")
        yield from key("Enter", "shift")
        yield from write("Two")
        yield from key("Enter")
        assert not editor.active and props(app, "hint")["text"] == "One\nTwo"
        yield from key("Enter", CMD)
        assert editor.active and editor.edit.control == "hint"
        yield from key("End")
        yield from key("Enter", "shift")
        yield from write("Three")
        assert app.doc.selection == ["hint"]  # the keys of the canvas do nothing meanwhile
        yield from key("Enter")
        assert props(app, "hint")["text"] == "One\nTwo\nThree"

    record(app, script)


def test_one_undo_step_for_each_text(app):
    editor = app.text_editor
    steps = app.doc.history.steps
    editor.open("go")
    for text in ("J", "Jo", "Join"):
        editor.write(text)
        editor.make_room(10, 0)
    editor.next()
    assert app.doc.history.steps == steps + 1
    editor.write("Everything")
    editor.finish()
    app.undo()
    app.undo()
    assert props(app, "go")["text"] == "Sign up" and app.doc.form["go"].width == 90


def test_what_has_no_text_opens_its_code(app):
    assert not app.text_editor.open("box", (100, 60))  # a box without a title: the double click is on nothing
    assert app.text_editor.open("box")  # Ctrl+Enter gives it one
    app.text_editor.cancel()
    app.doc.form["go"].locked = True
    assert not app.text_editor.open("go") and not app.text_editor.active
    add(app.doc.form, "slider", "volume", 0, 0, 100, 20)
    opened = []
    app.open_default_event = opened.append
    app.open_control("volume")
    assert opened == ["volume"]


def test_controls_of_a_project(app, monkeypatch):
    """The texts of a control that is not Pyzed's are looked for in what it draws."""
    def draw(c, ctx):
        return pz.column([pz.text(str(c.props["title"])), pz.text("Fixed")])

    monkeypatch.setattr(components, "_REGISTRY", dict(components._REGISTRY))
    components.register(components.Component(
        "tile", "Tile", "square", "Display", draw, (200, 60),
        (components.Prop("title", "text", "A tile"), components.Prop("caption", "text", "Hidden"),
         components.Prop("url", "text", "https://example.com"))))
    add(app.doc.form, "tile", "tile", 20, 320, 200, 60)
    assert spots(app.doc.form["tile"]) == [Spot("title"), Spot("caption")]
    opened = []
    app.open_default_event = opened.append

    def script():
        yield from click(at(app, "tile", 20, 50), 2)
        assert app.text_editor.edit.spot == Spot("title")  # the only one that is seen
        yield from write("Mine")
        yield from key("Enter")
        assert props(app, "tile")["title"] == "Mine" and not opened

    record(app, script)
    app.text_editor.open("tile", (5, 5))
    app.text_editor.pick("")  # it draws none
    assert opened == ["tile"] and not app.text_editor.active


# -- lists --------------------------------------------------------------------------------------------


def changed(type_, part, text, **values):
    return text_edit._with_part(values, LISTS[type_], part, text)


def test_texts_of_a_list():
    assert changed("radio", 1, "Two", options="A\n\nB", selected="B") == {"options": "A\n\nTwo", "selected": "Two"}
    assert changed("list_box", 0, "One", items=["A", "B"], selected="B") == {"items": ["One", "B"]}
    assert changed("table", 1, "Job, now", data="Name,  Role\nAda, x", sort_by="Role") == {
        "data": "Name,  Job\\, now\nAda, x", "sort_by": "Job, now"}
    assert text_edit._part("Name, Job\\, now", LISTS["table"], 1) == "Job, now"
    # The icon at the end of an entry is not a text, and a ":" in a name would start its value.
    assert len(text_edit._spans("Shipped, 14:30, On its way, truck", LISTS["timeline"])) == 3
    assert changed("description_list", 0, "Size: big", items="Size: 2 MB") == {"items": "Size big: 2 MB"}
    assert changed("description_list", 1, "a: b", items="Size: 2 MB") == {"items": "Size: a: b"}


def test_renaming_an_item_of_a_tree():
    items = "src/\n  app/\n    main.py\n  app2\nREADME"
    values = {"items": items, "selected": "src/app/main.py", "expanded": "src\nsrc/app\nsrc/app2"}
    assert changed("tree", 1, "lib", **values) == {
        "items": "src/\n  lib/\n    main.py\n  app2\nREADME", "selected": "src/lib/main.py",
        "expanded": "src\nsrc/lib\nsrc/app2"}
    assert text_edit._path(items.split("\n"), 4) == "README"


def test_commas_in_a_list():
    assert components._fields("Ada\\, Countess, 1815") == ["Ada, Countess", "1815"]


def test_an_item_keeps_its_name_until_it_has_another(app):
    editor = app.text_editor
    editor.open("pages", spot=Spot("tabs", 0))
    editor.write(" ")
    assert props(app, "pages")["tabs"].startswith("General\n")
    editor.write("Home")
    assert props(app, "pages")["tabs"].startswith("Home\n")


# -- the room of a text -------------------------------------------------------------------------------


def test_a_label_grows_with_its_text(app):
    editor = app.text_editor

    def script():
        yield from click(at(app, "hint"), 2)
        yield from write("A text that is much wider than it was")
        c = app.doc.form["hint"]
        assert c.width > 180 and c.height == 22 and c.x == 20
        yield from write(" and it goes on and on until it meets the edge of the form, where it has to wrap")
        assert c.x + c.width == app.doc.form.width and c.height > 30
        yield from write("")
        yield from key("a", CMD)
        yield from write("Short")
        assert c.rect == (20, 60, 120, 22)  # never smaller than it was
        yield from key("Enter")

    record(app, script)
    assert not editor.active


@pytest.mark.parametrize("align, direction, x", [
    ("left", "auto", 200), ("center", "auto", 180), ("right", "auto", 160), ("left", "rtl", 160)])
def test_it_grows_from_the_side_it_reads_from(app, align, direction, x):
    form = app.doc.form
    form.direction = direction
    c = form["head"]
    c.x, c.width, c.props["align"] = 200, 100, align
    app.text_editor.open("head")
    assert app.text_editor.make_room(39.4, 0) is None
    assert (form["head"].x, form["head"].width) == (x, 140)


def test_what_does_not_grow(app):
    editor = app.text_editor
    editor.open("pages", spot=Spot("tabs", 0))
    assert editor.make_room(50, 0) is _core.UNCHANGED
    add(app.doc.form, "column", "column", 20, 310, 200, 100, align="stretch")
    add(app.doc.form, "button", "wide", 0, 0, 60, 30, parent="column", text="Wide")
    assert app.rects["wide"][2] > 150
    editor.open("wide")
    assert editor.make_room(50, 0) is _core.UNCHANGED  # what holds it decides its width


# -- translations -------------------------------------------------------------------------------------


@pytest.fixture
def files(tmp_path):
    """A form's translations, one file nested and the other not."""
    folder = tmp_path / "locales"
    folder.mkdir()
    (folder / "en.json").write_text('{\n    "login": {"title": "Welcome", "n": {"one": "1", "other": "{n}"}}\n}\n')
    (folder / "es.json").write_text('{\n  "login.title": "Hola"\n}\n', encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text("")
    return tmp_path / "views" / "main.pzform"


def test_files_of_translations(files):
    folder = files.parent.parent / "locales"
    assert catalogs.folders(files) == [folder] and catalogs.folders(None) == []
    assert catalogs.find(files, "login.title", "es-AR") == (folder / "es.json", "es")
    assert catalogs.find(files, "login.title", "fr") == (folder / "fr.json", "fr")  # it gets one of its own
    assert catalogs.find(files, "login.none", "es") is None and catalogs.find(files, "login.n", "en") is None
    catalogs.put(folder / "en.json", "login.title", "Good morning")
    text = (folder / "en.json").read_text()
    assert json.loads(text)["login"]["title"] == "Good morning" and text.startswith('{\n    "login"')
    catalogs.put(folder / "fr.json", "login.title", "Bonjour à tous")
    assert (folder / "fr.json").read_text(encoding="utf-8") == '{\n  "login.title": "Bonjour à tous"\n}\n'
    assert catalogs.languages(files) == ["en", "es", "fr"]
    assert catalogs.free_key(files, "login.title") == "login.title_2" and catalogs.free_key(files, "x") == "x"
    assert [f.name for f in catalogs.add(files, "x", "New", "es")] == ["es.json", "en.json", "fr.json"]
    assert catalogs.text(folder / "en.json", "x") == "New"


def test_names_of_languages():
    assert (catalogs.language_name("es-AR"), catalogs.language_name("de"), catalogs.language_name("tlh")) == (
        "Español (AR)", "Deutsch", "tlh")


def test_translating_a_text(app, monkeypatch):
    monkeypatch.setattr(i18n, "_language", "en")
    editor = app.text_editor
    folder = Path(app.doc.path).parent / "locales"
    editor.open("go")
    editor.write("Join")
    editor.make_translatable()
    name = f"{app.doc.form.name}.go".lower()
    assert props(app, "go")["text"] == f"@{name}" and editor.key == name and editor.edit.text == "Join"
    editor.write("Join us")
    assert props(app, "go")["text"] == f"@{name}"  # the form has the key, the file its text
    assert json.loads((folder / "en.json").read_text()) == {name: "Join"}
    editor.finish()
    assert json.loads((folder / "en.json").read_text()) == {name: "Join us"}

    editor.open("go")
    editor.choose_language()
    assert app.dialog == "add_language" and not editor.active
    app.set_picker_query("esp")
    assert dialogs.add_language(app, app.theme_obj) is not None
    editor.translate_to("es")
    assert app.dialog is None and app.preview_language == "es" and editor.edit.text == "Join us"
    editor.write("Únete")
    editor.cancel()
    assert not (folder / "es.json").exists() and i18n.t(name, language="es") == "Join us"
    editor.open("go")
    editor.write("Únete")
    editor.finish()
    assert catalogs.text(folder / "es.json", name) == "Únete"

    app.preview_language = None
    editor.open("go")
    editor.stop_translating()
    assert props(app, "go")["text"] == "Join us" and editor.key is None


def test_a_text_needs_a_saved_form_to_be_translated(app):
    app.text_editor.open("go")
    app.doc.path = None
    app.text_editor.make_translatable()
    assert props(app, "go")["text"] == "Sign up" and app.text_editor.active


def test_an_at_sign_is_just_a_text(app):
    editor = app.text_editor
    i18n.add("en", {"known": "Known"})
    editor.open("go")
    editor.write("@home")
    assert props(app, "go")["text"] == "@@home" and text_edit.key_of("@@home") is None
    editor.write("@known")
    assert props(app, "go")["text"] == "@known"


# -- the bar ------------------------------------------------------------------------------------------


def test_the_bar_of_a_text(app):
    t = app.theme_obj
    assert quick_bar.quick_bar(app, app.rects, t) is None  # nothing is selected
    app.text_editor.open("note", (10, 10))
    assert text_bar.text_bar(app, app.rects, t) is None  # it is being looked for
    app.text_editor.pick("1")
    bar = quick_bar.quick_bar(app, app.rects, t)
    assert bar is not None and bar.area == app.rects["note"]
    app.text_editor.open(None)
    assert quick_bar.quick_bar(app, app.rects, t).area[1] < 0  # over the title bar
    app.prefs.quick_bar = False
    assert quick_bar.quick_bar(app, app.rects, t) is None


def test_font_sizes(app):
    form = app.doc.form
    heading, label = form["head"], form["hint"]
    assert text_bar.size_of(heading) > text_bar.size_of(label)
    heading.props["level"] = 3
    assert text_bar.size_of(heading) < 26
    label.style["size"] = 20
    assert text_bar.size_of(label) == 20
    editor = app.text_editor
    editor.open("head")
    assert editor.bold  # a heading is
    editor.toggle_bold()
    assert app.doc.form["head"].style["weight"] == "normal"
    editor.toggle_bold()
    assert "weight" not in app.doc.form["head"].style


def test_every_text_of_the_bar_is_translated():
    source = "".join(Path(module.__file__).read_text(encoding="utf-8") for module in (text_bar, text_edit))
    texts = set(re.findall(r'tr\("([^"]+)"', source))
    texts |= set(re.findall(r'_tool\(d, "[^"]+", [^"]+, "([^"]+)"', source))
    texts |= {tip for _side, _icon, tip in text_bar.ALIGN} | {*text_bar.FONTS.values()}
    assert len(texts) > 15 and sorted(text for text in texts if text not in locale._ES) == []


def test_a_text_with_lines_has_room_in_the_panel(app):
    prop = components.spec("label").prop("text")
    assert not panels._has_lines(prop, "One line") and panels._has_lines(prop, "One\nTwo")
    revision = app.doc.revision
    app.text_editor.open("hint")
    app.text_editor.write("One\nTwo")
    assert app.doc.revision > revision  # the panel's text area shows it


def test_added_texts_are_drawn_again():
    """What a component drew with the translations there were is not kept when one changes."""
    before = i18n._version
    i18n.add("en", {"test.version": "x"})
    assert i18n._version == before + 1
