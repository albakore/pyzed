"""Try: the form in front runs in its place on the canvas, with its code, without opening a window.

``Trial`` is a form being tried: a copy of it that a window which never opens (``TryWindow``) runs exactly like
``pyzed run`` does, drawn where the design was. What happens is written in the events strip under the canvas
(``event_log``), whose lines lead to their code.

What is edited meanwhile, the design or its code, reaches the running form as it is, keeping what was typed or
changed in it (``merge``). Nothing the form does touches the design.

A component runs as before through ``component_view``, with the same switch, strip and keys.
"""

from __future__ import annotations

import itertools
import os
import sys
import time
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Tuple

from .. import _core, ui
from .. import bidi as _bidi
from .. import component as _component
from .. import services as _services
from .. import style as _style
from .. import theme as _theme
from ..icons import icon as _icon
from ..theme import Theme, alpha
from . import canvas as _canvas
from . import code as _code
from . import commands as _commands
from . import component_view as _component_view
from . import components as _components
from . import keymap as _keymap
from . import docks, motion, spacing, surface
from . import roles as _roles
from . import sizes as _sizes
from .event_log import LOAD_PATIENCE, PATIENCE, QUIET, STUCK, Entry, EventLog, State, Stuck, form_state
from .locale import tr
from .model import Control, Form
from .runtime import _FIELDS, Event, FormRuntime, FormWindow, LiveContext

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

#: The height of a line of the events strip, the one the strip starts with and the least it can have.
ROW = 26.0
STRIP = 30.0 + 5 * ROW
STRIP_MIN = 30.0 + 2 * ROW
#: The canvas narrower than this gets shorter lines in the strip.
NARROW = 600.0
#: And than this, a switch without words.
NARROW_SWITCH = 860.0
#: The least size the running form can be given with its corner.
MIN_SIZE = (120.0, 80.0)

_ids = itertools.count(1)
_MISSING = object()


class TryContext(LiveContext):
    """Draws the controls of the form being tried."""

    def key(self, control: Control) -> str:
        """Like the running form's, apart from the design's and from other tries: starting again starts clean."""
        return f"{self.runtime.window.id}:{control.name}"  # type: ignore[attr-defined]


class TryRuntime(FormRuntime):
    """Runs the form being tried and notes what happens in its trial's log."""

    context_class = TryContext
    window: "TryWindow"  # type: ignore[assignment]

    def build_services(self) -> Dict[str, Any]:
        """The services, with timers of their own: the same form may be running in its window too."""
        services = super().build_services()
        for service in services.values():
            if isinstance(service, (_services.Timer, _services.Clipboard)):
                service.key = f"{self.window.id}:{service.key}"
        return services

    def dispatch(self, control: Optional[Control], event: str, value: Any = None) -> Any:
        """Raises ``event`` like the running form, and notes it also when it has no code."""
        trial = self.window.trial
        if control is not None and _components.spec(control.type).visual:
            trial.events.used()  # the keyboard is for the form
        name = (control.events if control is not None else self.form.events).get(event)
        if not name or name == motion.ANIMATION_ONLY:
            if control is not None and event not in QUIET:
                trial.events.note(control.name, event, value, control=control)
        elif name not in self.handlers and not trial.problem:
            entry = trial.events.note(control.name if control is not None else self.form.name, event, value,
                                      control=control, handler=name)
            entry.error = tr("{name}() is not in the code", name=name)
        said = self.error
        result = super().dispatch(control, event, value)
        if trial.d.prefs.try_events:
            self.error = said  # the strip has the new one: it need not cover the form too
        return result

    def invoke(self, name: str, handler: Callable[..., Any], event: Event, control: Optional[Control]) -> Any:
        """Calls the handler with what it does noted in the log."""
        events = self.window.trial.events
        entry = events.note(control.name if control is not None else self.form.name, event.name, event.value,
                            control=control, handler=name)
        result = events.run(entry, lambda: handler(self.proxy, event), self.state)
        if entry.error == STUCK:
            self.error = stuck_text(f"{name}()")
            self.window.trial.report("error", f"{entry.name}: {self.error}")
        return result

    def changed(self, control: Control, prop: str, value: Any) -> None:
        super().changed(control, prop, value)
        self.window.trial.events.changed(control.name, prop, value)

    def state(self) -> State:
        """What the form shows now, to tell what a handler changed."""
        return form_state(self.form, self.errors)


