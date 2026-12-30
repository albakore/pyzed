"""What happens while a form or a component is tried on the canvas: each event, the code it ran and what that code did.

``EventLog.run`` calls a handler and notes the properties it changed, what it printed, the error it raised and, when
it went on for a while without returning, for how long it kept the window from answering. A handler that goes on
later (``async def``, a generator) stays marked as running until it ends.

A handler that never returns would freeze the designer with everything that is not saved: ``Watchdog`` stops it.
"""

from __future__ import annotations

import contextlib
import os
import reprlib
import sys
import threading
import time
import traceback
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple

from .model import Control, Form
from .runtime import deferred, handler_traceback

#: What a form or a component holds: ``{(control, property): value}``.
State = Dict[Tuple[str, str], Any]

#: Events that come many at a time (typing, dragging a slider): in a row they are one line, with the last value.
FOLDED = frozenset({"change", "input", "resize", "layout", "seek", "data", "line", "message", "update", "key"})
#: Events so frequent that each has a single line, and only when they have code.
QUIET = frozenset({"tick", "mouse_enter", "mouse_leave", "output", "error_output", "progress"})
#: A handler that keeps the window from answering longer than this (seconds) is worth telling.
SLOW = 0.3
#: How long a handler, and the code file while it loads, may go on before they are stopped.
PATIENCE = 10.0
LOAD_PATIENCE = 60.0
#: What a password shows, whatever it says.
SECRET = "•" * 8

#: The ``error`` of a handler that was stopped because it did not end.
STUCK = "Stuck"

#: The clock of the events (the recordings of the docs have their own, so they come out the same each time).
now: Callable[[], float] = time.time

_repr = reprlib.Repr()
_repr.maxstring = _repr.maxother = 60


class Stuck(BaseException):
    """Raised inside a handler that never ends (it is not an ``Exception``, so ``except Exception`` in the handler
    does not keep it going)."""


class Watchdog:
    """Stops what goes on for too long on the thread that draws the window."""

    def __init__(self) -> None:
        self._ready = threading.Condition()
        self._thread: Optional[threading.Thread] = None
        self._deadline: Optional[float] = None
        self._watched = 0
        self._busy = False

    def call(self, function: Callable[[], Any], seconds: float = PATIENCE) -> Any:
        """Returns ``function()``, or raises ``Stuck`` inside it once ``seconds`` have gone by. (Python code can be
        stopped; a single call that waits, like ``time.sleep``, first has to return.)"""
        if self._busy or threading.current_thread() is not threading.main_thread():
            return function()  # inside another one, or out of the window's thread, where it blocks nothing
        try:
            try:
                self._watch(seconds)
                return function()
            finally:
                self._leave()
        except Stuck:
            self._leave()  # it may have been raised while leaving
            raise

    def _watch(self, seconds: float) -> None:
        with self._ready:
            self._busy = True
            self._watched = threading.get_ident()
            self._deadline = time.monotonic() + seconds
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, name="pyzed-watchdog", daemon=True)
                self._thread.start()
            self._ready.notify()

    def _leave(self) -> None:
        with self._ready:
            if self._busy and self._deadline is None:
                _interrupt(self._watched, None)  # it ended just as it was being stopped
            self._deadline = None
            self._busy = False

    def _run(self) -> None:
        with self._ready:
            while True:
                if self._deadline is None:
                    if not self._ready.wait(30):  # nothing to look after: the next handler starts it again
                        self._thread = None
                        return
                    continue
                left = self._deadline - time.monotonic()
                if left > 0:
                    self._ready.wait(left)
                    continue
                self._deadline = None
                _interrupt(self._watched, Stuck)


def _interrupt(thread: int, error: Optional[type]) -> None:
    """Raises ``error`` in ``thread`` as soon as it runs Python code (``None``: not any more)."""
    try:
        import ctypes

        ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(thread),
                                                   ctypes.py_object(error) if error is not None else None)
    except (ImportError, AttributeError):  # pragma: no cover - a Python without ctypes
        pass


