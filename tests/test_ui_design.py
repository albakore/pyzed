"""How the components look in every theme: readable texts, visible states and texts in the app's language."""

from __future__ import annotations

import pytest
from ui_tree import install

import pyzed as pz
from pyzed import _core, i18n, ui
from pyzed.theme import alpha, contrast, flatten, legible, themes
from pyzed.ui import base, strings  # noqa: F401 - registers the texts
from pyzed.ui.sheet_texts import tr

THEMES = themes.all()
every_theme = pytest.mark.parametrize("t", THEMES, ids=[t.name for t in THEMES])


@pytest.fixture
def tree(monkeypatch):
    return install(monkeypatch)


@pytest.fixture
def spanish():
    before = i18n.language()
    i18n.set_language("es")
    yield
    i18n.set_language(before)


def reads(color, under):
    """The contrast of ``color`` painted over ``under``; "transparent" shows what is under it."""
    return contrast(under if color == "transparent" else flatten(color, under), under)


# --- Colors -------------------------------------------------------------------------------------


def test_flatten_paints_a_translucent_color_over_another():
    assert flatten("#ffffff80", "#000000") == "#808080"
    assert flatten("#123456", "#ffffff") == "#123456"


def test_legible_keeps_a_color_that_reads_and_moves_the_rest_just_enough():
    assert legible("#ffffff", "#000000") == "#ffffff"
    fixed = legible("#333366", "#000000")
    assert 4.5 <= contrast(fixed, "#000000") < 5.2
    assert contrast(legible("#777777", "#808080", 3.0), "#808080") >= 3.0


@every_theme
def test_the_text_of_every_button_reads(t, tree):
    for variant in ("filled", "solid", "tinted", "outline", "ghost", "error", "success", "warning", "info"):
        node = ui.button("Save", "save", variant=variant, theme=t).find("button")
        color, bg = node.props["color"], node.props["bg"]
        bg = t.surface if bg == "transparent" else flatten(bg, t.surface)
        # A middle blue has no text that reaches 4.5: the best one is close to 4.
        assert reads(color, bg) >= (3.8 if variant == "solid" else 4.4), (variant, color, bg)


@every_theme
@pytest.mark.parametrize("tint", base.TINTS)
def test_the_text_of_every_tinted_component_reads(t, tint, tree):
    pill = ui.badge("new", tint=tint, theme=t).find("container")
    assert reads(pill.props["color"], flatten(pill.props["bg"], t.surface)) >= 4.4


@every_theme
def test_the_row_under_the_pointer_and_the_selected_one_can_be_seen(t):
    for surface in ("surface", "elevated", "editor"):
        under = t.color(surface)
        assert reads(base.hover_on(t, surface), under) >= 1.07
        assert reads(base.selected_on(t, surface), under) >= 1.05
        assert reads(base.line_on(t, surface), under) >= 1.08


@every_theme
def test_a_button_without_a_background_lights_up_on_any_surface(t, tree):
    button, chosen = ui.icon_button("star", "a", theme=t), ui.icon_button("star", "a", selected=True, theme=t)
    colors = [button.find("button").props["hover_bg"], button.find("button").props["pressed_bg"],
              chosen.find("button").props["bg"]]
    for surface in ("surface", "panel", "elevated", "title_bar"):
        for color in colors:
            assert reads(color, t.color(surface)) >= 1.07, (surface, color)
    assert reads(colors[0], t.surface) == pytest.approx(reads(t.ghost_hover, t.surface), abs=0.02)


# --- States -------------------------------------------------------------------------------------


def test_a_read_only_switch_keeps_its_colors_and_a_disabled_one_fades(tree):
    t = themes.get("Pyzed Dark")
    fixed, off = ui.switch(True, theme=t).find("toggler"), ui.switch(True, print, disabled=True, theme=t).find("toggler")
    assert fixed.props["accent"] == t.accent and fixed.props["on_toggle"] is None
    assert off.props["accent"] == alpha(t.accent, 0.4) and off.props["on_toggle"] is None


def test_the_designer_can_add_its_own_disabled_color():
    colors = base._button_colors(themes.get("Pyzed Dark"), "solid", None, False)
    assert "disabled_color" not in colors


def test_a_busy_bar_has_no_value(tree):
    assert ui.progress(None).find("progress_bar").args == (None,)
    assert ui.progress(0.5).find("progress_bar").args[0] == 0.5


def test_tags_leave_the_tab_order_to_their_field(tree):
    def closes(**props):
        node = ui.tag_input(["a", "b"], print, on_input=print, **props)
        return [b.props["focusable"] for b in node.find_all("button")]

    assert closes() == [False, False]
    assert closes(max_tags=2) == [True, True]  # a full list has no field