def stuck_text(name: str) -> str:
    """What is said of a function that was stopped because it did not end."""
    return tr("{name} was stopped: it kept the window from answering for {seconds} seconds. Use async def or a "
              "Background worker for long work.", name=name, seconds=round(PATIENCE))


class TryWindow(FormWindow):
    """The window of the form being tried. It never opens: the canvas draws it (``draw``), and what a handler asks
    of its window (close it, its size) is about the form on the canvas."""

    runtime_class = TryRuntime

    def __init__(self, trial: "Trial", form: Form, handlers: Dict[str, Any], **options: Any) -> None:
        self.trial = trial
        self.id = f"try{next(_ids)}"
        self.app = trial.d
        super().__init__(form, handlers, **options)
        self.runtime.contained = True
        self.runtime.log = trial.report
        self.window_size = self.size
        self._failed = ""

    @property
    def is_open(self) -> bool:
        """Whether the form is still being tried."""
        return self.trial.host is self

    def close(self) -> _core.Command:
        """A command that goes back to the design, as closing the window would end the form."""
        return _core.Command.message(self.trial.stop)

    def toggle_maximize(self) -> _core.Command:
        """A command that makes the form as large as the canvas, or gives it back its size."""
        return _core.Command.message(self.trial.toggle_maximize)

    def minimize(self) -> _core.Command:
        """Nothing: there is no window to put away."""
        return _core.Command.batch([])

    drag = minimize

    def draw(self) -> Any:
        """The form, drawn like the app would draw its window: in its theme, its style and its direction."""
        theme, viewport, drawing = _theme.current(), _style._viewport, _bidi._drawing
        direction = self.resolved_direction()
        _theme.use(self.resolved_theme())
        _style._viewport = self.window_size or self.size
        _bidi._drawing = direction
        try:
            with _component.render_pass(self):
                root = _style.apply_global(self.view(), self.resolved_style())
            self._failed = ""
        except Exception as err:  # noqa: BLE001 - it must not take the designer with it
            text = f"{type(err).__name__}: {err}"
            if text != self._failed:
                self._failed = text
                self.trial.events.problem(self.runtime.form.name, err)
            root = _core.container(ui.callout(tr("The form cannot be drawn"), text, tint="error",
                                              theme=self.runtime.theme), padding=12)
        finally:
            _theme.use(theme)
            _style._viewport = viewport
            _bidi._drawing = drawing
        return _core.direction(_core.container(root, width="fill", height="fill"), direction)

    def unmount(self) -> None:
        """Ends the components placed in the form (their ``on_unmount``)."""
        with _component.render_pass(self):
            pass


