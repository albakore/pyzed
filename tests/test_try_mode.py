import asyncio
import dataclasses
import sys
import threading
import time

import pytest

import pyzed as pz
from pyzed import _core, designer
from pyzed.designer import component_view, components, event_log, runtime, try_mode
from pyzed.designer.scene import new_component

CODE = '''
import asyncio
import sys
import time

import pyzed as pz

count = 0


def on_load(form, event):
    form.status.text = "Hello"


def greet_click(form, event):
    print("greeting", form.name_box.text)
    form.status.text = f"Hi, {form.name_box.text}"
    form.greet.enabled = False


def boom_click(form, event):
    values = {}
    return values["missing"]


async def slow_click(form, event):
    form.status.text = "Waiting"
    await asyncio.sleep(0.01)
    form.status.text = "Done"


def quit_click(form, event):
    return pz.Command.exit()
'''


@pytest.fixture(autouse=True)
def _restore_registries():
    from pyzed import component as _component

    specs, classes = dict(components._REGISTRY), dict(_component._REGISTRY)
    yield
    components._REGISTRY.clear()
    components._REGISTRY.update(specs)
    _component._REGISTRY.clear()
    _component._REGISTRY.update(classes)


def add(form, type_, name, x=10, y=10, **props):
    control = components.get(type_).create(name, x, y)
    control.props.update(props)
    form.add(control)
    return control


@pytest.fixture
def app(tmp_path):
    form = designer.Form(name="hello", title="Hello", width=320, height=240, events={"load": "on_load"})
    add(form, "input", "name_box")
    add(form, "input", "password", y=50, secure=True)
    add(form, "label", "status", y=90, text="")
    for i, name in enumerate(("greet", "boom", "slow", "quit")):
        add(form, "button", name, x=10 + 70 * i, y=130).events["click"] = f"{name}_click"
    designer.save(form, tmp_path / "hello.pzform")
    (tmp_path / "hello.py").write_text(CODE)
    app = designer.Designer(tmp_path / "hello.pzform", language_servers=False)
    app.dialog = None
    return app


def running(app):
    """The runtime of the form being tried."""
    return try_mode.trial(app).host.runtime


def use(app, name, event, value=None, prop=None):
    """What the user does to a control of the running form."""
    r = running(app)
    return r.ctx.on(r.form[name], event, prop)(*(() if value is None else (value,)))


def lines(app):
    return [(e.name, e.handler, e.value, dict(e.changes)) for e in try_mode.trial(app).events.entries]


def test_the_form_runs_in_its_place_and_leaves_the_design_alone(app):
    design = app.doc.form.to_json()
    assert not try_mode.active(app)
    app.toggle_try()
    assert try_mode.active(app) and app.focus == "canvas"
    assert lines(app) == [("hello.load", "on_load", "", {"status.text": "“Hello”"})]
    app.view()

    use(app, "name_box", "change", "Ada", "text")
    use(app, "greet", "click")
    r = running(app)
    assert r.form["status"].props["text"] == "Hi, Ada" and not r.form["greet"].enabled
    assert app.doc.form.to_json() == design and not app.doc.dirty
    app.view()
    assert app.on_key("escape") is None
    assert not try_mode.active(app) and not app.trials
    app.view()

    app.toggle_try()  # from the beginning
    assert running(app).form["name_box"].props["text"] == "" and len(lines(app)) == 1


def test_the_log_says_what_each_event_did(app):
    app.toggle_try()
    log = try_mode.trial(app).events
    log.clear()
    for text in ("A", "Ad", "Ada"):
        use(app, "name_box", "change", text, "text")
    use(app, "password", "change", "swordfish", "text")
    use(app, "greet", "click")
    use(app, "boom", "click")
    typed, secret, greet, boom = log.entries
    assert (typed.name, typed.count, typed.value, typed.handler) == ("name_box.change", 3, "“Ada”", None)
    assert "swordfish" not in repr(secret) and secret.value == f"“{event_log.SECRET}”"
    assert greet.changes == [("status.text", "“Hi, Ada”"), ("greet.enabled", "False")]
    assert greet.output == "greeting Ada" and not greet.error
    assert boom.error == "KeyError: 'missing'"
    line = next(i for i, text in enumerate(CODE.splitlines(), 1) if "missing" in text)
    assert boom.origin == (str(app.code_file()), line)
    assert "runtime.py" not in boom.detail and "boom_click" in boom.detail
    assert running(app).error is None  # the strip has it
    app.toggle_try_events()
    use(app, "boom", "click")
    assert "KeyError" in running(app).error  # like the running form
    app.view()


