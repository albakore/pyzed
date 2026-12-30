"""Writing a text right on the canvas: a double click on a label, a button, a tab... edits what it says.

The control is drawn as always and the text in it turns into a field with the same font, size and color
(``_core.text_edit``), over the hit boxes of the canvas. It finds the text under the pointer
(``_core.text_pick``) in the controls that show several: the title and the message of a callout, the tabs of
a tab bar, the cells of a table. Enter or a click outside ends it, Esc gives it up, and Tab goes on to the next
text, in the same control or in the next one.

While it lasts the quick bar changes for the text's own (``text_bar``): font, size, bold, italic, color,
alignment, translation and data. A label or a button grows with what is written in it until it meets the edge
of what holds it.

What is written goes to the control's property, as an edit of the Properties panel does, in one undo step. A
text that is a translation (``@key``) changes in the file of the language being shown (``catalogs``).
"""

from __future__ import annotations

import itertools
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, NamedTuple, Optional, Tuple

from .. import _core, i18n
from ..theme import Theme, alpha
from . import catalogs
from . import components as _components
from . import layout as _layout
from .binding import translate
from .locale import tr
from .model import Control

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

#: Around the text being edited, and between its key and the text for the ones to pick from: characters that no
#: text has.
START, END, KEY = "\ufdd0", "\ufdd1", "\ufdd2"

#: The properties of each type that are texts it shows, in the order Tab goes through them.
TEXTS: Dict[str, Tuple[str, ...]] = {
    **dict.fromkeys(("label", "heading", "button", "link", "checkbox", "switch", "badge", "chip", "split_button",
                     "status_dot", "pad", "led_button", "markdown"), ("text",)),
    **dict.fromkeys(("panel", "group_box", "card"), ("title",)),
    **dict.fromkeys(("callout", "empty_state"), ("title", "text")),
    **dict.fromkeys(("input", "text_area", "search", "tag_input"), ("text",)),
    **dict.fromkeys(("knob", "fader"), ("caption",)),
    "stat": ("title", "value"),
    "gauge": ("label",),
    "avatar": ("initials",),
    "drop_zone": ("text", "hint"),
}
class Listed(NamedTuple):
    """A property that is a list of texts, one per line."""

    prop: str
    #: What separates the texts of a line (``/`` only ends the name of a folder), and how many of them are texts.
    separator: str = ""
    count: int = 99


#: The controls that show a list of texts, and the property that has it.
LISTS: Dict[str, Listed] = {
    "radio": Listed("options"), "segmented": Listed("options"), "tabs": Listed("tabs"),
    "list_box": Listed("items"), "sortable_list": Listed("items"), "tree": Listed("items", "/"),
    "breadcrumbs": Listed("parts"), "tag_input": Listed("tags"), "stepper": Listed("steps", ",", 2),
    "timeline": Listed("items", ",", 3), "table": Listed("data", ","), "description_list": Listed("items", ":"),
}
#: Properties that are texts by name, for the controls of a project or a plugin.
NAMES = ("text", "title", "label", "caption", "heading", "message", "description", "subtitle", "content")
#: The controls whose empty box shows a hint instead of the text.
FIELDS = frozenset({"input", "text_area", "search", "tag_input"})
#: Where Shift+Enter starts a line, and where Enter alone does.
SHIFT_LINES = frozenset({"label", "heading", "callout", "empty_state"})
ENTER_LINES = frozenset({"markdown", "text_area"})
#: Boxes whose title is optional.
TITLED = frozenset({"panel", "card", "group_box"})
#: Controls that may be filled with the accent, where a selection of that color would not be seen.
FILLED = frozenset({"button", "split_button", "badge", "chip", "avatar", "pad", "led_button", "segmented", "stepper"})
#: The controls that grow with their text.
GROWING = frozenset({"label", "heading", "button", "link", "checkbox", "switch", "badge", "chip", "split_button",
                     "status_dot"})

_serial = itertools.count(1)


class Spot(NamedTuple):
    """A text of a control that can be written: its property and, in a list, which part of it."""

    prop: str
    part: Optional[int] = None


# -- the texts of a control ---------------------------------------------------------------------------------

def _rows(raw: Any) -> List[str]:
    return raw.split("\n") if isinstance(raw, str) else [str(v) for v in raw or ()]