class Trial:
    """A form that is, or was, tried on the canvas."""

    def __init__(self, d: "Designer", doc: Any) -> None:
        self.d = d
        self.doc = doc
        self.events = EventLog()
        self.events.used = d.focus_canvas
        self.host: Optional[TryWindow] = None
        #: The error of the code file, while it cannot be loaded: ``("NameError: ...", (file, line))``.
        self.problem: Optional[Tuple[str, Optional[Tuple[str, int]]]] = None
        #: The design and the code the running form has.
        self._design: Optional[Form] = None
        self._code: Optional[str] = None
        self._seen: Any = None
        self._module: Any = None
        self._imports: Optional[_code.Imports] = None
        #: The size it was given with its corner (``None``: the design's), and the one to go back to.
        self.size: Optional[Tuple[float, float]] = None
        self._restore: Optional[Tuple[Optional[Tuple[float, float]]]] = None
        self._grip: Optional[Tuple[float, float, float, float]] = None
        self.pointer = (0.0, 0.0)

    @property
    def on(self) -> bool:
        """Whether the form is running."""
        return self.host is not None

    # -- starting and stopping ----------------------------------------------------------------------
    def start(self) -> Any:
        """Runs the form from the beginning; returns the commands of its ``load`` event."""
        d, doc = self.d, self.doc
        self.events.restart()
        self.problem = None
        if self._imports is None:
            self._imports = d.imports(doc).open()
        handlers = self._load() or {}
        self._design = doc.form.copy()
        self._seen = self._key()
        self.host = TryWindow(self, doc.form, handlers, path=doc.path, theme=d.preview_theme,
                              language=d.preview_language)
        if self.size is not None:
            self.host.window_size = self.size
        if self not in d.trials:
            d.trials.append(self)
        return self.host.runtime.load()

    def stop(self) -> Any:
        """Back to the design: ends the running form as closing its window would."""
        host = self.host
        if host is None:
            return None
        host.runtime.dispatch(None, "close")
        host.runtime.closed()
        host.unmount()
        commands = [w.close() for w in host.runtime.opened if w.is_open]
        if self.size is not None:  # the design has another: it goes back to the middle
            _canvas.view(self.doc).show()
        self.host = None
        self._grip = None
        self.events.restart()
        self._forget_module()
        if self._imports is not None:
            self._imports.close()
            self._imports = None
        if self in self.d.trials:
            self.d.trials.remove(self)
        self.d.console.ended()
        return commands or None

    def restart(self) -> Any:
        """Runs the form again from the beginning, with its design and code as they are now."""
        ended = self.stop() if self.on else None
        self.size = self._restore = None
        self.d.console.start(self.doc.display_name, tr("on the canvas"), behind=True)
        started = self.start()
        return [c for c in (ended, started) if c is not None] or None

    def close(self) -> Any:
        """The close button of its title bar: the form's ``close`` handler may keep it open."""
        host = self.host
        if host is None:
            return None
        if host.runtime.dispatch(None, "close") is False:
            return None
        host.runtime.form.events.pop("close", None)  # it has just been raised
        return self.stop()

    # -- its code and its design ----------------------------------------------------------------------
    def _load(self) -> Optional[Dict[str, Any]]:
        """The handlers of the code as it is now, or ``None`` (and the ``problem``) when it cannot be loaded."""
        d, doc = self.d, self.doc
        self._code = doc.code
        path = d.code_file(doc)
        try:
            module = self.events.watchdog.call(lambda: _code.load_source(doc.code, path), LOAD_PATIENCE)
        except (Exception, SystemExit, Stuck) as err:  # noqa: BLE001 - whatever the user's code raises
            entry = self.events.problem(path.name, err)
            if isinstance(err, Stuck):
                entry.error = stuck_text(path.name)
            elif isinstance(err, ImportError) and d.projects.runs_outside:
                entry.error = tr("{error}. Pyzed Design runs apart from the packages of this project: open the form "
                                 "in its own window.", error=entry.error)
            self.problem = (entry.error, entry.origin)
            self.report("error", f"{path.name}: {entry.error}\n{entry.detail}")
            return None
        self.problem = None
        self._forget_module()
        self._module = module
        return _code.handlers(module)

    def _forget_module(self) -> None:
        if self._module is not None:
            sys.modules.pop(self._module.__name__, None)
            self._module = None

    def _key(self) -> Any:
        return self.doc.code, self.doc.history.snapshot, self.d.preview_theme, self.d.preview_language

    def refresh(self) -> None:
        """Brings what was edited since the last time to the running form, which goes on as it was."""
        host, key = self.host, self._key()
        if host is None or key == self._seen:
            return
        self._seen = key
        runtime, doc = host.runtime, self.doc
        handlers = None
        if doc.code != self._code:
            handlers = self._load()  # with an error it goes on with the code it had
        runtime.preview_theme, runtime.language = self.d.preview_theme, self.d.preview_language
        assert self._design is not None
        form = merge(doc.form, self._design, runtime.form)
        services = _services_of(doc.form) != _services_of(self._design)
        self._design = doc.form.copy()
        error = runtime.error
        runtime.swap(form, runtime.handlers if handlers is None else handlers, services=services)
        runtime.error = error if handlers is None else None
        host.direction = form.direction if form.direction in ("ltr", "rtl") else None
        if self.size is None:
            host.window_size = (form.width, form.height)

    def report(self, level: str, text: str) -> None:
        """Errors go to the Console and the Logs too (the events, only to the strip)."""
        if level == "error":
            self.d.console.event(level, text)

    # -- its size ------------------------------------------------------------------------------------
    def set_size(self, size: Optional[Tuple[float, float]]) -> Any:
        """Gives the running form ``size`` (``None``: the design's); returns the result of its ``resize`` event."""
        host = self.host
        if host is None:
            return None
        self.size = size
        size = size or (self.doc.form.width, self.doc.form.height)
        if size == host.window_size:
            return None
        host.window_size = size
        return host.on_resize(*size)

    def reset_size(self) -> Any:
        """Double click on the corner: the size of the design again."""
        self._restore = None
        result = self.set_size(None)
        _canvas.view(self.doc).show()
        return result

    def press_grip(self) -> None:
        """Mouse press on the corner of the running form."""
        host = self.host
        if host is not None:
            self._restore = None
            self._grip = (*self.pointer, *(host.window_size or host.size))

    def moved(self, x: float, y: float) -> Any:
        """The pointer moved over the canvas (it only matters while the corner is dragged)."""
        self.pointer = (x, y)
        if self._grip is None:
            return _core.UNCHANGED
        px, py, w, h = self._grip
        return self.set_size((max(round(w + x - px), MIN_SIZE[0]), max(round(h + y - py), MIN_SIZE[1])))

    def released(self) -> Any:
        """The mouse button was let go on the canvas."""
        if self._grip is None:
            return _core.UNCHANGED
        self._grip = None
        return None

    def toggle_maximize(self) -> Any:
        """Makes the form as large as the canvas shows, or gives it back the size it had."""
        if self.host is None or not self.host.resizable:
            return None
        view = _canvas.view(self.doc)
        if self._restore is not None:
            (size,), self._restore = self._restore, None
        else:
            self._restore = (self.size,)
            width, height = canvas_size(self.d)
            if self.d.prefs.try_events:
                height *= ratio(self.d)
            extra = surface.form_origin(self.d)[1] + surface.FRAME
            size = (round(max((width - 2 * surface.MARGIN) / view.zoom - 2 * surface.FRAME, MIN_SIZE[0])),
                    round(max((height - 2 * surface.MARGIN) / view.zoom - extra, MIN_SIZE[1])))
        result = self.set_size(size)
        view.show()
        return result