# --- Texts --------------------------------------------------------------------------------------


def test_the_components_have_the_same_texts_in_each_language():
    def keys(language):
        return {k for k in i18n._catalogs[language] if k.startswith(("pyzed.ui.", "pyzed.sheet."))}

    assert keys("en") and keys("en") == keys("es")


def test_the_components_write_in_the_language_of_the_app(tree, spanish):
    assert ui.search_input("", print).find("text_input").props["placeholder"] == "Buscar…"
    assert tr("Freeze") == "Inmovilizar" and tr("Up to row {n}", n=4) == "Hasta la fila 4"


# --- Over the page --------------------------------------------------------------------------------


def _pixels(view, *steps, size=(200, 120)):
    view()  # an error here fails the test instead of drawing the error screen

    class App(pz.App):
        def view(self):
            return view()

    shots = []

    def script():
        for step in steps:
            answer = yield step
            if step[0] == "snap":
                shots.append(answer)

    _core.record(App(), script(), size=size, scale=1.0)

    def at(shot, x, y):
        start = (y * size[0] + x) * 4
        return tuple(shots[shot][start:start + 3])

    return at


def _box(color, **size):
    return pz.container(None, bg=color, **size)


def test_a_popup_stays_inside_the_window_and_flips():
    corner = pz.container(pz.popup(_box("#0000ff", width=20, height=20), _box("#ff0000", width=100, height=50)),
                          width="fill", height="fill", align_x="end", align_y="end")
    at = _pixels(lambda: corner, ("advance", 0.5), ("snap",))
    assert at(0, 195, 115) == (0, 0, 255)
    assert at(0, 150, 80) == (255, 0, 0)  # above its button, moved to the left to fit
    assert at(0, 90, 80) != (255, 0, 0)


def test_a_tooltip_waits_and_goes_away_with_a_press():
    def view():
        return pz.tooltip(pz.button("x", "press", width=60, height=30), _box("#ff0000", width=60, height=30),
                          position="bottom", gap=0, bg="#ff0000")

    at = _pixels(view, ("move", 20, 10), ("advance", 0.1), ("snap",), ("advance", 0.5), ("advance", 0.3), ("snap",),
                 ("down", "left"), ("up", "left"), ("advance", 0.3), ("snap",))
    red = [at(i, 30, 48)[0] > 200 and at(i, 30, 48)[1] < 60 for i in range(3)]
    assert red == [False, True, False]


def test_a_layer_covers_the_page_only_inside_its_area():
    def view():
        return pz.column([ui.layer(_box("#00ff00", width="fill", height=60), _box("#ff0000", width=20, height=20),
                                   align_x="end", align_y="end"),
                          _box("#0000ff", width="fill", height=60)])

    at = _pixels(view, ("advance", 0.5), ("snap",))
    assert at(0, 175, 35) == (255, 0, 0) and at(0, 10, 10) == (0, 255, 0) and at(0, 195, 65) == (0, 0, 255)


def test_the_file_dialog_filters_follow_the_language():
    from pyzed import i18n
    from pyzed.ui.inputs import _named

    before = i18n.language()
    try:
        i18n.set_language("es")
        assert _named("image")[0][0] == "Imágenes"
        assert _named(None) is None
    finally:
        i18n.set_language(before)


# --- Texts that do not fit ------------------------------------------------------------------------

LONG = "A very long text that does not fit in the space it is given at all"


def _ink(at, xs, y=10, background=(0, 0, 0)):
    """The columns among ``xs`` painted at the height ``y``."""
    return [x for x in xs if max(abs(a - b) for a, b in zip(at(0, x, y), background)) > 24]


def _line(*children, width=120):
    return lambda: pz.container(pz.container(pz.row(list(children)), width=width), width="fill", height="fill",
                                bg="#000000")


def test_a_text_that_does_not_fit_gives_way_to_what_follows_it():
    text = pz.text(LONG, ellipsis=True, color="#ffffff", size=14)
    at = _pixels(_line(text, _box("#ff0000", width=20, height=20)), ("snap",))
    red = [x for x in range(200) if at(0, x, 10) == (255, 0, 0)]
    assert len(red) >= 18 and 80 <= red[0] <= 100
    assert not _ink(at, range(121, 200))
    short = _pixels(_line(pz.text("Hi", ellipsis=True, size=14), _box("#ff0000", width=20, height=20)), ("snap",))
    assert short(0, 30, 10) == (255, 0, 0) and short(0, 60, 10) == (0, 0, 0)