@dataclass
class Entry:
    """One line of the log."""

    #: Who raised it: the control's name, or the form's (the component's).
    source: str
    event: str
    #: The control (``None``: the form or the component itself) and its type.
    control: Optional[str] = None
    type: str = ""  # noqa: A003
    #: The function wired to the event (``None``: it has no code).
    handler: Optional[str] = None
    #: "event", or "error" for one that is not in a handler (the code file).
    kind: str = "event"
    value: str = ""
    time: float = field(default_factory=lambda: now())
    #: How many times it happened in a row.
    count: int = 1
    #: What the handler changed: ``[("status.text", "“Signing in…”")]``.
    changes: List[Tuple[str, str]] = field(default_factory=list)
    output: str = ""
    error: str = ""
    #: The whole traceback, and where in the code it is.
    detail: str = ""
    origin: Optional[Tuple[str, int]] = None
    #: The handler goes on (it is ``async``, a generator or a background worker).
    running: bool = False
    #: The seconds it kept the window from answering, when they were enough to notice.
    blocked: float = 0.0

    @property
    def name(self) -> str:
        """``sign_in.click``"""
        return f"{self.source}.{self.event}"


class _Printed:
    """Copies what is printed while a handler runs."""

    def __init__(self, stream: Any) -> None:
        self.stream = stream
        self.parts: List[str] = []

    def write(self, text: str) -> int:
        self.parts.append(text)
        if self.stream is not None:
            self.stream.write(text)
        return len(text)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.stream, name)


@contextlib.contextmanager
def _printing(entry: Entry) -> Iterator[None]:
    if threading.current_thread() is not threading.main_thread():
        yield  # what other threads print cannot be told apart
        return
    printed = _Printed(sys.stdout)
    try:
        with contextlib.redirect_stdout(printed):  # type: ignore[type-var]
            yield
    finally:
        entry.output = "".join(printed.parts).strip()[:2000]