def _services_of(form: Form) -> List[Any]:
    """The non-visual controls of ``form``, to know when they have to start again."""
    return [c.to_dict() for c in form.controls if not _components.spec(c.type).visual]


def merge(design: Form, before: Form, running: Form) -> Form:
    """``design``, which was ``before`` when ``running`` got it, with what the running form has of its own: what the
    user typed and what the handlers changed stay, except where the design has just changed."""
    form = design.copy()
    if form.title == before.title:
        form.title = running.title
    for control in form.controls:
        was, now = before.get(control.name), running.get(control.name)
        if was is None or now is None or now.type != control.type:
            continue
        for name in _FIELDS:
            if getattr(control, name) == getattr(was, name):
                setattr(control, name, getattr(now, name))
        for prop in {**control.props, **now.props}:
            if control.props.get(prop, _MISSING) == was.props.get(prop, _MISSING):
                value = now.props.get(prop, _MISSING)
                if value is _MISSING:
                    control.props.pop(prop, None)
                else:
                    control.props[prop] = value
    return form


# -- in the designer ------------------------------------------------------------------------------------

def trial(d: "Designer", doc: Any = None) -> Trial:
    """The trial of ``doc`` (the document in front), made the first time."""
    doc = d.doc if doc is None else doc
    found = getattr(doc, "_trial", None)
    if found is None:
        found = doc._trial = Trial(d, doc)
    return found


def active(d: "Designer", doc: Any = None) -> bool:
    """Whether ``doc`` (the document in front) is running on the canvas."""
    return trying(d.doc if doc is None else doc)


def trying(doc: Any) -> bool:
    """Whether ``doc`` is running on the canvas."""
    if getattr(doc, "is_scene", False):
        return _component_view.state(doc).live
    found = getattr(doc, "_trial", None)
    return found is not None and found.on


def start(d: "Designer") -> Any:
    """Runs the document in front on the canvas."""
    if d.nothing_open or getattr(d.doc, "is_shader", False) or active(d):
        return None
    if not d.trust.allow(lambda: start(d)):  # restricted mode: asks first
        return None
    if not d._flush_code():
        d.notify(tr("Fix the code before running"), d.code_error, kind="error", seconds=4)
        return None
    d.text_editor.finish()
    d.tab_editor.stop()
    d.drag = d.tool = d.menu = None
    d.focus = "canvas"
    if _component_view.is_component(d):
        return _component_view.set_live(d, True)
    d.agent.saw_code(d.doc)
    return trial(d).restart()