def test_a_line_shows_all_that_happened_when_the_pointer_rests_on_it(app):
    app.toggle_try()
    use(app, "name_box", "change", "Ada Lovelace", "text")
    use(app, "greet", "click")
    entry = try_mode.trial(app).events.entries[-1]
    assert try_mode._whole_outcome(entry).splitlines() == [
        "status.text = “Hi, Ada Lovelace”", "greet.enabled = False", "greeting Ada Lovelace"]
    entry.blocked = 0.5
    assert "async def" in try_mode._whole_outcome(entry).splitlines()[0]
    entry.changes = [("a.b", str(i)) for i in range(30)]
    assert len(try_mode._whole_outcome(entry).splitlines()) == 13
    entry.error = "ValueError: no"
    assert try_mode._whole_outcome(entry) == "ValueError: no"
    app.view()


def test_the_changes_of_a_password_are_not_shown(app):
    app.doc.code = app.doc.code.replace('    values = {}\n    return values["missing"]',
                                        '    form.password.text = "swordfish"\n    form.greet.text = "Go"')
    app.toggle_try()
    use(app, "boom", "click")
    assert lines(app)[-1][3] == {"password.text": f"“{event_log.SECRET}”", "greet.text": "“Go”"}


def test_a_handler_that_goes_on_later(app):
    app.toggle_try()
    log = try_mode.trial(app).events
    later = use(app, "slow", "click")
    entry = log.entries[-1]
    assert entry.running and entry.changes == []

    async def play():
        task = asyncio.ensure_future(later)
        await asyncio.sleep(0)
        use(app, "name_box", "change", "Ada", "text")  # the user's, not a change of the handler
        app.view()
        assert entry.running and entry.changes == [("status.text", "“Waiting”")]
        await task

    asyncio.run(play())
    assert not entry.running and entry.changes == [("status.text", "“Done”")]


def test_an_error_after_waiting_is_noted(app):
    app.doc.code = app.doc.code.replace('    form.status.text = "Done"', '    raise ValueError("late")')
    app.toggle_try()
    later = use(app, "slow", "click")
    with pytest.raises(ValueError):
        asyncio.run(later)
    entry = try_mode.trial(app).events.entries[-1]
    assert entry.error == "ValueError: late" and not entry.running and entry.origin


# Python 3.10 never stops a loop that does nothing but enter a `try`, so that one makes a call.
@pytest.mark.parametrize("wait", ["pass", "\n        try:\n            int()\n        except Exception:\n            pass"])
def test_a_handler_that_never_ends_is_stopped(app, monkeypatch, wait):
    app.doc.code = app.doc.code.replace('    values = {}\n    return values["missing"]', f"    while True:{wait}")
    app.toggle_try()
    trial = try_mode.trial(app)
    monkeypatch.setattr(trial.events.watchdog, "call",
                        lambda f, _s=None: type(trial.events.watchdog).call(trial.events.watchdog, f, 0.2))
    assert use(app, "boom", "click") is None
    entry = trial.events.entries[-1]
    assert entry.error == event_log.STUCK and entry.origin[0] == str(app.code_file())
    app.view()
    use(app, "greet", "click")  # and everything goes on
    assert running(app).form["status"].props["text"] == "Hi, "
    end = time.monotonic() + 0.3
    while time.monotonic() < end:
        pass  # nothing is left waiting to be raised