class EventLog:
    """The events of what is being tried, the newest last."""

    LIMIT = 300

    def __init__(self) -> None:
        self.entries: List[Entry] = []
        self.watchdog = Watchdog()
        #: Goes back to the design (what an ``exit()`` in the code does).
        self.leave: Callable[[], Any] = lambda: None
        #: Called when a control is used: the keyboard is then for what is being tried.
        self.used: Callable[[], Any] = lambda: None
        #: The handlers that go on, and what there was when they started.
        self._running: List[Tuple[Entry, State]] = []
        self._lock = threading.RLock()

    def clear(self) -> None:
        """Forgets every line (a handler still running keeps its own until it ends)."""
        with self._lock:
            self.entries = [entry for entry, _before in self._running]

    def restart(self) -> None:
        """Starts again, also for the handlers that were running."""
        with self._lock:
            self.entries = []
            self._running = []

    # -- writing ---------------------------------------------------------------------------------
    def note(self, source: str, event: str, value: Any = None, *, control: Optional[Control] = None,
             handler: Optional[str] = None) -> Entry:
        """Adds the line of ``event`` of ``source`` (of its ``control``), or counts it in the line it already has
        when it is one that repeats (``FOLDED``, ``QUIET``)."""
        shown = "" if value is None else show(value, secret=control is not None and is_secret(control, None))
        with self._lock:
            entry = self._again(source, event, handler)
            if entry is not None:
                entry.count += 1
                entry.time = now()
                entry.value = shown
                return entry
            entry = Entry(source, event, control.name if control is not None else None,
                          control.type if control is not None else "", handler, value=shown)
            self.entries.append(entry)
            del self.entries[: -self.LIMIT]
            return entry

    def _again(self, source: str, event: str, handler: Optional[str]) -> Optional[Entry]:
        if event in QUIET:
            found = next((e for e in reversed(self.entries)
                          if (e.source, e.event, e.handler) == (source, event, handler)), None)
        elif event in FOLDED and self.entries:
            last = self.entries[-1]
            found = last if (last.source, last.event, last.handler) == (source, event, handler) else None
        else:
            found = None
        return found if found is not None and not found.running else None

    def problem(self, source: str, err: BaseException, file: str = "") -> Entry:
        """Adds the line of an error that is not in a handler: the code file could not be loaded."""
        entry = Entry(source, "", kind="error")
        self._failed(entry, err, file)
        with self._lock:
            last = self.entries[-1] if self.entries else None
            if last is not None and last.kind == "error" and last.error == entry.error:
                last.time, last.detail, last.origin = entry.time, entry.detail, entry.origin
                return last
            self.entries.append(entry)
        return entry

    def changed(self, name: str, prop: str, value: Any) -> None:
        """The user changed ``name.prop``: it is not a change of the handlers that are running."""
        with self._lock:
            for _entry, before in self._running:
                before[(name, prop)] = _copied(value)

    # -- running handlers --------------------------------------------------------------------------
    def run(self, entry: Entry, call: Callable[[], Any], state: Callable[[], State]) -> Any:
        """Returns ``call()``, a handler, with what it did in ``entry``. Its exceptions are noted and raised again
        (not ``Stuck``: the error of the entry is ``STUCK``); what it returns to go on later comes back wrapped, so
        its end is noted too."""
        entry.changes, entry.output, entry.error, entry.detail, entry.origin = [], "", "", "", None
        entry.blocked = 0.0
        before = state()
        started = time.perf_counter()
        here = threading.current_thread() is threading.main_thread()
        if not here:  # a background worker: the window goes on meanwhile
            with self._lock:
                entry.running = True
                self._running.append((entry, before))
        try:
            with _printing(entry):
                result = self.watchdog.call(call)
        except Stuck as err:
            self._failed(entry, err)
            result = None
        except Exception as err:
            self._failed(entry, err)
            raise
        finally:
            seconds = time.perf_counter() - started
            entry.blocked = seconds if here and seconds >= SLOW else 0.0
            self._ended(entry)
            self._settle(entry, before, state())
        if deferred(result):
            with self._lock:
                entry.running = True
                self._running.append((entry, before))
            return self._later(entry, before, result, state)
        return result

    def _later(self, entry: Entry, before: State, result: Any, state: Callable[[], State]) -> Any:
        """``result`` (a coroutine, a generator or an async generator) that notes what it does until its end."""

        @contextlib.contextmanager
        def until_the_end() -> Iterator[None]:
            try:
                yield
            except Exception as err:
                self._failed(entry, err)
                raise
            finally:
                self._ended(entry)
                self._settle(entry, before, state())

        if hasattr(result, "__await__"):
            async def coroutine() -> Any:
                with until_the_end():
                    return await result

            return coroutine()
        if hasattr(result, "__anext__"):
            async def items() -> Any:
                with until_the_end():
                    async for item in result:
                        yield item

            return items()

        def each() -> Iterator[Any]:
            with until_the_end():
                yield from result

        return each()

    def refresh(self, state: Callable[[], State]) -> None:
        """Brings up to date what the handlers that are running have changed so far."""
        if self._running:
            now = state()
            with self._lock:
                for entry, before in self._running:
                    entry.changes = differences(before, now)

    def _ended(self, entry: Entry) -> None:
        with self._lock:
            self._running = [(e, b) for e, b in self._running if e is not entry]
            entry.running = False

    def _settle(self, entry: Entry, before: State, after: State) -> None:
        entry.changes = differences(before, after)
        with self._lock:  # what this one changed is not a change of the others that are running
            for other, theirs in self._running:
                if other is not entry:
                    for key, value in after.items():
                        if key not in before or not _same(before[key], value):
                            theirs[key] = value

    def _failed(self, entry: Entry, err: BaseException, file: str = "") -> None:
        entry.error = STUCK if isinstance(err, Stuck) else f"{type(err).__name__}: {err}"
        entry.detail = handler_traceback(err)
        if isinstance(err, SyntaxError) and err.filename and err.lineno:
            entry.origin = (err.filename, err.lineno)
        else:  # the last line of the user's: the code of a form may not be saved, so its file may not exist
            frames = [f for f in traceback.extract_tb(err.__traceback__) if not f.filename.startswith(_PYZED)]
            own = [f for f in frames if f.filename == file or os.path.isfile(f.filename)] or frames
            if own:
                entry.origin = (own[-1].filename, own[-1].lineno or 1)