def stop(d: "Designer", doc: Any = None) -> Any:
    """Back to the design of ``doc`` (the document in front)."""
    doc = d.doc if doc is None else doc
    if getattr(doc, "is_scene", False):
        _component_view.state(doc).live = False
        return None
    found = getattr(doc, "_trial", None)
    return found.stop() if found is not None else None


def toggle(d: "Designer") -> Any:
    """Between trying the document in front and its design."""
    return stop(d) if active(d) else start(d)


def restart(d: "Designer") -> Any:
    """Starts what is being tried again from the beginning."""
    if _component_view.is_component(d):
        return _component_view.restart(d)
    return trial(d).restart() if active(d) else None


def stop_all(d: "Designer") -> Any:
    """Ends every form that is running on a canvas."""
    commands = [found.stop() for found in list(d.trials)]
    return [c for c in commands if c is not None] or None


def subscriptions(d: "Designer") -> List[Any]:
    """The timers and animations of the forms being tried that are in sight. One whose tab was closed ends."""
    if not d.trials:
        return []
    out: List[Any] = []
    docs = d.panes.all_docs()
    shown = [pane.doc for pane in d.panes.every() if pane.docs and pane.front is None]
    for found in list(d.trials):
        if not any(doc is found.doc for doc in docs):
            d.later(found.stop())
        elif found.host is not None and any(doc is found.doc for doc in shown):
            out += found.host.runtime.subscriptions()
    return out


def on_key(d: "Designer", combo: str) -> Tuple[bool, Any]:
    """The key ``combo`` while the canvas has the keyboard: first the form's (its shortcuts, its ``key`` event),
    then Esc, which goes back to the design. Returns whether the designer has nothing else to do with it."""
    result = None
    if not _component_view.is_component(d):
        host = trial(d).host
        assert host is not None
        if any(isinstance(s, _services.Shortcut) and s.enabled and s.matches(combo)
               for s in host.runtime.services.values()):
            return True, host.on_key(combo)
        if host.runtime.form.events.get("key"):
            result = host.on_key(combo)
            if combo != "tab" and not _for_the_designer(combo):
                return True, result
    if combo == "escape":
        return True, [c for c in (result, stop(d)) if c is not None] or None
    return result is not None, result


#: Commands that edit the design: their keys (Ctrl+Z, Ctrl+V, Delete...) are for the form while it is used.
_NOT_HERE = frozenset(a.id for a in _commands.ACTIONS if a.group == "Edit") - {
    "find_in_project", "replace_in_project", "add_control"}


def allows(action: str) -> bool:
    """Whether the keys of the keymap's ``action`` work while the form in front is being used."""
    namespace, _, name = action.partition("::")
    return namespace == "workspace" and name not in _NOT_HERE


def _for_the_designer(combo: str) -> bool:
    """Whether ``combo`` is of the kind the designer's commands have (Ctrl and another, a function key), and not
    one a form reads (an arrow, a letter, Esc)."""
    *modifiers, last = combo.split("-")
    return any(m in ("ctrl", "alt", "cmd", "super") for m in modifiers) or (last[:1] == "f" and last[1:].isdigit())


def takes_escape(d: "Designer") -> bool:
    """Whether Esc is for the running form, and so does not go back to the design."""
    if _component_view.is_component(d):
        return False
    host = trial(d).host
    return host is not None and (bool(host.runtime.form.events.get("key")) or any(
        isinstance(s, _services.Shortcut) and s.enabled and s.matches("escape")
        for s in host.runtime.services.values()))


def canvas_size(d: "Designer") -> Tuple[float, float]:
    """About how much room the canvas of the document in front has, with the strip of events."""
    from .app import TOOLBAR_HEIGHT

    pane = d.panes.active
    if pane is d.panes.main or pane.docked:
        rect = d.dock_windows.zone_rects().get(pane.place)
        height = rect[3] if rect is not None else d.size[1]
    else:
        height = d.panes.window_size(pane)[1]
    height -= docks.tab_height(pane.place) + (TOOLBAR_HEIGHT if d.prefs.show_toolbar else 0)
    return d.canvas_width(), max(height, 0.0)