def test_the_watchdog_lets_the_rest_be():
    dog = event_log.Watchdog()
    assert dog.call(lambda: 3, 5) == 3
    assert dog.call(lambda: dog.call(lambda: 4, 5), 5) == 4
    out = []
    thread = threading.Thread(target=lambda: out.append(dog.call(lambda: 5, 0.0)))
    thread.start()
    thread.join()
    assert out == [5]  # out of the window's thread it blocks nothing
    for _ in range(200):  # ending just as it is being stopped leaves nothing behind
        try:
            dog.call(lambda: time.sleep(0.0005), 0.0005)
        except event_log.Stuck:
            pass
    end = time.monotonic() + 0.05
    while time.monotonic() < end:
        pass


def test_closing_the_form_goes_back_to_the_design_and_not_out_of_the_designer(app):
    app.toggle_try()
    result = use(app, "quit", "click")
    assert [c._parts()[0] for c in result] == ["other"]  # the message that stops the trial, never "exit"
    try_mode.trial(app).stop()
    assert not try_mode.active(app)

    app.doc.code = app.doc.code.replace("return pz.Command.exit()", "sys.exit(0)")
    app.toggle_try()
    assert [c._parts()[0] for c in use(app, "quit", "click")] == ["other"]


def test_what_a_handler_returns_is_kept_to_its_form():
    left = []

    def leave():
        left.append(1)
        return "left"

    keep = pz.Command.focus("x")
    other = object.__new__(pz.Window)
    assert runtime.contain(leave, None) is None and runtime.contain(leave, "a message") is None
    assert runtime.contain(leave, keep) is keep
    assert runtime.contain(leave, pz.Command.exit()) == "left"
    assert runtime.contain(leave, pz.Command.close_window()) == "left"
    assert runtime.contain(leave, pz.Command.close_window(other)) != "left"
    assert runtime.contain(leave, pz.Command.minimize_window()) is None
    assert runtime.contain(leave, [keep, pz.Command.exit()]) == [keep, "left"]
    assert runtime.contain(leave, pz.Command.batch([keep, pz.Command.exit()])) == [keep, "left"]

    def steps():
        yield keep
        yield pz.Command.exit()

    assert list(runtime.contain(leave, steps())) == [keep, "left"]

    async def later():
        raise SystemExit

    assert asyncio.run(runtime.contain(leave, later())) == "left"


def test_the_form_in_its_window_is_contained_too(app):
    app.run_form()
    assert app.preview.runtime.contained
    r = app.preview.runtime
    result = r.dispatch(r.form["quit"], "click")
    assert [c._parts()[0] for c in result] == ["close"] and result[0]._parts()[1] is app.preview
    app.preview.__pyzed_closed__()
    assert r.ended


def test_what_is_edited_reaches_the_running_form(app):
    app.toggle_try()
    use(app, "name_box", "change", "Ada", "text")
    use(app, "greet", "click")
    host = try_mode.trial(app).host
    app.doc.select("status")
    app.doc.set_prop("status", "color", "accent")
    app.doc.set_prop("greet", "text", "Say hi")
    app.view()
    r = running(app)
    assert try_mode.trial(app).host is host
    assert r.form["status"].props["color"] == "accent" and r.form["greet"].props["text"] == "Say hi"
    assert r.form["status"].props["text"] == "Hi, Ada" and r.form["name_box"].props["text"] == "Ada"
    assert not r.form["greet"].enabled

    app.doc.set_prop("status", "text", "Ready")  # the design says something new: that is what shows
    app.doc.code = app.doc.code.replace('f"Hi, {form.name_box.text}"', '"Bye"')
    app.view()
    assert r.form["status"].props["text"] == "Ready"
    use(app, "greet", "click")
    assert r.form["status"].props["text"] == "Bye"