#: Where Pyzed is: a line of its code is never where to look first.
_PYZED = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "")


# -- what changed ------------------------------------------------------------------------------------

def form_state(form: Form, errors: Optional[Dict[str, str]] = None) -> State:
    """What ``form`` shows now: its title, where its controls are and their properties, and the validation
    messages on show (``errors``)."""
    out: State = {("form", "title"): form.title}
    for c in form.controls:
        out.update(control_state(c))
    for name, message in (errors or {}).items():
        out[(name, "error")] = message
    return out


def control_state(c: Control) -> State:
    """Where control ``c`` is, whether it shows and works, and its properties."""
    name = c.name
    secret = is_secret(c, None)
    out: State = {(name, "visible"): c.visible, (name, "enabled"): c.enabled, (name, "x"): c.x, (name, "y"): c.y,
                  (name, "width"): c.width, (name, "height"): c.height}
    for prop, value in dict(c.props).items():
        out[(name, prop)] = _Secret(value) if secret and is_secret(c, prop) else _copied(value)
    return out


class _Secret:
    """A value that is compared but never shown."""

    __slots__ = ("value",)

    def __init__(self, value: Any) -> None:
        self.value = value

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _Secret) and self.value == other.value

    __hash__ = None  # type: ignore[assignment]


def is_secret(control: Control, prop: Optional[str]) -> bool:
    """Whether ``prop`` of ``control`` (``None``: what its events say) is a password."""
    return bool(control.props.get("secure")) and prop in (None, "text", "value")


def _copied(value: Any) -> Any:
    """``value``, apart from the original when it is one that is usually changed in place."""
    if isinstance(value, list):
        return list(value)
    if isinstance(value, dict):
        return dict(value)
    return set(value) if isinstance(value, set) else value


def _same(a: Any, b: Any) -> bool:
    if a is b:
        return True
    try:
        return bool(a == b)
    except Exception:  # noqa: BLE001 - arrays and other values that do not compare to one answer
        return False


_PLACE = frozenset({"visible", "enabled", "x", "y", "width", "height"})


def differences(before: State, after: State) -> List[Tuple[str, str]]:
    """What is not in ``after`` as it was in ``before``: ``[("status.text", "“Signing in…”")]``."""
    changed = [(name, prop, value) for (name, prop), value in after.items()
               if (name, prop) not in before or not _same(before[(name, prop)], value)]
    changed.sort(key=lambda c: c[1] in _PLACE)  # first what it says, then where it is and whether it works
    out = [(f"{name}.{prop}", show(value)) for name, prop, value in changed]
    out += [(f"{name}.{prop}", "None") for name, prop in before if prop == "error" and (name, prop) not in after]
    return out


def show(value: Any, *, secret: bool = False) -> str:
    """``value`` in a few words: a text between quotes, the size of a long list, or its ``repr``."""
    if secret or isinstance(value, _Secret):
        return f"“{SECRET}”"
    if isinstance(value, str):
        text = value if len(value) <= 80 else value[:79] + "…"
        return "“" + text.replace("\n", "↵") + "”"
    if isinstance(value, (list, tuple, set, dict)) and len(value) > 4:
        return f"{type(value).__name__}[{len(value)}]"
    try:
        return _repr.repr(value).replace("\n", " ")
    except Exception:  # noqa: BLE001 - an object whose repr fails
        return f"<{type(value).__name__}>"