def ratio(d: "Designer") -> float:
    """How much of the height the canvas keeps over the strip, which starts with room for a few lines."""
    if d.try_ratio is not None:
        return d.try_ratio
    return min(max(1 - STRIP / max(canvas_size(d)[1], 1.0), 0.5), 0.85)


# -- what is drawn -----------------------------------------------------------------------------------------

def view(d: "Designer", t: Theme) -> Any:
    """The canvas with the running form in the place of its design."""
    found = trial(d)
    found.refresh()
    host = found.host
    assert host is not None and host.window_size is not None
    runtime = host.runtime
    ft = host.resolved_theme()
    width, height = host.window_size
    content = host.draw()
    bar = ui.window_title_bar(host.title, style=surface.frame_style(d), width=width, on_minimize=host.minimize,
                              on_maximize=found.toggle_maximize if host.resizable else None, on_close=found.close,
                              maximized=found._restore is not None, theme=ft)
    client = _core.container(content, width=width, height=height, clip=True, bg=ft.background, color=ft.text)
    below = [_core.space(width=width + 2)]
    if host.resizable:
        below.append(_core.mouse_area(
            _core.container(_icon("move-diagonal-2", size=12, color=t.icon_muted), width=16, height=16, center=True),
            on_press=found.press_grip, on_double_click=found.reset_size, cursor="resize-diagonal-down"))
    sized = _core.column([surface.framed(bar, client, t), _core.row(below), services_tray(d, runtime, width, t)],
                         spacing=0)
    # each run starts clean: what was in the fields and the animations of the one before is not of this one
    fresh = _core.presence(sized, id=f"pyzed-try:{id(d.doc)}", key=host.id, enter=[], exit=[])
    return surface.board(d, fresh, t, on_press=lambda _x, _y: d.focus_canvas(), on_move=found.moved,
                         on_release=found.released)


def services_tray(d: "Designer", runtime: FormRuntime, width: float, t: Theme) -> Any:
    """The non-visual components under the running form, with a light on those doing something."""
    names = [c.name for c in runtime.form.controls if not _components.spec(c.type).visual]
    if not names:
        return None

    def chip(name: str) -> Any:
        control = runtime.form[name]
        spec = _components.spec(control.type)
        service = runtime.services.get(name)
        busy = control.enabled and any(getattr(service, state, False) is True for state in ("running", "busy", "watching"))
        return surface.tray_chip(spec, name, t, muted=not control.enabled, end=_core.container(
            width=7, height=7, radius=4, bg=t.success if busy else alpha(t.text_muted, 0.35)))

    return surface.tray_frame(names, chip, width, t)


def mode_switch(d: "Designer", t: Theme) -> Any:
    """The One size | Several sizes | Try switch at the start of the toolbar."""
    def pick(mode: str) -> Any:
        return start(d) if mode == "try" else _sizes.set_on(d, mode == "several")

    short = d.canvas_width() < NARROW_SWITCH
    options = [("one", tr("One size"), "app-window"), ("several", tr("Several sizes"), "columns-3"),
               ("try", tr("Try"), "play")]
    mode = "try" if active(d) else "several" if _sizes.shown(d.doc) else "one"
    if short:  # no room for the words
        return _core.row([ui.icon_button(icon, lambda v=value: pick(v), selected=value == mode, tooltip=label, theme=t)
                          for value, label, icon in options], spacing=2, align="center")
    return ui.segmented(options, mode, pick, size="sm", theme=t)