def _spans(raw: Any, listed: Listed) -> List[Tuple[int, int, int]]:
    """Where each text of a list is: ``(line, start, end)``."""
    out = []
    for n, line in enumerate(_rows(raw)):
        if listed.separator == ":":
            parts = line.split(":", 1)
        elif listed.separator == "/":
            parts = [line.rstrip(" \t/")]
        elif listed.separator:
            parts = re.split(rf"(?<!\\){listed.separator}", line)
        else:
            parts = [line]
        at = 0
        for part in parts[:listed.count]:
            if part.strip():
                start = at + len(part) - len(part.lstrip())
                out.append((n, start, start + len(part.strip())))
            at += len(part) + 1
    return out


def _part(raw: Any, listed: Listed, part: int) -> str:
    spans = _spans(raw, listed)
    if part >= len(spans):
        return ""
    line, start, end = spans[part]
    text = _rows(raw)[line][start:end]
    return text.replace("\\,", ",") if listed.separator == "," else text


def _path(rows: List[str], line: int) -> str:
    """The path of an item of a tree, which is how its other properties name it."""
    names: List[str] = []
    depth = None
    for row in reversed(rows[:line + 1]):
        indent = len(row.expandtabs(2)) - len(row.expandtabs(2).lstrip())
        if row.strip() and (depth is None or indent < depth):
            depth = indent
            names.append(row.strip(" \t/"))
    return "/".join(reversed(names))


def _with_part(props: Dict[str, Any], listed: Listed, part: int, text: str) -> Dict[str, Any]:
    """What changes in ``props`` when a text of a list is ``text``: the list (as it was, a text or a list) and what
    names the item by its text: the one selected, the ones open in a tree, the column that sorts a table."""
    raw = props.get(listed.prop)
    before = _part(raw, listed, part)
    line, start, end = _spans(raw, listed)[part]
    rows = _rows(raw)
    text = text.replace("\n", " ").strip()
    written = {",": text.replace(",", "\\,"), ":": text.replace(":", "") if start == 0 else text}.get(
        listed.separator, text)
    changed = [*rows[:line], rows[line][:start] + written + rows[line][end:], *rows[line + 1:]]
    out = {listed.prop: "\n".join(changed) if isinstance(raw, str) else changed}
    if listed.separator == "/":
        old, new = _path(rows, line), _path(changed, line)

        def renamed(path: str) -> str:
            return new + path[len(old):] if path == old or path.startswith(old + "/") else path

        for name in ("selected", "expanded"):
            value = props.get(name)
            if value:
                paths = [renamed(path) for path in _rows(value)]
                out[name] = "\n".join(paths) if isinstance(value, str) else paths
    else:
        for name in ("selected", "sort_by"):
            if name in props and props[name] == before:
                out[name] = text
    return out


def _prop(c: Control, name: str) -> Any:
    prop = _components.spec(c.type).prop(name)
    return c.props.get(name, prop.default if prop is not None else None)


def _all_props(c: Control) -> Dict[str, Any]:
    return {**{prop.name: prop.default for prop in _components.spec(c.type).props}, **c.props}


def spots(c: Control) -> List[Spot]:
    """The texts of ``c`` that can be written on the canvas, in the order Tab goes through them."""
    spec = _components.spec(c.type)
    out: List[Spot] = []
    names = TEXTS.get(c.type)
    if names is None and c.type not in LISTS and spec.visual:  # a control of the project: the texts that look like it
        names = tuple(p.name for p in spec.props if p.kind in ("text", "multiline") and p.name in NAMES)
    for name in names or ():
        prop = spec.prop(name)
        if prop is not None and prop.kind in ("text", "multiline"):
            out.append(Spot("placeholder" if c.type in FIELDS and not _prop(c, name) else name))
    if c.type in LISTS:
        listed = LISTS[c.type]
        out[:0] = [Spot(listed.prop, n) for n in range(len(_spans(_prop(c, listed.prop), listed)))]
    return out


def read(c: Control, spot: Spot) -> str:
    """The text at ``spot`` as it is saved."""
    raw = _prop(c, spot.prop)
    if spot.part is None:
        return "" if raw is None else str(raw)
    return _part(raw, LISTS[c.type], spot.part)


def key_of(value: str) -> Optional[str]:
    """The translation key of a saved text (``"@login.title"``), or ``None``."""
    return value[1:].strip() or None if value.startswith("@") and not value.startswith("@@") else None


# -- the edit under way -------------------------------------------------------------------------------------