def test_code_that_does_not_load(app):
    good = app.doc.code
    app.toggle_try()
    app.doc.code = good + "\nundefined_name\n"
    app.view()
    trial = try_mode.trial(app)
    text, origin = trial.problem
    assert text.startswith("NameError") and origin == (str(app.code_file()), len(app.doc.code.splitlines()))
    use(app, "greet", "click")  # the code it had goes on
    assert running(app).form["status"].props["text"] == "Hi, "
    app.doc.code = good
    app.view()
    assert trial.problem is None

    app.doc.code = "def broken(:\n"
    app.toggle_try()
    app.toggle_try()
    assert trial.problem[0].startswith("SyntaxError") and trial.problem[1][1] == 1
    use(app, "greet", "click")
    app.view()


def test_services_run_while_it_is_in_sight(app, tmp_path):
    add(app.doc.form, "timer", "clock", interval=250).events["tick"] = "clock_tick"
    app.doc.commit()
    app.doc.code += "\n\ndef clock_tick(form, event):\n    form.status.text = str(int(form.status.text or 0) + 1)\n"
    app.toggle_try()
    r = running(app)
    clock = r.services["clock"]
    assert clock.key.startswith(try_mode.trial(app).host.id)
    assert len(try_mode.subscriptions(app)) == 1
    r.form["status"].props["text"] = "0"
    for _ in range(3):
        clock.tick()
    ticks = [e for e in try_mode.trial(app).events.entries if e.event == "tick"]
    assert len(ticks) == 1 and ticks[0].count == 3 and ticks[0].changes == [("status.text", "“3”")]
    app.view()

    app.doc.set_prop("greet", "text", "Hi")  # nothing of the timer: it goes on
    app.view()
    assert r.services["clock"] is clock
    app.doc.set_prop("clock", "interval", 500)
    app.view()
    assert r.services["clock"] is not clock and r.services["clock"].interval == 500

    app.docs.append(designer.Document())
    app.active_doc = 1
    assert try_mode.subscriptions(app) == [] and app.trials  # out of sight: it waits
    app.active_doc = 0
    assert len(try_mode.subscriptions(app)) == 1
    app.docs.pop(0)  # its tab was closed
    assert try_mode.subscriptions(app) == [] and not app.trials and r.ended


def test_keys_are_for_the_form_first(app):
    add(app.doc.form, "shortcut", "save", keys="ctrl-s").events["activate"] = "greet_click"
    app.doc.commit()
    app.toggle_try()
    assert "Canvas" not in app.key_contexts()
    count = len(app.doc.form.controls)
    app.on_key("ctrl-s")
    assert running(app).form["status"].props["text"] == "Hi, "
    app.on_key("delete")
    assert len(app.doc.form.controls) == count
    app.on_key("f6")
    assert not try_mode.active(app)

    app.doc.form.events["key"] = "on_key"
    app.doc.code += "\n\ndef on_key(form, event):\n    form.status.text = event.value\n"
    app.doc.commit()
    app.on_key("f6")
    assert try_mode.takes_escape(app)
    app.on_key("escape")  # the form reads the keys: Esc is one of them
    assert try_mode.active(app) and running(app).form["status"].props["text"] == "escape"
    app.on_key("left")
    assert running(app).form["status"].props["text"] == "left"
    app.on_key("shift-f5")
    assert not try_mode.active(app)


def test_the_keys_that_edit_the_design_wait_for_it(app):
    app.doc.select("greet")
    app._selection_changed()
    app.focus = "canvas"
    app.on_key("right")
    app.doc.commit()
    before = app.doc.form.to_dict()
    app.toggle_try()
    app.focus = "code"
    use(app, "name_box", "change", "Ada", "text")
    assert app.focus == "canvas"  # it was used: the keyboard is for the form
    for keys in ("ctrl-z", "ctrl-d", "ctrl-x", "delete", "ctrl-a", "right", "ctrl-g"):
        app.on_key(keys)
    assert app.doc.form.to_dict() == before and try_mode.active(app)
    assert not try_mode.allows("canvas::nudge_right") and not try_mode.allows("workspace::undo")
    app.on_key("ctrl-shift-f")  # one of the workspace works as always
    assert try_mode.allows("workspace::find_in_project")