def toolbar_tools(d: "Designer", t: Theme) -> List[Any]:
    """What the toolbar has after the switch while something is being tried: how it goes and how to go back."""
    component = _component_view.is_component(d)
    problem = None if component else trial(d).problem
    narrow = d.canvas_width() < NARROW
    if problem is not None:
        text, origin = problem
        state = _core.button(_core.row([
            _icon("circle-x", size=13, color=t.error),
            _core.text(tr("The code has an error"), size=12.5, color=t.error, wrap=False),
        ], spacing=6, align="center"), lambda: d.logs.go_to(origin) if origin else d.edit_whole_file(),
            padding=(3, 6), bg="transparent", hover_bg=t.ghost_hover, radius=t.radius_sm)
        state = ui.tooltip(state, text, position="bottom", theme=t)
    else:
        state = _core.row([_core.container(width=7, height=7, radius=4, bg=t.success),
                           None if narrow else ui.label(tr("Running with your code"), size="sm", wrap=False, theme=t)],
                          spacing=7, align="center")
    back = None
    if not takes_escape(d):
        back = _core.row([ui.kbd("escape", size="xs", theme=t),
                          None if narrow else ui.label(tr("goes back to the design"), size="xs", color="text_muted",
                                                       wrap=False, theme=t)], spacing=6, align="center")

    def tool(icon: str, action: Any, tip: str, command: Optional[str] = None, selected: bool = False) -> Any:
        return ui.icon_button(icon, action, tooltip=tr(tip), selected=selected,
                              keys=_keymap.shown_keys(command) if command else None, theme=t)

    return [
        _core.space(width=10), state, _core.space(width=14), back, _core.space(width="fill"),
        _core.row([
            tool("rotate-ccw", lambda: restart(d), "Start again from the beginning"),
            tool("bug", d.toggle_try_events, "Show the events", selected=d.prefs.try_events),
            tool("external-link", d.run_form, "Run in its own window", "run"),
            tool("code", d.edit_whole_file, "Edit code file", "code_file"),
        ], spacing=2, align="center"),
    ]


def with_events(d: "Designer", canvas: Any, t: Theme) -> Any:
    """``canvas``, where something is being tried, over the strip of its events."""
    if not d.prefs.try_events:
        return canvas
    if _component_view.is_component(d):
        log, name = _component_view.state(d.doc).events, d.doc.scene.name
    else:
        found = trial(d)
        log, name = found.events, d.doc.form.name
        if found.host is not None:
            log.refresh(found.host.runtime.state)
    strip = events_strip(d, log, name, t)
    return ui.split(canvas, strip, vertical=True, ratio=ratio(d), on_resize=d.resize_try_events, min_size=120,
                    min_size_second=STRIP_MIN, theme=t)


def events_strip(d: "Designer", log: EventLog, name: str, t: Theme) -> Any:
    """The events of what is being tried, the newest at the bottom; a line leads to its code."""
    entries = list(log.entries)
    narrow = d.canvas_width() < NARROW
    head = _core.container(_core.row([
        ui.label(tr("Events"), size="sm", weight="semibold", theme=t, wrap=False),
        _core.container(ui.label(tr("what happens while you try it; press one to go to its code"), size="xs",
                                 color="text_muted", wrap=False, theme=t), width="fill", clip=True),
        ui.icon_button("eraser", log.clear, size="sm", tooltip=tr("Clear the events"), disabled=not entries, theme=t),
        ui.icon_button("x", d.toggle_try_events, size="sm", tooltip=tr("Hide the events"), theme=t),
    ], spacing=8, align="center"), padding=(0, 6, 0, spacing.GUTTER), height=30, width="fill", align_y="center")
    if entries:
        rows = _core.virtual_column(len(entries), lambda i: event_row(d, entries[i], t, narrow, i == len(entries) - 1),
                                    item_height=ROW, width="fill")
        body = _core.scrollable(rows, id=f"try-events:{name}", anchor_bottom=True, width="fill", height="fill",
                                scroller=t.scrollbar, scroller_hover=t.scrollbar_hover, scrollbar_width=6)
    else:
        body = _core.container(ui.label(tr("Use it as if it were running: click, type, choose. Each event shows here."),
                                        size="sm", color="text_muted", theme=t), padding=(6, spacing.GUTTER))
    return _core.container(_core.column([head, body], width="fill", height="fill"), width="fill", height="fill",
                           bg=t.panel)


#: The icons of the form's own events.
FORM_ICONS = {"load": "play", "close": "x", "resize": "scaling", "key": "keyboard"}