class Edit:
    """The text being written, and what it was before."""

    def __init__(self, d: "Designer", control: Optional[str], spot: Optional[Spot], at: Tuple[float, float]) -> None:
        self.doc = d.doc
        #: The control, or ``None`` for the title of the form.
        self.control = control
        #: ``None`` until the text under the pointer is found.
        self.spot = spot
        self.at = at
        self.id = f"text-{next(_serial)}"
        self.before = d.doc.history.snapshot
        self.dirty = d.doc.dirty
        self.saved = ""  # the property when the edit began
        self.text = ""  # and what is written now
        self.rect: Tuple[float, ...] = ()
        #: The file, language, key and text of a translation.
        self.file: Optional[Tuple[Path, str, str, str]] = None


class TextEditor:
    """Edits texts on the canvas of designer ``d``."""

    def __init__(self, designer: "Designer") -> None:
        self.d = designer
        self.edit: Optional[Edit] = None
        #: The control and the text to go on with when a language is chosen for it.
        self.waiting: Tuple[Optional[str], Optional[Spot]] = (None, None)

    @property
    def active(self) -> bool:
        """Whether a text of the document shown is being written."""
        return self.edit is not None and self.edit.doc is self.d.doc

    def on(self, name: Optional[str]) -> Optional[Edit]:
        """The edit under way when it is of the control ``name`` (``None``: of the form's title)."""
        return self.edit if self.active and self.edit is not None and self.edit.control == name else None

    @property
    def control(self) -> Optional[Control]:
        """The control whose text is being written."""
        edit = self.edit
        return edit.doc.form.get(edit.control) if self.active and edit is not None and edit.control else None

    # -- beginning and ending --------------------------------------------------------------------
    def open(self, name: Optional[str], at: Optional[Tuple[float, float]] = None, spot: Optional[Spot] = None) -> bool:
        """Starts writing a text of the control ``name``, or the title of the form without a name: ``spot``, the
        one closest to ``at`` (in the control's coordinates) or the first. Returns whether it has any."""
        self.finish()
        d = self.d
        if name is not None:
            c = d.doc.form.get(name)
            found = spots(c) if c is not None and not c.locked and d.on_canvas(c) else []
            if not found:
                return False
            assert c is not None
            if at is not None and c.type in TITLED and not read(c, found[0]):
                return False  # a double click on a box without a title is not on its title
            if spot is None and (at is None or len(found) == 1) and (c.type in TEXTS or c.type in LISTS):
                spot = found[0]  # those of a project's own controls are looked for: they may not show them
            if d.doc.selection != [name]:
                d.doc.select(name)
        else:
            spot = Spot("title")
            d.doc.select(None)
        d._selection_changed()
        d.drag = None
        d.focus = "text"
        self.edit = Edit(d, name, spot, at or (0.0, 0.0))
        if spot is not None:
            self._begin(spot)
        return True

    def _begin(self, spot: Spot) -> None:
        """The text to write is known: notes what it is now."""
        edit = self.edit
        assert edit is not None
        c = self.control
        edit.spot = spot
        edit.saved = read(c, spot) if c is not None else str(edit.doc.form.title)
        if c is not None:
            edit.rect = c.rect
        edit.text = edit.saved
        key = key_of(edit.saved) if spot.part is None else None
        if key is not None:  # the text of the language shown, in its file
            language = self.d.preview_language or i18n.language()
            found = catalogs.find(edit.doc.path, key, language)
            if found is not None:
                edit.text = translate(edit.saved, language)
                edit.file = (*found, key, edit.text)
        elif spot.part is None:
            edit.text = translate(edit.saved)  # "@@" is a "@"
        edit.doc.history.merge(edit.doc.history.steps)  # what is written now is a step of its own

    def pick(self, key: str) -> Any:
        """The text under the pointer was found: its number in ``spots``, or ``""`` when the control does not
        draw any of them, and then its code opens."""
        edit, c = self.edit, self.control
        if edit is None or c is None or edit.spot is not None:
            return None
        found = spots(c)
        if not key.isdigit() or int(key) >= len(found):
            if c.type in TEXTS:
                return self._begin(found[-1])
            self.edit = None
            self.d.focus = "canvas"
            return self.d.open_default_event(c.name)
        self._begin(found[int(key)])
        return None

    def finish(self) -> None:
        """Ends the edit with what is written."""
        edit, self.edit = self.edit, None
        if edit is None:
            return
        if self.d.focus == "text":
            self.d.focus = "canvas"
        self.d.quick_menu = None
        edit.doc.history.merge(edit.doc.history.steps)
        if edit.file is not None:
            file, _language, key, before = edit.file
            if edit.text != before:
                self._save(file, key, edit.text)

    def _save(self, file: Path, key: str, text: str) -> None:
        try:
            catalogs.put(file, key, text)
        except (OSError, ValueError) as err:
            self.d.notify(tr("The translation could not be saved: {error}", error=str(err)), kind="error")
        else:
            self.d.notify(tr("Translation saved in {file}", file=f"{file.parent.name}/{file.name}"), kind="success")

    def cancel(self) -> None:
        """Ends the edit with everything as it was."""
        edit, self.edit = self.edit, None
        if edit is None:
            return
        if self.d.focus == "text":
            self.d.focus = "canvas"
        self.d.quick_menu = None
        if edit.file is not None:
            _file, language, key, before = edit.file
            i18n.add(language, {key: before})
        if edit.doc.rewind(edit.before):
            edit.doc.dirty = edit.dirty

    def escape(self) -> None:
        """Esc: closes the color picker over the text, or gives the edit up."""
        if self.d.color_picker is not None:
            self.d.color_picker = None
        else:
            self.cancel()

    def next(self, back: bool = False) -> None:
        """Goes on to the next text (or the one before): in the control, or in the next one that has any."""
        edit, c = self.edit, self.control
        if edit is None or edit.spot is None:
            return
        self.finish()
        step = -1 if back else 1
        form = edit.doc.form
        if c is not None:
            found = spots(c)
            index = next((n for n, spot in enumerate(found) if spot == edit.spot), -1)
            if index < 0:  # an empty box that has a text now, or the other way round
                index = len(found) - 1
            if 0 <= index + step < len(found):
                self.open(c.name, spot=found[index + step])
                return
        names = [other.name for other, _depth in form.walk() if _components.spec(other.type).visual]
        start = names.index(c.name) if c is not None else (len(names) if back else -1)
        order = names[start + 1:] if not back else names[:start][::-1]
        for name in order:
            other = form.get(name)
            found = spots(other) if other is not None else []
            if found and self.open(name, spot=found[-1 if back else 0]):
                return

    # -- writing ---------------------------------------------------------------------------------
    @property
    def _group(self) -> str:
        assert self.edit is not None
        return f"text:{self.edit.id}"

    def write(self, text: str) -> None:
        """The text says ``text`` now."""
        edit = self.edit
        if edit is None or edit.spot is None or (edit.control is not None and self.control is None):
            return
        edit.text = text
        if edit.file is not None:
            i18n.add(edit.file[1], {edit.file[2]: text})
            return
        c = self.control
        spot = edit.spot
        if spot.part is None:
            # On the canvas an @ is just an @, unless it names a text that exists.
            values = {spot.prop: f"@{text}" if text.startswith("@") and not i18n.has(text[1:].strip()) else text}
        elif c is not None and text.strip():
            values = _with_part(_all_props(c), LISTS[c.type], spot.part, text)
        else:  # an item without a name is not one: it stays as it was until it has another
            return
        edit.doc.set_text(edit.control, values, group=self._group)

    def make_room(self, wide: float, tall: float) -> Any:
        """The text needs ``wide`` more pixels on one line and ``tall`` more in height than it has (or has them to
        spare): a label grows with it, first sideways, up to the edge of what holds it, and then down."""
        edit, c = self.edit, self.control
        if edit is None or c is None or not edit.rect or c.type not in GROWING:
            return _core.UNCHANGED
        x0, _y0, w0, h0 = edit.rect
        rects = self.d.rects
        shown = rects.get(c.name)
        if shown is None or abs(shown[2] - c.width) > 0.5:  # the container decides its width
            wide = 0.0
        align = c.props.get("align", "left")
        if edit.doc.form.direction == "rtl":  # it reads from the right, so that is its side
            align = {"left": "right", "right": "left"}.get(align, align)
        room = self._room(c, align)
        width = min(max(c.width + _up(wide), w0), max(room, w0))
        height = c.height
        if abs(width - c.width) < 0.5:
            width = c.width
            if shown is not None and abs(shown[3] - c.height) <= 0.5:
                height = max(c.height + _up(tall), h0)
        if width == c.width and height == c.height:
            return _core.UNCHANGED
        x = {"center": x0 + (w0 - width) / 2, "right": x0 + w0 - width}.get(align, x0)
        edit.doc.set_text(c.name, {}, (round(x), c.y, width, height), group=self._group)
        return None

    def _room(self, c: Control, align: str) -> float:
        """How wide ``c`` can get before it leaves what holds it."""
        assert self.edit is not None
        form = self.edit.doc.form
        parent = form.get(c.parent) if c.parent else None
        whole = parent.width if parent is not None else form.width
        x, _y, w, _h = self.edit.rect
        left, right = x, whole - x - w
        if parent is not None and _layout.kind(parent) in ("flex", "grid"):
            return whole
        return w + {"center": 2 * min(left, right), "right": left}.get(align, right)

    # -- drawing ---------------------------------------------------------------------------------
    def marked(self, c: Control) -> Dict[str, Any]:
        """The properties of ``c`` with the marks around the text being written, or around each one that could be."""
        edit = self.edit
        assert edit is not None
        if edit.spot is not None:
            spot = edit.spot
            if c.type in FIELDS and spot.part is None:  # over the empty box, where its hint goes
                return {"text": "", "placeholder": f"{START}{edit.text}{END}"}
            return self._mark(c, {spot: f"{START}{{}}{END}"})
        return self._mark(c, {spot: f"{START}{n}{KEY}{{}}{END}" for n, spot in enumerate(spots(c))
                              if read(c, spot) or c.type in TEXTS})

    def _mark(self, c: Control, marks: Dict[Spot, str]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        props = _all_props(c)
        for spot, mark in marks.items():
            if spot.part is None:
                out[spot.prop] = mark.format(translate(read(c, spot), self.d.preview_language))
            else:
                changed = _with_part(props, LISTS[c.type], spot.part, mark.format(read(c, spot)))
                props.update(changed)
                out.update(changed)
        if c.type == "tree" and self.edit is not None and self.edit.spot is not None:  # the item is seen
            raw = props["items"]
            path = _path(_rows(raw), _spans(raw, LISTS["tree"])[self.edit.spot.part or 0][0]).split("/")
            opened = ["/".join(path[:n]) for n in range(1, len(path))]
            out["expanded"] = "\n".join([*_rows(props["expanded"]), *opened])
        return out

    def wrap(self, c: Control, widget: Any, t: Theme, ft: Theme, rect: Tuple[float, ...]) -> Any:
        """``widget``, the control ``c`` drawn with its marks, as something that can be written in. ``t`` is the
        designer's theme and ``ft`` the form's."""
        edit = self.edit
        assert edit is not None
        if edit.spot is None:
            return _core.text_pick(widget, edit.at, id=edit.id, on_pick=self.pick)
        if c.type == "markdown":  # its source, in its place
            widget = _core.container(
                _core.text(f"{START}{edit.text}{END}", font="mono", size=12.5, color=ft.text, width="fill"),
                width=rect[2], height=rect[3], padding=8, bg=ft.surface, radius=ft.radius_sm)
        own = c.type in FIELDS and edit.spot.part is None and edit.spot.prop == "text"
        accent = None if c.type in FILLED or c.style.get("bg") else alpha(t.accent, 0.35)
        return self._field(widget, ft, selection_color=accent, color=ft.text if own else None,
                           tight=len(spots(c)) > 1 or _layout.kind(c) is not None,
                           lines="enter" if c.type in ENTER_LINES else "shift" if c.type in SHIFT_LINES
                           and edit.spot.part is None else "one",
                           on_room=self.make_room if c.type in GROWING else None)

    def _field(self, widget: Any, ft: Theme, **options: Any) -> Any:
        edit = self.edit
        assert edit is not None
        return _core.text_edit(
            widget, edit.text, id=edit.id, cover=ft.surface,
            on_change=self.write, on_submit=self.finish, on_cancel=self.escape, on_blur=self.finish, on_next=self.next,
            **options)

    def title(self, bar: Any, t: Theme, ft: Theme) -> Any:
        """The title bar of the form, with its title being written."""
        return self._field(bar, ft, selection_color=alpha(t.accent, 0.35), lines="one")

    # -- the keyboard ----------------------------------------------------------------------------
    def on_key(self, keys: str) -> bool:
        """The keys the text itself has no use for: bold, italic, and Esc before the text is there."""
        if keys == "ctrl-b":
            self.toggle_bold()
        elif keys == "ctrl-i":
            self.toggle_italic()
        elif keys == "escape":
            self.escape()
        else:
            return False
        return True

    # -- the look of the text --------------------------------------------------------------------
    def set_style(self, key: str, value: Any) -> None:
        """Changes the style property ``key`` of the control whose text is being written; ``None`` removes it."""
        self.d.quick_menu = None
        if self.control is not None:
            self.d.doc.set_style(self.control.name, key, value)

    @property
    def bold(self) -> bool:
        """Whether the text is drawn bold."""
        c = self.control
        return c is not None and str(c.style.get("weight") or own_weight(c)) in BOLD

    @property
    def italic(self) -> bool:
        """Whether the text is drawn in italics."""
        return self.control is not None and self.control.style.get("italic") in (True, "on")

    def toggle_bold(self) -> None:
        """Makes the text bold, or not."""
        c = self.control
        if c is None:
            return
        own = own_weight(c)
        if self.bold:
            self.set_style("weight", "normal" if own in BOLD else None)
        else:
            self.set_style("weight", None if own in BOLD else "bold")

    def toggle_italic(self) -> None:
        """Puts the text in italics, or not."""
        self.set_style("italic", None if self.italic else True)

    # -- translating -----------------------------------------------------------------------------
    @property
    def key(self) -> Optional[str]:
        """The translation key of the text being written, if it has one."""
        edit = self.edit
        if edit is None or edit.spot is None or edit.spot.part is not None:
            return None
        c = self.control
        return key_of(read(c, edit.spot) if c is not None else str(edit.doc.form.title))

    def make_translatable(self) -> None:
        """Moves the text to the translation files of the form, under a key of its own, and goes on writing it
        there."""
        edit, d = self.edit, self.d
        d.quick_menu = None
        if edit is None or edit.spot is None or self.key is not None or not edit.text.strip():
            return
        path = edit.doc.path
        if path is None:
            d.notify(tr("Save the form first: its translations go in files next to it"))
            return
        c, spot, text = self.control, edit.spot, edit.text
        name = f"{edit.doc.form.name}.{c.name if c is not None else 'title'}"
        key = catalogs.free_key(path, name.lower() if c is None or spot.prop in ("text", "title")
                                else f"{name}.{spot.prop}".lower())
        try:
            files = catalogs.add(path, key, text, d.preview_language)
        except (OSError, ValueError) as err:
            d.notify(tr("The translation could not be saved: {error}", error=str(err)), kind="error")
            return
        edit.doc.set_text(edit.control, {spot.prop: f"@{key}"})
        d.notify(tr("The text is @{name} in {files}", name=key, files=", ".join(f.name for f in files)), kind="success")
        self.open(edit.control, spot=spot)

    def translate_to(self, language: str) -> Any:
        """Shows the form in ``language`` and goes on writing the text in it: its file is made with the first text
        written."""
        edit = self.edit
        control, spot = (edit.control, edit.spot) if edit is not None else self.waiting
        self.finish()
        self.d.dialog = None
        self.d.preview_language = language
        self.open(control, spot=spot)
        return _core.Command.focus("canvas")

    def choose_language(self) -> Any:
        """Opens the list of languages, to write the text in one that the form does not have yet."""
        from .dialogs import PICKER_ID

        edit = self.edit
        if edit is None:
            return None
        self.waiting = (edit.control, edit.spot)
        self.finish()  # the keyboard is for the list meanwhile
        self.d.open_dialog_named("add_language")
        return _core.Command.focus(PICKER_ID)

    def stop_translating(self) -> None:
        """Leaves the text as it is shown, without its key (the files keep it)."""
        edit = self.edit
        if edit is None or edit.spot is None or self.key is None:
            return
        text, spot, control = edit.text, edit.spot, edit.control
        self.finish()
        self.d.doc.set_text(control, {spot.prop: f"@{text}" if text.startswith("@") else text})
        self.open(control, spot=spot)


BOLD = frozenset({"semibold", "bold", "black"})


def own_weight(c: Control) -> str:
    """The weight the control gives its text when its style has none."""
    if c.type in ("heading", "panel", "card", "group_box"):
        return "semibold"
    return str(c.props.get("weight") or "normal")


def _up(value: float) -> float:
    """``value`` in whole pixels, away from zero."""
    return float(int(value) + (1 if value > int(value) else 0))