def test_the_tab_order_is_of_the_design(app):
    app.toggle_try()
    app.toggle_tab_order()
    assert not try_mode.active(app) and app.tab_editor.active


def test_the_running_form_has_a_size_of_its_own(app):
    app.doc.form.events["resize"] = "on_resize"
    app.doc.code += "\n\ndef on_resize(form, event):\n    form.status.text = str(form.size)\n"
    app.doc.commit()
    app.window_size = (1360, 850)
    app.toggle_try()
    trial = try_mode.trial(app)
    assert trial.moved(300, 200) is _core.UNCHANGED
    trial.press_grip()
    trial.moved(340, 180)
    trial.released()
    assert trial.host.window_size == (360, 220) and app.doc.form.width == 320
    assert running(app).form["status"].props["text"] == "(360, 220)"
    trial.toggle_maximize()
    assert trial.host.window_size[0] > 500
    app.view()
    trial.toggle_maximize()
    assert trial.host.window_size == (360, 220)
    shown = app.canvas.fit
    trial.reset_size()
    assert trial.host.window_size == (320, 240) and app.canvas.fit == shown + 1
    trial.set_size((400, 300))
    try_mode.restart(app)  # like the first time: with the size of the design, in the middle
    assert trial.host.window_size == (320, 240) and app.canvas.fit == shown + 2
    trial.set_size((400, 300))
    app.on_key("escape")
    assert app.canvas.fit == shown + 3
    app.view()


def test_the_close_button_asks_the_form(app):
    app.doc.form.events["close"] = "on_close"
    app.doc.code += "\n\ndef on_close(form, event):\n    global count\n    count += 1\n    return count > 1\n"
    app.doc.commit()
    app.toggle_try()
    trial = try_mode.trial(app)
    module = trial._module
    trial.close()
    assert try_mode.active(app) and module.count == 1  # it said no
    trial.close()
    assert not try_mode.active(app) and module.count == 2


def test_a_line_leads_to_its_code(app):
    app.toggle_try()
    use(app, "name_box", "change", "Ada", "text")
    use(app, "boom", "click")
    load, typed, boom = try_mode.trial(app).events.entries
    try_mode.open_entry(app, load)
    assert app.editing[0] == "on_load"
    app.close_code()
    try_mode.open_entry(app, typed)  # it had no code: now it has
    handler = app.doc.form["name_box"].events["change"]
    assert app.editing[0] == handler and try_mode.active(app)
    app.view()
    use(app, "name_box", "change", "Ada L", "text")
    assert try_mode.trial(app).events.entries[-1].handler == handler
    try_mode.open_entry(app, boom)
    assert app.editing[0] == "*" or app.buffers.current is not None


def test_an_error_in_another_file_opens_that_file(app, tmp_path):
    path = tmp_path / "hello.pzform"
    app.doc.save(path)
    (tmp_path / "try_helper.py").write_text("def work():\n    raise ValueError('no')\n")
    app.doc.code = app.doc.code.replace("    values = {}\n    return values[\"missing\"]",
                                        "    import try_helper\n    return try_helper.work()")
    app.toggle_try()
    use(app, "boom", "click")
    entry = try_mode.trial(app).events.entries[-1]
    assert entry.error == "ValueError: no" and entry.origin == (str(tmp_path / "try_helper.py"), 2)
    try_mode.open_entry(app, entry)
    assert app.buffers.current is not None and app.buffers.current.path.name == "try_helper.py"
    (tmp_path / "try_helper.py").write_text("def work():\n    return 'a longer one'\n")
    try_mode.restart(app)  # the file next to it was edited: it starts with it as it is now
    use(app, "boom", "click")
    assert not try_mode.trial(app).events.entries[-1].error
    app.toggle_try()
    assert str(tmp_path) not in sys.path and "try_helper" not in sys.modules
    try_mode.open_line(app, ("<gone>", 3))  # not a file any more: the document's own code
    assert app.editing[0] == "*" and app.assist.cursor == (3, 1)


