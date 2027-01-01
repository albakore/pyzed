"""Tests for performance: fast defaults, virtualized columns, lists and tables, and memoized subtrees."""

import gc
import sys
from dataclasses import dataclass

import pytest

import pyzed as pz
from pyzed import _core, app as app_module, i18n, theme, ui


# -- fast defaults ----------------------------------------------------------------------


def test_import_leaves_heavy_modules_for_later():
    import subprocess
    import sys

    code = (
        "import sys, pyzed;"
        "heavy = ['asyncio', 'importlib.metadata', 'pyzed.designer', 'pyzed.reference', 'pyzed.game'];"
        "print([m for m in heavy if m in sys.modules])"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "[]"


def test_lazy_names_still_work():
    import pyzed.dock

    from pyzed import Dock, __version__

    assert Dock is pz.Dock is pyzed.dock.Dock
    assert pz.is_pressed is pz.game.is_pressed
    assert pz.designer.__name__ == "pyzed.designer"
    assert isinstance(__version__, str) and __version__
    assert {"designer", "Dock", "__version__"} <= set(dir(pz))
    with pytest.raises(AttributeError):
        pz.not_a_thing  # noqa: B018


def test_children_accept_any_iterable_and_skip_none_and_false():
    t = pz.text("a")
    nested = pz.column([t, None, False, (t, [t]), (x for x in [t]), "b", 3])
    assert repr(nested) == "<Widget column [6]>"


def test_button_colors_are_cached_per_theme_and_copied():
    from pyzed.ui import base

    first = base._button_colors(theme.ONE_DARK, "accent", None, False)
    first["bg"] = "#000000"  # callers change their copy
    again = base._button_colors(theme.ONE_DARK, "accent", None, False)
    assert again["bg"] != "#000000"
    assert base._button_colors(theme.ONE_LIGHT, "accent", None, False) == base._mix_button_colors(
        theme.ONE_LIGHT, "accent", None, False
    )


def test_plain_buttons_share_their_inside_per_theme():
    from pyzed.ui import base

    base._SHARED.clear()
    ui.button("Open", "a", theme=theme.ONE_DARK)
    ui.button("Open", "b", theme=theme.ONE_DARK, variant="ghost")
    ui.button("Open", "c", theme=theme.ONE_LIGHT)
    ui.button(pz.text("Open"), "d", theme=theme.ONE_DARK)  # widget content: built every time
    ui.button("Save", "e", theme=theme.ONE_DARK, loading=True)  # spinner: built every time
    insides = [key for key in base._SHARED if key[1] == "button_inner"]
    assert len(insides) == 2


def test_button_style_overrides_the_cached_defaults():
    from pyzed.ui import base

    kwargs = base._button_kwargs(theme.ONE_DARK, "filled", None, False, "md", False)
    before = dict(kwargs)
    ui.button("Open", "a", theme=theme.ONE_DARK, radius=12, border_color=None, padding=2)
    ui.icon_button("search", "s", theme=theme.ONE_DARK, tooltip="Search", keys="ctrl-f")
    assert kwargs == before  # the shared defaults are copied, not changed


def test_shared_widgets_follow_the_theme_and_key_style(monkeypatch):
    from pyzed.ui import base

    assert ui.kbd("ctrl-s", theme=theme.ONE_DARK) is ui.kbd("ctrl-s", theme=theme.ONE_DARK)
    assert ui.kbd("ctrl-s", theme=theme.ONE_DARK) is not ui.kbd("ctrl-s", theme=theme.ONE_LIGHT)
    words = ui.kbd("ctrl-s", theme=theme.ONE_DARK)
    monkeypatch.setattr(base, "KEY_STYLE", "symbols")
    assert ui.kbd("ctrl-s", theme=theme.ONE_DARK) is not words


def test_async_drain_handles_every_kind_of_result():
    from pyzed import _async

    async def coro():
        return 2

    async def agen():
        yield 3

    def gen():
        yield 4

    out = []
    for value in (1, coro(), agen(), gen(), None):
        _async.drain(value, out.append)
    assert out == [1, 2, 3, 4]


# -- virtual columns ------------------------------------------------------------------


def test_virtual_column_is_a_widget():
    column = pz.virtual_column(1_000_000, lambda i: pz.text(str(i)), item_height=24)
    assert repr(column) == "<Widget virtual_column [1000000]>"


def test_virtual_column_validates_its_arguments():
    with pytest.raises(TypeError):
        pz.virtual_column(10, "not a function", item_height=24)
    with pytest.raises(ValueError):
        pz.virtual_column(10, lambda i: None, item_height=0)


def test_only_visible_rows_are_built(tmp_path):
    built = []

    class Big(pz.App):
        def view(self):
            def row(i):
                built.append(i)
                return pz.text(f"Row {i}")

            return pz.scrollable(pz.virtual_column(100_000, row, item_height=20), height="fill")

    pz.screenshot(Big, tmp_path / "big.png", size=(300, 200))
    assert built and max(built) < 100


def test_rows_follow_the_scroll_position(tmp_path):
    built = []

    class Scrolled(pz.App):
        def on_start(self):
            return pz.Command.scroll_to("list", 0, 20 * 50_000)

        def view(self):
            def row(i):
                built.append(i)
                return pz.text(f"Row {i}")

            return pz.scrollable(pz.virtual_column(100_000, row, item_height=20), id="list", height="fill")

    pz.screenshot(Scrolled, tmp_path / "scrolled.png", size=(300, 200))
    assert any(50_000 <= i < 50_020 for i in built)


def test_a_failing_row_shows_the_error(tmp_path, capsys):
    class Broken(pz.App):
        def view(self):
            return pz.scrollable(pz.virtual_column(5, lambda i: 1 / 0, item_height=20))

    pz.screenshot(Broken, tmp_path / "broken.png", size=(200, 100))
    assert "ZeroDivisionError" in capsys.readouterr().err


def test_virtual_list_and_table_take_any_iterable(tmp_path):
    items = [f"file {i}.py" for i in range(50_000)]
    rendered = []

    class Lists(pz.App):
        def view(self):
            def render(name):
                rendered.append(name)
                return ui.list_item(name, icon="file")

            return pz.row([
                ui.virtual_list(items, render),
                ui.table(["n"], ({"n": i} for i in range(50_000)), height="fill", striped=True),
            ])

    assert isinstance(ui.virtual_list(items, ui.list_item), pz.Widget)
    pz.screenshot(Lists, tmp_path / "lists.png", size=(500, 300))
    assert 0 < len(rendered) < 200


# -- memo ---------------------------------------------------------------------------


def test_memo_reuses_the_subtree_while_arguments_are_equal():
    calls = []

    @pz.memo
    def sidebar(files, selected=None):
        calls.append(1)
        return pz.column([pz.text(f) for f in files])

    first = sidebar(["a", "b"], selected="a")
    assert sidebar(["a", "b"], selected="a") is first  # lists compare by value
    assert sidebar(["a", "c"], selected="a") is not first
    assert sidebar(["a", "b"], selected="b") is not first
    assert len(calls) == 3
    sidebar.cache_clear()
    sidebar(["a", "b"], selected="a")
    assert len(calls) == 4


def test_memo_compares_other_objects_by_identity():
    class Doc:
        def __init__(self):
            self.lines = []

    @pz.memo
    def lines(doc):
        return len(doc.lines)

    doc = Doc()
    assert lines(doc) == 0
    doc.lines.append("x")
    assert lines(doc) == 0  # mutated in place: still cached
    assert lines(Doc()) == 0 and lines(doc) == 0


def test_memo_hashes_frozen_dataclasses_by_value():
    @dataclass(frozen=True)
    class Item:
        name: str

    calls = []

    @pz.memo
    def label(item):
        calls.append(item)
        return item.name

    label(Item("a"))
    label(Item("a"))
    assert len(calls) == 1


def test_memo_rebuilds_when_the_theme_or_language_changes():
    calls = []

    @pz.memo
    def panel():
        calls.append(1)
        return pz.text("panel")

    before_theme, before_language = theme.current(), i18n.language()
    try:
        panel()
        panel()
        theme.use(pz.themes.ONE_LIGHT if before_theme is not pz.themes.ONE_LIGHT else pz.themes.ONE_DARK)
        panel()
        i18n.set_language("es" if before_language != "es" else "en")
        panel()
    finally:
        theme.use(before_theme)
        i18n.set_language(before_language)
    assert len(calls) == 3


def test_memo_arguments_that_hold_themselves_say_so():
    endless: list = []
    endless.append(endless)

    @pz.memo
    def draw(rows):
        return pz.text("x")

    with pytest.raises(ValueError, match="nested too deep"):
        draw(endless)
    assert draw([{1, 2}, {"a": [1]}]) is draw([{2, 1}, {"a": [1]}])
    assert draw([1]) is not draw((1,))


def test_memo_keeps_the_last_maxsize_results():
    calls = []

    @pz.memo(maxsize=2)
    def row(i):
        calls.append(i)
        return i

    for i in (1, 2, 1, 3, 1, 2):
        row(i)
    assert calls == [1, 2, 3, 2]
    with pytest.raises(ValueError):
        pz.memo(maxsize=0)(lambda: None)


def test_clear_memos_and_stats():
    @pz.memo
    def value(x):
        return object()

    first = value(1)
    stats = pz.memo_stats()
    assert value(1) is first
    assert pz.memo_stats()["hits"] == stats["hits"] + 1
    pz.clear_memos()
    assert value(1) is not first
    assert pz.memo_stats()["misses"] == stats["misses"] + 1


# -- the event loop ---------------------------------------------------------------------


def play(app, plan, size=(420, 260)):
    """Plays the commands that ``plan()`` yields against ``app``, off-screen."""
    _core.record(app, plan(), size=size, scale=1.0, renderer="cpu")


def place(probe, kind, text=None):
    """The center of the first widget of ``kind`` (that reads ``text``) in a probe."""
    x, y, w, h = next(p[2:] for p in probe if p[0] == kind and text in (None, p[1]))
    return x + w / 2, y + h / 2


class Notes(pz.App):
    """A field over a long list, with a toast and a dialog that come and go over them."""

    def __init__(self):
        self.text = ""
        self.toast = self.dialog = False

    def view(self):
        page = pz.column([
            ui.input(self.text, lambda v: setattr(self, "text", v)),
            pz.scrollable(pz.column([pz.text(f"Row {i}") for i in range(100)]), height="fill", width="fill"),
        ])
        if self.toast:
            page = pz.stack([page, pz.container(pz.text("Saved"), align_x="right", align_y="bottom",
                                                width="fill", height="fill")])
        if self.dialog:
            page = pz.stack([page, pz.container(pz.text("Sure?"), center=True)])
        return page


def test_what_is_under_a_layer_keeps_the_focus_and_the_scroll():
    app = Notes()
    tops = []

    def plan():
        probe = yield ("probe",)
        yield ("move", *place(probe, "text", "Row 3"))
        yield ("scroll", 0, -3)
        yield ("move", *place(probe, "input"))
        yield ("down",)
        yield ("up",)
        for toast, dialog, typed in [(False, False, "a"), (True, False, "b"), (True, True, "c"),
                                     (False, False, "d"), (True, True, "e"), (False, True, "f")]:
            app.toast, app.dialog = toast, dialog
            yield ("type", typed)
            probe = yield ("probe",)
            tops.append(place(probe, "text", "Row 9")[1])

    play(app, plan)
    assert app.text == "abcdef"  # the field never lost the keyboard
    assert len(set(tops)) == 1 and tops[0] < 260  # ... nor the list its place


#: The modifier of the editor's shortcuts.
CMD = "cmd" if sys.platform == "darwin" else "ctrl"


def test_undo_and_line_moves_keep_the_text_and_its_colors():
    text = "\n".join(f"def f{i}(a):\n    return '{i}'  # {i}" for i in range(12))

    class Code(pz.App):
        def __init__(self, text=text):
            self.first = self.text = text

        def view(self):
            return ui.editor("code", self.first, language="python", on_change=lambda v: setattr(self, "text", v),
                             cursor_blink=False)

    app = Code()
    shots = {}

    def plan():
        yield ("move", 200, 45)
        yield ("down",)
        yield ("up",)
        shots["before"] = yield ("snap",)
        yield ("type", "x")
        yield ("key", "Enter")
        yield ("type", "'''")  # the colors of every line below change
        assert app.text != text
        shots["typed"] = yield ("snap",)
        for _ in range(10):
            if app.text != text:
                yield ("key", "z", CMD)
        assert app.text == text
        shots["undone"] = yield ("snap",)
        yield ("key", "ArrowDown", "alt")
        shots["moved"] = yield ("snap",)

    play(app, plan)
    assert shots["typed"] != shots["before"] == shots["undone"] != shots["moved"]
    lines = text.split("\n")
    moved = next(i for i, (a, b) in enumerate(zip(lines, app.text.split("\n"))) if a != b)
    lines[moved:moved + 2] = lines[moved + 1], lines[moved]
    assert app.text == "\n".join(lines)


def test_measure_times_each_phase_of_a_redraw():
    times = []

    def plan():
        for _ in range(3):
            times.append((yield ("measure",)))

    play(Notes(), plan)
    assert all(len(phases) == 6 and all(ms >= 0 for ms in phases) for phases in times)
    assert all(phases[0] > 0 for phases in times)


def test_the_profile_is_off_until_it_is_asked_for():
    assert _core.profile_take() == []
    _core.profile_start()
    _core.profile_start(False)
    assert _core.profile_take() == []


# -- the garbage collector --------------------------------------------------------------


@pytest.fixture
def collector():
    """Leaves Python's garbage collector as it was."""
    enabled, threshold = gc.isenabled(), gc.get_threshold()
    gc.unfreeze()  # another test on this worker may have left objects frozen
    gc.enable()
    gc.set_threshold(700, 10, 10)
    yield
    gc.unfreeze()
    gc.set_threshold(*threshold)
    (gc.enable if enabled else gc.disable)()


def test_the_collector_runs_less_often_while_an_app_runs(collector):
    with pytest.raises(RuntimeError), app_module._fewer_collections():
        assert gc.get_threshold()[0] == app_module._GC_THRESHOLD
        assert gc.get_freeze_count() > 1000
        raise RuntimeError
    assert gc.get_threshold() == (700, 10, 10)
    assert gc.get_freeze_count() == 0


def test_hot_reload_still_finds_every_object(collector):
    with app_module._fewer_collections(freeze=False):
        assert gc.get_threshold()[0] == app_module._GC_THRESHOLD
        assert gc.get_freeze_count() == 0


def test_the_collector_the_program_chose_stays(collector):
    gc.set_threshold(50_000)
    with app_module._fewer_collections():
        assert gc.get_threshold()[0] == 50_000
    gc.set_threshold(700, 10, 10)
    gc.disable()
    with app_module._fewer_collections():
        assert not gc.isenabled() and gc.get_threshold()[0] == 700
    gc.enable()
    with app_module._fewer_collections():
        gc.set_threshold(900)  # chosen while the app runs
    assert gc.get_threshold()[0] == 900