def event_row(d: "Designer", entry: Entry, t: Theme, narrow: bool = False, last: bool = False) -> Any:
    """A line of the strip: when, which event, the code it ran and what that did."""

    def mono(text: str, color: str, **options: Any) -> Any:
        return _core.text(text, size=12.5, font="mono", color=color, wrap=False, **options)

    if entry.kind == "error":
        icon, tint = "circle-x", t.error
    elif entry.control is not None:
        spec = _components.spec(entry.type)
        icon, tint = spec.icon, _roles.icon_color(spec, t)
    else:
        icon, tint = FORM_ICONS.get(entry.event, "zap"), t.accent
    name = [mono(entry.source if entry.kind == "error" else entry.name, t.text, ellipsis=True)]
    if entry.count > 1:
        name.append(ui.label(f"×{entry.count}", size="xs", color="text_muted", wrap=False, theme=t))
    if entry.kind == "error":
        middle = []
    else:
        ran = mono(f"{entry.handler}()", t.text_accent, ellipsis=True) if entry.handler is not None \
            else mono(tr("raised") if entry.type == "component" else tr("no code"), t.text_muted)
        middle = [_icon("arrow-right", size=12, color=t.icon_muted),
                  _core.container(ran, width="fill:4", clip=True)]
    row = _core.row([
        None if narrow else mono(time.strftime("%H:%M:%S", time.localtime(entry.time)), t.text_muted),
        _icon(icon, size=13, color=tint),
        _core.container(_core.row(name, spacing=6, align="center"), width="fill:4", clip=True),
        *middle,
        _core.container(_outcome(entry, mono, t), width="fill:7", clip=True),
    ], spacing=12, align="center", width="fill")
    button = _core.button(row, lambda: open_entry(d, entry), padding=(0, spacing.GUTTER), width="fill", height=ROW,
                          bg=alpha(t.accent, 0.12) if last else "transparent",
                          hover_bg=alpha(t.accent, 0.18) if last else t.ghost_hover, radius=0)
    whole = _whole_outcome(entry)
    return ui.tooltip(button, whole, position="top", theme=t) if entry.blocked or len(whole) > 32 else button


def _whole_outcome(entry: Entry, limit: int = 12) -> str:
    """All that came of an event, a thing in each line: its row only has room for the start."""
    if entry.error:
        return stuck_text(f"{entry.handler}()") if entry.error == STUCK else entry.error
    lines = [entry.value] if entry.value else []
    lines += [f"{name} = {value}" for name, value in entry.changes]
    lines += entry.output.splitlines()
    if entry.blocked:
        lines.insert(0, tr("The window did not answer meanwhile. Use async def or a Background worker for long work."))
    return "\n".join(lines if len(lines) <= limit else [*lines[:limit], "…"])


def _outcome(entry: Entry, mono: Callable[..., Any], t: Theme) -> Any:
    """What came of an event: its error, or its value, what the code changed and what it printed."""
    if entry.error:
        text = stuck_text(f"{entry.handler}()") if entry.error == STUCK else entry.error
        return mono(text, t.error, ellipsis=True)
    parts: List[Any] = []
    if entry.running:
        parts.append(ui.spinner(size=12, theme=t))
    if entry.value:
        parts.append(mono(entry.value, t.text_muted))
    if entry.changes:
        shown = [f"{name} = {value}" for name, value in entry.changes[:3]]
        if len(entry.changes) > 3:
            shown.append(f"+{len(entry.changes) - 3}")
        parts.append(mono("  ".join(shown), t.text, ellipsis=True))
    if entry.output:
        parts += [_icon("terminal", size=12, color=t.icon_muted),
                  mono(entry.output.splitlines()[-1], t.text_muted, ellipsis=True)]
    if entry.blocked:
        parts += [_icon("snail", size=13, color=t.warning), mono(f"{entry.blocked:.1f} s", t.warning)]
    return _core.row(parts, spacing=10, align="center")


def open_entry(d: "Designer", entry: Entry) -> Any:
    """Press on a line of the strip: the line of its error, or the code of its event (made when it has none)."""
    if entry.origin is not None:
        return open_line(d, entry.origin)
    if entry.kind == "error" or entry.type == "component":
        return d.edit_whole_file()
    if entry.control is not None and d.doc.form.get(entry.control) is None:
        return None  # it was deleted
    return d.edit_event(entry.control, entry.event)


def open_line(d: "Designer", origin: Tuple[str, int]) -> Any:
    """Shows line ``origin`` of a file, in the document's own code when it is there."""
    if str(d.code_file()) == origin[0] or not os.path.isfile(origin[0]):
        return _component_view.open_line(d, origin[1])
    return d.logs.go_to(origin)