def test_a_form_that_cannot_be_drawn_does_not_take_the_designer(app, monkeypatch):
    app.toggle_try()
    monkeypatch.setattr(running(app), "view", lambda: 1 / 0)
    app.view()
    app.view()
    errors = [e for e in try_mode.trial(app).events.entries if e.kind == "error"]
    assert [e.error for e in errors] == ["ZeroDivisionError: division by zero"]


def test_an_untrusted_project_asks_first(app, monkeypatch):
    monkeypatch.setattr(app.trust, "trusted", lambda folder=None: False)
    app.toggle_try()
    assert not try_mode.active(app) and app.dialog == "trust"


def test_the_agent_changing_the_code_stops_it(app):
    app.toggle_try()
    app.agent.settings = dataclasses.replace(app.agent.settings, confirm_writes=False)
    app.agent.wrote_code(app.doc)
    assert try_mode.active(app)
    app.agent.settings = dataclasses.replace(app.agent.settings, confirm_writes=True)
    app.agent.wrote_code(app.doc)
    assert not try_mode.active(app)


def test_insert_goes_back_to_the_design(app):
    app.toggle_try()
    app.press_tool("button")
    assert not try_mode.active(app) and app.carry is not None


def test_the_console_keeps_what_it_prints_without_opening(app):
    app.console.clear()
    assert not app.console.visible
    app.toggle_try()
    use(app, "greet", "click")
    assert app.console.running and not app.console.visible
    assert any("greeting" in e.text for e in app.console.log.entries)
    app.stop_form()
    assert not try_mode.active(app) and app.console.running is None


def test_a_component_is_tried_with_the_same_log(tmp_path):
    doc = new_component("Stars", tmp_path / "stars.pzcomp", width=200, height=60, icon="star")
    doc.add("button", 8, 32, 80, 24)
    doc.add_member("value", "int", 3)
    doc.add_event("change", "A star was picked")
    method = doc.wire("button1", "click")
    doc.set_handler_source(method, "def button1_click(self, event):\n    self.value += 1\n"
                                   '    return self.emit("change", self.value)\n')
    app = designer.Designer(doc.save(), language_servers=False)
    app.toggle_try()
    assert component_view.state(app.doc).live
    from pyzed.component import render_pass

    with render_pass(app):
        app.view()
    instance = next(c for c in app.__dict__["_pyzed_components"].values() if type(c).__name__ == "Stars")
    control = instance._controls()["button1"]
    instance.ctx.on(control, "click")()
    entries = component_view.state(app.doc).events.entries
    assert [(e.name, e.handler, e.value) for e in entries] == [
        ("button1.click", method, ""), ("Stars.change", None, "4")]
    assert entries[0].changes == [("self.value", "4")]
    with render_pass(app):
        app.view()
    app.on_key("escape")
    assert not component_view.state(app.doc).live


def test_merge_keeps_what_is_new_on_each_side():
    before = designer.Form(name="f", title="A", width=100, height=100)
    add(before, "label", "one", text="1", color="text")
    add(before, "label", "gone", text="x")
    running_, design = before.copy(), before.copy()
    running_["one"].props["text"] = "typed"
    running_["one"].props["extra"] = 5
    running_["one"].visible = False
    running_.title = "Running"
    design["one"].props["color"] = "accent"
    design["one"].x = 40
    design.controls = [c for c in design.controls if c.name != "gone"]
    add(design, "label", "new", text="n")
    form = try_mode.merge(design, before, running_)
    one = form["one"]
    assert one.props["text"] == "typed" and one.props["color"] == "accent" and one.props["extra"] == 5
    assert one.x == 40 and not one.visible and form.title == "Running"
    assert [c.name for c in form.controls] == ["one", "new"]


def test_values_in_a_few_words():
    assert event_log.show("a\nb") == "“a↵b”" and event_log.show("x" * 200).endswith("…”")
    assert event_log.show(list(range(10))) == "list[10]" and event_log.show([1, 2]) == "[1, 2]"

    class Odd:
        def __repr__(self):
            raise ValueError

    assert "Odd" in event_log.show(Odd())