def test_the_texts_of_buttons_and_boxes_give_way_too():
    button = pz.button(pz.text(LONG, ellipsis=True), print, bg="#00ff00")
    at = _pixels(_line(button, _box("#ff0000", width=20, height=20), pz.space(width="fill")), ("snap",))
    row = [at(0, x, 2) for x in range(200)]
    assert row.count((255, 0, 0)) >= 18 and 60 < row.count((0, 255, 0)) <= 100


def test_long_texts_share_the_row_and_short_ones_stay_whole():
    def part(text, color):
        return pz.container(pz.text(text, ellipsis=True, size=14), bg=color, height=20)

    at = _pixels(_line(part(LONG, "#ff0000"), part("Hi", "#00ff00"), part(LONG, "#0000ff"), width=180), ("snap",))
    row = [at(0, x, 1) for x in range(200)]
    red, green, blue = row.count((255, 0, 0)), row.count((0, 255, 0)), row.count((0, 0, 255))
    assert abs(red - blue) <= 12 and red > 60 and 8 < green < 20


def test_a_text_cut_in_a_row_changes_with_its_text():
    shown = ["|" * 60]

    def view():
        text = pz.container(pz.text(shown[-1], ellipsis=True, color="#ffffff", size=14), clip=True)
        line = pz.container(pz.row([text, _box("#ff0000", width=20, height=20)]), width=120)
        change = pz.button(pz.space(width=100, height=40), lambda: shown.append("M" * 60))
        return pz.container(pz.column([line, change]), width="fill", height="fill", bg="#000000")

    at = _pixels(view, ("snap",), ("move", 50, 40), ("down", "left"), ("up", "left"), ("snap",))
    before, after = ([at(shot, x, 10) for x in range(80)] for shot in (0, 1))
    assert len(shown) == 2 and before != after


NARROW = {
    "badge": lambda: ui.badge(LONG),
    "bar chart": lambda: ui.bar_chart([1, 2, 3], labels=["a", "b", LONG], width=200, height=80),
    "breadcrumbs": lambda: ui.breadcrumbs(["Home", LONG, "Last"], on_press=print),
    "button": lambda: ui.button(LONG, print, icon="save"),
    "chip": lambda: ui.chip(LONG, on_remove=print),
    "accordion": lambda: ui.accordion([ui.AccordionSection("a", LONG, pz.text("x"))]),
    "description list": lambda: ui.description_list([(LONG, LONG)], label_width=80),
    "gauge": lambda: ui.gauge(40, label=LONG, size=120),
    "hint": lambda: ui.keybinding_hint(LONG, "ctrl-p"),
    "list header": lambda: ui.list_header(LONG, end=ui.badge("3")),
    "list item": lambda: ui.list_item(LONG, print, description=LONG, end=ui.badge("3")),
    "panel header": lambda: ui.panel_header(LONG, [ui.icon_button("x", print)]),
    "select": lambda: ui.select([LONG, "b"], LONG, print),
    "segmented": lambda: ui.segmented(["One option", "Another option", "A third one"], "One option", print),
    "split button": lambda: ui.split_button(LONG, print, print),
    "stat": lambda: ui.stat(LONG, "1,234,567,890,123.00", delta=12.3),
    "status item": lambda: ui.status_item(LONG, icon="git-branch"),
    "tag input": lambda: ui.tag_input([LONG], print),
    "timeline": lambda: ui.timeline([ui.TimelineItem(LONG, time="10:30", description=LONG)]),
    "tree": lambda: ui.tree([ui.TreeNode(LONG, [ui.TreeNode(LONG)], id="a")], expanded={"a"}),
}


@pytest.mark.parametrize("name", NARROW)
def test_long_texts_never_stick_out_of_their_component(name):
    with pz.themes.PYZED_DARK as t:
        def view():
            return pz.container(pz.container(NARROW[name](), width=200), width="fill", height="fill", bg=t.surface)

        at = _pixels(view, ("snap",), size=(320, 120))
        background = tuple(int(t.surface[i:i + 2], 16) for i in (1, 3, 5))
        for y in range(4, 80, 3):
            assert not _ink(at, range(203, 320), y, background), y


def test_long_tooltips_wrap(tree):
    tip = ui.icon_button("save", print, tooltip=LONG * 3, keys="ctrl-s").find("tooltip").args[1]
    box = next(box for box in tip.find_all("container") if box.props.get("max_width"))
    assert box.props["max_width"] <= 400 and box.find("text").props.get("wrap", True)
