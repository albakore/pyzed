"""What the designer's agent can do: read and change the open form or component, its code, and files.

Every tool here runs on the designer's UI thread (``ui=True``), so it changes the document exactly
like a click would: each change is one undo step, and "Reject" in the agent panel puts the form and
its code back as they were before the agent started (``edits=True``: they never ask, and the read-only
profile leaves them out). Tools that write files on disk are marked ``writes=True`` and ask first (Settings →
AI agents → Ask before writing files), and so does ``screenshot_form`` (``runs=True``) while the form has code
of the agent that you have not seen run.
"""

from __future__ import annotations

import ast
import json
import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Tuple

from .. import anchors as _anchors
from .. import theme as _theme
from ..agents import Image, Tool, file_tools, pyzed_tools, tool
from . import components as _components
from . import layout as _layout
from . import roles as _roles
from . import workspace as _workspace

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

SYSTEM = """\
You are the AI agent of Pyzed Design, the visual designer of Pyzed (a Python GUI library rendered by \
Iced in Rust, with components that look like the Zed editor). You work inside the designer, next to \
the user, on the form or component open in the active tab.

How the designer works:
- A form (.pzform) is a window: controls placed at x/y/width/height in logical pixels, relative to the \
form or to their container. Containers (panel, group, row, column, grid, scroll...) hold children; \
flex and grid containers lay their children out themselves, so x/y only matter in free containers.
- The user can make the window smaller or larger: "anchor" says which edges of its container a control follows \
(["left", "top"] by default; ["left", "top", "right"] stretches a field, ["right", "bottom"] keeps the action in \
its corner, the four fill), or a preset such as "top_wide", "bottom_right" or "full". "layout" has its limits \
({"min_width": 200, "max_width": 480}) and, in a row or column, {"grow": 1}.
- Each control has a type (list them with list_components(kind="designer")), props (see \
describe_component("designer:<type>")), a style and events. An event runs a handler in the form's \
Python module: def <control>_<event>(form, event), where form.<control> reaches any control and \
event.value carries the new value.
- A component (.pzcomp) is a reusable piece designed the same way, with a Python class beside it.

How to work:
- You already know the editor: the Insert panel with every type's props and events, the themes, the pz.ui \
components and Pyzed's best practices are below, and each message ends with a <context> holding the open \
document (its controls and code) and the project. Act on that right away: don't call get_document, \
list_components, describe_component or get_guide for what is already there. Look something up only when \
it is missing (an example to copy, a docs page, a signature of pz.ui you are unsure of).
- Be fast: put independent calls in the same turn, and lay a whole form or group out with one \
add_controls call instead of one add_control per control.
- Build with add_controls / add_control / update_control / remove_controls / set_form; give controls \
meaningful names (email, send_button).
- Design like a senior product designer (the rules are in "Design" below; get_guide("design") has all of \
them): name the job of the form and its one primary action first; use row/column auto layout with gaps and \
padding from the 4 px scale (8, 12, 16, 24), aligned edges and one column for forms; a visible label for every \
input, sentence case, buttons named by their action ("Save changes", never "OK"), the primary at the bottom \
right; theme tokens, never hex colors; and design the empty, loading and error states of every list or request.
- Write logic with wire_event and set_handler (or set_code for the whole module), then check the \
module with validate_code. Keep handlers short and readable.
- To make a new form or component use new_document; it opens in a new tab.
- Look at your work: screenshot_form shows the open form as it runs, also narrower or larger (width, height); fix \
what looks wrong. add_controls, screenshot_form and get_document name what does not fit in a narrow window \
(does_not_fit): anchor what you placed so that nothing is there.
- When the user attaches an image (a mockup, a screenshot of another app), copy its structure, hierarchy \
and spacing with these controls and theme tokens, not its pixel colors or font sizes.
- Be brief in your answers: say what you changed. The user can undo every step or reject all.

Building a whole application:
- A Pyzed app is a uv project (create_project): pyproject.toml with [tool.pyzed] (ui = "ui", main = the \
main form), the forms in ui/ (<name>.pzform + <name>.py handlers), and the logic in src/<package>/ when \
it is a package (handlers import it), or main.py for a simple app. `uv run pyzed run` starts the main form.
- Work on your own from start to end: the user expects a running app, not questions. Make a plan with \
update_plan first (the screens, the backend, the checks) and keep it current as each step starts and ends.
- Build each form with new_document and the control tools, wire the events and write the handlers, put \
reusable logic and data access in the package, add dependencies with add_dependency, save with \
save_document, and check everything with check_project and validate_code.
- Structure it like a senior engineer (get_guide("app-architecture")): models, rules and stores in \
src/<package>/ without pyzed, databases and APIs in adapters behind Protocols, thin handlers that call the \
package, slow work in pz.Worker or Command.perform, settings in pz.Settings, secrets never in code, and tests \
of the package in tests/.
- Then run it: run_app starts the app in its own environment and returns its output and a picture of \
its window. Read the errors and the picture, fix what is wrong and run it again until it starts cleanly \
and looks right. Finish with a short summary of what you built and how to run it.
- Apps written in code (pz.App) are fine too: write them with write_file, check them with validate_code \
and look at them with screenshot. The project then starts from that script: set script = "main.py" in \
[tool.pyzed] so Run, run_app (run_app(form="main.py")) and `uv run pyzed run` start it.
- Never delete files you did not create, such as the project's example form (ui/main.pzform and its \
ui/main.py) or the user's own forms, without asking first: the user may have them open or want them. If one is \
in the way, leave it, or ask; and when you do remove one, say so in your summary.
- For what is not below, Pyzed's own documentation and examples are at hand: get_guide, \
describe_component, read_docs, list_examples and read_example (the Pyzed MCP server).
"""

#: What the designer is, for the agent (how to use it, so it can explain and drive it).
EDITOR_KNOWLEDGE = """Pyzed Design, the editor you are in: a canvas with the open form or component, the Insert panel (types to \
drop) and Layers (the tree of controls) in the side bar, Properties and Events of the selection, a quick bar that \
floats next to it, the code editor (the handlers module, with completion and diagnostics), the Project panel (files, \
dependencies with uv, ruff and ty checks, git), the Motion panel (animations), the Component designer \
(.pzcomp with typed properties), the command palette (Ctrl+Shift+P) and this Agent panel. Tabs hold several \
documents; File > New project creates a uv project.
On the canvas, a double click on a control writes its text in place (Tab goes to the next text, Enter ends) and Enter \
opens the code of its main event. The switch of the toolbar shows One size, Several sizes (Shift+F6: the form narrow \
and large next to the design, a ⚠ over what does not fit) or Try (F6: the form works there with its code and a list \
of its events; Esc goes back). F5 runs it in its own window. While the user is trying a form, what you change shows in \
the running one; if you change its code, it goes back to the design. A folder from somewhere else is in restricted \
mode until the user trusts it: nothing in it runs, so screenshot_form and run_app don't either.
You drive the whole editor: run_command runs what the menus and the command palette do to the design (undo, redo, group the selection in a row, column or grid, bring to front, auto layout, zoom, Several sizes, docks; list_commands lists them), list_tabs / switch_tab / close_tab move between documents, try_form tries the form on the canvas, update_control(animations=[...]) animates a control, and in a component set_component_property, set_component_event and bind_property shape its properties, events and bindings."""


def system_prompt(d: "Designer") -> str:
    """The agent's instructions: how the designer works, how to build apps, the editor itself, and what it
    would otherwise look up on every task (the types, themes, components and best practices)."""
    return f"{SYSTEM}\n{EDITOR_KNOWLEDGE}\n\n{knowledge()}\n"


#: ``knowledge()`` by the number of types (user components registered later change it).
_KNOWLEDGE: Dict[int, str] = {}


def toolbox_catalog() -> str:
    """Every type of the Insert panel in one line: its category, color role (see ``roles``), default size, props (``name=a|b`` for choices,
    ``name:kind=default`` otherwise) and events."""
    lines = []
    for spec in _components.all_components():
        props = []
        for prop in spec.props:
            if prop.kind == "choice" and prop.choices:
                props.append(f"{prop.name}={'|'.join(map(str, prop.choices))}")
                continue
            default = prop.default
            shown = f"={default!r}" if default not in (None, "", [], (), {}) and len(repr(default)) <= 24 else ""
            props.append(f"{prop.name}:{prop.type or prop.kind}{shown}")
        events = ",".join(spec.events)
        width, height = spec.size
        lines.append(f"- {spec.type} ({spec.category}, {_roles.of(spec)}, {width:g}x{height:g}): "
                     f"{', '.join(props) or 'no props'}"
                     + (f"; events {events}" if events else ""))
    return "\n".join(lines)


def knowledge() -> str:
    """What the agent knows without looking it up: the designer's types, the theme names and tokens, the
    ``pz.ui`` components and Pyzed's best practices (built once)."""
    count = len(_components.all_components())
    if count in _KNOWLEDGE:
        return _KNOWLEDGE[count]
    parts = ["# What you already know (no need to look it up)",
             "## The Insert panel: designer types, props and events (every control also has the events "
             f"{', '.join(_components.COMMON_EVENTS)}; the form has {', '.join(_components.FORM_EVENTS)})",
             toolbox_catalog()]
    try:
        from ..mcp import knowledge as _knowledge

        themes = _knowledge.list_themes()
        parts += ["## Themes and color tokens", json.dumps(themes, ensure_ascii=False)]
        groups: Dict[str, List[str]] = {}
        for item in _knowledge.list_components("ui"):
            groups.setdefault(item.get("category") or "Other", []).append(item["name"])
        parts += ["## pz.ui components, by category (describe_component gives a signature)",
                  "\n".join(f"- {cat}: {', '.join(names)}" for cat, names in sorted(groups.items()))]
        parts.append(_knowledge.guide("best-practices"))
    except Exception:  # noqa: BLE001 - the agent can still look these up with its tools
        pass
    _KNOWLEDGE[count] = text = "\n\n".join(parts)
    return text


EXTERNAL = """\
These tools are Pyzed Design itself, the editor the user has open: through them you control it like its \
built-in agent. Work on forms (.pzform) and components (.pzcomp) only with these tools, never by editing \
those files by hand: the user sees every change live in the editor and can undo it. Use your own tools for \
other files and commands. Everything below about the agent applies to you; the tool names are the same.

"""


def external_prompt(d: "Designer") -> str:
    """The instructions handed to an external agent (Claude Code...) with the editor's MCP server."""
    return EXTERNAL + system_prompt(d)


def _doc(d: "Designer") -> Any:
    return d.doc


def _control_info(c: Any) -> Dict[str, Any]:
    info: Dict[str, Any] = {"name": c.name, "type": c.type, "rect": [c.x, c.y, c.width, c.height]}
    if c.parent:
        info["parent"] = c.parent
    if c.props:
        info["props"] = c.props
    if c.events:
        info["events"] = c.events
    if c.style:
        info["style"] = c.style
    if c.layout:
        info["layout"] = c.layout
    if tuple(c.anchor) != ("left", "top"):
        info["anchor"] = list(c.anchor)
    if not c.visible:
        info["visible"] = False
    if not c.enabled:
        info["enabled"] = False
    if getattr(c, "animations", None):
        info["animations"] = c.animations
    return info


def _component_info(doc: Any) -> Dict[str, Any]:
    """A component's properties, events and bindings (nothing for a form)."""
    if not getattr(doc, "is_scene", False):
        return {}
    return {"properties": [{"name": m.name, "type": m.type, "default": m.default_source, "public": m.public,
                            "description": m.description} for m in doc.members],
            "custom_events": doc.custom_events, "bindings": dict(doc.scene.bindings)}


def _misfits(form: Any) -> Dict[str, List[str]]:
    """What does not fit when the window has another size, as the agent reads it: ``{"390x640": [names]}``."""
    from . import sizes

    return {f"{w:g}x{h:g}": names for (w, h), names in sizes.misfits(form).items()}


def _place_in_layout(control: Any, anchor: Any, layout: Optional[Dict[str, Any]]) -> None:
    """Gives a control its anchor (edges or a preset) and the options its parent's layout reads (``None`` removes
    one)."""
    if anchor is not None:
        control.anchor = _anchors.edges(anchor)
    for key, value in (layout or {}).items():
        if value is None:
            control.layout.pop(key, None)
        else:
            control.layout[key] = value


#: Commands of the menus and the palette the agent may run with run_command: editing, arranging and what the
#: editor shows. Left out: files (save_document and new_document do that), running code (run_app, try_form),
#: dialogs that wait for the user, the clipboard and the window itself.
AGENT_COMMANDS = frozenset({
    "undo", "redo", "duplicate", "delete", "select_all", "group_row", "group_column", "group_grid", "group",
    "ungroup", "bring_forward", "send_backward", "bring_to_front", "send_to_back", "auto_layout",
    "convert_to_tabs", "convert_to_spaces", "left_dock", "right_dock", "bottom_dock", "animation_panel", "console",
    "logs", "toolbar", "status_bar", "grid", "snap", "guides", "hidden", "quick_bar", "several_sizes", "zoom_in",
    "zoom_out", "zoom_100", "zoom_fit", "zoom_selection", "reset_layout", "stop", "code_file", "shortcuts",
    "reference",
})


def _check_animations(animations: Any) -> List[Dict[str, Any]]:
    """A control's animations as the agent gives them, checked: each needs a known ``preset`` and trigger."""
    from .. import animation as _animation
    from . import motion as _motion

    if not isinstance(animations, list):
        raise ValueError("animations must be a list of {\"preset\", \"on\", ...}")
    out: List[Dict[str, Any]] = []
    for i, entry in enumerate(animations):
        if not isinstance(entry, dict) or not entry.get("preset"):
            raise ValueError(f"animations[{i}] needs a preset")
        if entry["preset"] not in _animation.PRESETS:
            raise ValueError(f"animations[{i}]: unknown preset {entry['preset']!r}; some are "
                             f"{', '.join(sorted(_animation.PRESETS)[:30])}")
        trigger = str(entry.get("on") or "mount")
        if trigger not in _motion.TRIGGER_LABELS:
            raise ValueError(f"animations[{i}]: unknown trigger {trigger!r}; use {', '.join(_motion.TRIGGER_LABELS)}")
        out.append({**entry, "on": trigger})
    return out


def _tabs(d: "Designer") -> List[Dict[str, Any]]:
    """The open tabs of the main window, as the agent reads them."""
    out = []
    for index, doc in enumerate(d.docs):
        kind = "shader" if getattr(doc, "is_shader", False) else "component" if getattr(doc, "is_scene", False) \
            else "form"
        out.append({"index": index, "name": doc.display_name, "kind": kind,
                    "file": str(doc.path) if getattr(doc, "path", None) else None,
                    "unsaved": bool(getattr(doc, "dirty", False)), "active": index == d.active_doc})
    return out


def _tab_index(d: "Designer", tab: str) -> int:
    """The index of the tab ``tab`` names: its index, its name or its file."""
    tabs = _tabs(d)
    for t in tabs:
        if tab == str(t["index"]) or tab == t["name"] or (t["file"] and Path(t["file"]).name == Path(tab).name
                                                          and (Path(tab).name == tab or str(t["file"]).endswith(tab))):
            return int(t["index"])
    raise ValueError(f"no open tab {tab!r}; the tabs are {[t['name'] for t in tabs]}")


def _scene_doc(d: "Designer") -> Any:
    doc = _doc(d)
    if not getattr(doc, "is_scene", False):
        raise ValueError("the open document is a form; open a component (.pzcomp) first")
    return doc


def _types() -> List[str]:
    return sorted(c.type for c in _components.all_components())


def _check_props(type_: str, props: Dict[str, Any]) -> None:
    spec = _components.get(type_)
    unknown = [k for k in props if spec.prop(k) is None]
    if unknown:
        names = ", ".join(p.name for p in spec.props) or "none"
        raise ValueError(f"{type_} has no prop {', '.join(unknown)}; its props are: {names}")
    theme = _theme.current()
    for key, value in props.items():
        if spec.prop(key).kind == "color" and isinstance(value, str) and value and theme.find_color(value) is None:
            raise ValueError(f"{key}={value!r} is not a color: use '#rrggbb' or a theme token such as text, "
                             "text_muted, accent, success, warning, error, surface or border")


def designer_tools(d: "Designer") -> List[Tool]:
    """The tools of the designer's agent, bound to designer ``d``."""

    @tool(ui=True, title="Reading the open document")
    def get_document() -> Any:
        """The form or component open in the active tab: its settings, every control (name, type, rect,
        parent, props, events, style, anchor), what does not fit in its other sizes, the selection and the
        handlers module."""
        doc = _doc(d)
        f = doc.form
        return {
            "kind": "component" if getattr(doc, "is_scene", False) else "form",
            "file": str(doc.path) if doc.path else None,
            "unsaved": doc.dirty,
            "form": {"name": f.name, "title": f.title, "width": f.width, "height": f.height, "theme": f.theme,
                     "grid": f.grid, "resizable": f.resizable, "sizes": f.sizes, "events": f.events,
                     "style": f.style},
            "does_not_fit": _misfits(f),
            "controls": [_control_info(c) for c in f.controls],
            "selection": list(doc.selection),
            "code": doc.code,
            "open_tabs": [x.display_name for x in d.panes.all_docs()],
            **_component_info(doc),
        }

    @tool(ui=True, edits=True, title="Adding a control")
    def add_control(type: str, name: str = "", parent: str = "", x: float = 16, y: float = 16,  # noqa: A002
                    width: float = 0, height: float = 0, props: Optional[Dict[str, Any]] = None,
                    style: Optional[Dict[str, Any]] = None, anchor: Optional[List[str]] = None,
                    layout: Optional[Dict[str, Any]] = None) -> Any:
        """Places a new control on the open form (or inside the container parent) and returns it.

        type: a type of the Insert panel, e.g. "label", "input", "button", "row", "panel".
        name: the control's name (a Python identifier); a free one is picked when empty.
        parent: the name of a container to put it in ("" for the form).
        x: left edge in pixels, relative to the form or the parent.
        y: top edge in pixels.
        width: 0 keeps the type's default width.
        height: 0 keeps the type's default height.
        props: the type's props, e.g. {"text": "Send", "variant": "solid"}.
        style: CSS-like style, e.g. {"background": "elevated", "radius": 6}.
        anchor: the edges of its container it follows when the window changes size, e.g. ["left", "top", "right"].
        layout: {"min_width", "max_width", "min_height", "max_height"}, and "grow" inside a row or column.
        """
        info = _place(type, name, parent, x, y, width, height, props, style, anchor, layout)
        _doc(d).commit()
        d._selection_changed()
        return info

    def _place(type: str, name: str = "", parent: str = "", x: float = 16, y: float = 16,  # noqa: A002
               width: float = 0, height: float = 0, props: Optional[Dict[str, Any]] = None,
               style: Optional[Dict[str, Any]] = None, anchor: Any = None,
               layout: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        doc = _doc(d)
        if type not in _types():
            raise ValueError(f"unknown type {type!r}; use one of: {', '.join(_types())}")
        if parent and doc.form.get(parent) is None:
            raise ValueError(f"there is no control named {parent!r}")
        if parent and _layout.kind(doc.form[parent]) is None:
            raise ValueError(f"{parent!r} is not a container")
        _check_props(type, props or {})
        _anchors.edges(anchor or ())  # a wrong one raises before anything is placed
        control = doc.add(type, x, y, width or None, height or None, snap=False, parent=parent or None)
        for key, value in (props or {}).items():
            control.props[key] = value
        if style:
            control.style.update(style)
        _place_in_layout(control, anchor, layout)
        if name and name != control.name:
            doc.rename(control.name, name)
        return _control_info(doc.form[doc.selection[0]] if doc.selection else control)

    @tool(ui=True, edits=True, title="Adding controls")
    def add_controls(controls: List[Dict[str, Any]]) -> Any:
        """Places several controls at once (a whole form or group in one call, in order, so a container can be
        the parent of the controls after it) and returns them. One undo step; when one of them is wrong,
        none is added.

        controls: each like add_control's arguments: {"type": "input", "name": "email", "parent": "form_column",
        "x": 16, "y": 48, "width": 240, "props": {"placeholder": "Email"}, "style": {...}, "anchor": ["left",
        "top", "right"], "layout": {...}}.
        """
        if not controls:
            raise ValueError("controls is empty")
        allowed = {"type", "name", "parent", "x", "y", "width", "height", "props", "style", "anchor", "layout"}
        doc = _doc(d)
        mark = doc.history.steps
        placed: List[Dict[str, Any]] = []
        try:
            for i, item in enumerate(controls):
                if not isinstance(item, dict) or not item.get("type"):
                    raise ValueError(f"controls[{i}] needs a type")
                unknown = sorted(set(item) - allowed)
                if unknown:
                    raise ValueError(f"controls[{i}] has unknown keys {unknown}; use {sorted(allowed)}")
                try:
                    placed.append(_place(**item))
                except (ValueError, KeyError, TypeError) as err:
                    raise ValueError(f"controls[{i}] ({item.get('name') or item['type']}): {err}; nothing was "
                                     "added") from None
            doc.commit()
        finally:
            if doc.history.steps > mark:
                doc.history.merge(mark)
                if len(placed) < len(controls):  # a wrong one: the batch goes away, so a retry starts clean
                    doc.undo()
            d._selection_changed()
        doc.select([p["name"] for p in placed])
        d._selection_changed()
        misfits = _misfits(doc.form)
        return {"added": placed, **({"does_not_fit": misfits} if misfits else {})}

    add_controls.schema["properties"]["controls"]["items"] = {
        "type": "object", "required": ["type"],
        "properties": {"type": {"type": "string"}, "name": {"type": "string"}, "parent": {"type": "string"},
                       "x": {"type": "number"}, "y": {"type": "number"}, "width": {"type": "number"},
                       "height": {"type": "number"}, "props": {"type": "object"}, "style": {"type": "object"},
                       "anchor": {"type": "array", "items": {"type": "string"}}, "layout": {"type": "object"}}}

    @tool(ui=True, edits=True, title="Changing a control")
    def update_control(name: str, props: Optional[Dict[str, Any]] = None, style: Optional[Dict[str, Any]] = None,
                       x: Optional[float] = None, y: Optional[float] = None, width: Optional[float] = None,
                       height: Optional[float] = None, new_name: str = "", parent: Optional[str] = None,
                       visible: Optional[bool] = None, enabled: Optional[bool] = None,
                       anchor: Optional[List[str]] = None, layout: Optional[Dict[str, Any]] = None,
                       animations: Optional[List[Dict[str, Any]]] = None) -> Any:
        """Changes a control: some props (others are kept), style and layout keys (null removes one), its rect,
        anchor, name, container, visibility or animations.

        name: the control to change.
        parent: move it into this container ("" moves it to the form).
        anchor: the edges of its container it follows when the window changes size, e.g. ["right", "bottom"].
        layout: {"min_width", "max_width", "min_height", "max_height"}, and "grow" inside a row or column.
        animations: replaces its animations (the Animation section), e.g. [{"preset": "fade_in_up", "on": "mount",
        "duration": 280}, {"preset": "shake", "on": "invalid"}, {"preset": "pulse", "on": "event", "source": "save",
        "event": "click"}]; on is a trigger (mount, hover, press, focus, click, double_click, change, submit,
        invalid, event, manual...); [] removes them.
        """
        doc = _doc(d)
        control = doc.form.get(name)
        if control is None:
            raise ValueError(f"there is no control named {name!r}; the controls are {doc.form.names()}")
        _check_props(control.type, props or {})
        if animations is not None:
            control.animations = _check_animations(animations)
        _place_in_layout(control, anchor, layout)
        control.props.update(props or {})
        for key, value in (style or {}).items():
            if value is None:
                control.style.pop(key, None)
            else:
                control.style[key] = value
        for key, value in (("x", x), ("y", y), ("width", width), ("height", height)):
            if value is not None:
                setattr(control, key, float(value))
        if visible is not None:
            control.visible = visible
        if enabled is not None:
            control.enabled = enabled
        doc.commit()
        if parent is not None and (parent or None) != control.parent:
            if parent and (doc.form.get(parent) is None or _layout.kind(doc.form[parent]) is None):
                raise ValueError(f"{parent!r} is not a container")
            doc.reparent([name], parent or None)
        if new_name and new_name != name:
            name = doc.rename(name, new_name)
        d._selection_changed()
        return _control_info(doc.form[name])

    @tool(ui=True, edits=True, title="Removing controls")
    def remove_controls(names: List[str]) -> Any:
        """Deletes controls (and what is inside them)."""
        doc = _doc(d)
        missing = [n for n in names if doc.form.get(n) is None]
        if missing:
            raise ValueError(f"no control named {', '.join(missing)}")
        doc.select(names)
        removed = doc.delete()
        d._selection_changed()
        return {"removed": removed}

    @tool(ui=True, edits=True, title="Changing the form")
    def set_form(title: Optional[str] = None, width: Optional[float] = None, height: Optional[float] = None,
                 theme: Optional[str] = None, resizable: Optional[bool] = None,
                 style: Optional[Dict[str, Any]] = None, direction: Optional[str] = None,
                 sizes: Optional[List[List[float]]] = None) -> Any:
        """Changes the form's title, size, theme (a built-in theme name), resizability, global style or writing
        direction ("auto", "ltr" or "rtl": a right-to-left form places its controls from the right edge).

        sizes: the other window sizes the designer shows the form in, at most 7, e.g. [[390, 640], [1280, 720]].
        """
        doc = _doc(d)
        for key, value in (("title", title), ("width", width), ("height", height), ("theme", theme),
                           ("resizable", resizable), ("direction", direction)):
            if value is not None:
                doc.set_form(key, float(value) if key in ("width", "height") else value)
        if sizes is not None:
            from .model import clean_sizes

            doc.set_form("sizes", clean_sizes(sizes)[:7])
        if style:
            for key, value in style.items():
                doc.set_style(None, key, value)
        f = doc.form
        return {"title": f.title, "width": f.width, "height": f.height, "theme": f.theme, "direction": f.direction,
                "resizable": f.resizable, "sizes": f.sizes, "does_not_fit": _misfits(f)}

    @tool(ui=True, title="Selecting controls")
    def select_controls(names: List[str]) -> Any:
        """Selects controls on the canvas so the user sees them (an empty list clears the selection)."""
        doc = _doc(d)
        doc.select([n for n in names if doc.form.get(n) is not None])
        d._selection_changed()
        return {"selection": list(doc.selection)}

    @tool(ui=True, edits=True, title="Wiring an event")
    def wire_event(event: str, control: str = "") -> Any:
        """Connects an event of a control (or of the form when control is "") to a handler, creating the stub,
        and returns the handler's name and code. Set its code with set_handler.

        event: e.g. "click", "change", "submit", or a form event: "load", "close", "key", "resize".
        """
        doc = _doc(d)
        target = control or None
        if target and doc.form.get(target) is None:
            raise ValueError(f"there is no control named {control!r}")
        events = doc.events_of(target)
        if event not in events:
            raise ValueError(f"{control or 'the form'} has no event {event!r}; it has {', '.join(events)}")
        handler = doc.wire(target, event)
        d.code_revision += 1
        return {"handler": handler, "code": doc.handler_source(handler)}

    @tool(ui=True, edits=True, title="Writing a handler")
    def set_handler(handler: str, code: str) -> Any:
        """Replaces one handler function in the form's module with code (a complete def, with its decorators
        and docstring)."""
        doc = _doc(d)
        doc.set_handler_source(handler, code)  # raises SyntaxError and changes nothing when invalid
        d.agent.wrote_code(doc)
        _sync_editor(d)
        return {"handler": handler, "ok": True}

    @tool(ui=True, edits=True, title="Writing the module")
    def set_code(code: str) -> Any:
        """Replaces the whole handlers module of the open form (imports, helpers and every handler)."""
        ast.parse(code)
        doc = _doc(d)
        doc.set_code(code)
        d.agent.wrote_code(doc)
        _sync_editor(d)
        return {"ok": True, "lines": code.count("\n") + 1}

    @tool(ui=True, writes=True, title="Creating a document")
    def new_document(kind: str, name: str, folder: str = "", title: str = "") -> Any:
        """Creates a new form or component file next to the open one (or in folder), saves it and opens it in
        a new tab, so add_control and the other tools work on it.

        kind: "form" or "component".
        name: the file and class name, e.g. "login" or "user_card".
        """
        return d.agent.create_document(kind, name, folder, title)

    @tool(ui=True, writes=True, title="Saving")
    def save_document() -> Any:
        """Saves the open document (and its handlers module) to its file."""
        doc = _doc(d)
        if doc.path is None:
            raise ValueError("this document has no file yet; ask the user to save it first")
        d.save()
        return {"saved": str(doc.path)}

    @tool(runs=True, title="Looking at the form")
    def screenshot_form(width: int = 0, height: int = 0) -> Any:
        """A picture of the open form as it looks when it runs (its handlers' load event runs too).

        width: the width of its window, to see it narrower or larger (0: the form's).
        height: the height of its window (0: the form's).
        """
        def start() -> Tuple[str, Callable[[], bytes]]:
            size = (width, height) if width > 0 or height > 0 else None
            return _shot_caption(d.doc, size), screenshot_job(d, size) if size else screenshot_job(d)

        caption, render = d.agent.on_ui(start)
        return [caption, Image(render(), "image/png")]

    @tool(ui=True, title="Reading the project")
    def get_project() -> Any:
        """The open project: its name, folder, main form, forms, dependencies and files (or that there is none)."""
        return project_info(d)

    @tool(writes=True, title="Creating a project")
    def create_project(name: str, folder: str = "", package: bool = True) -> Any:
        """Creates a Pyzed app project with uv (pyproject.toml, ui/ with a main form, src/<package>) and opens it.

        name: the project name, e.g. "notes-app".
        folder: where to create it (default: next to the open project, or the current folder).
        package: True puts the logic in src/<package> (recommended); False makes a main.py app.
        """
        from .. import project as _project

        if _project.find_uv() is None:
            raise RuntimeError("uv is needed to create projects: https://docs.astral.sh/uv/")
        base = Path(folder).expanduser() if folder else d.agent.on_ui(lambda: d.agent.project_root().parent
                                                                         if d.projects.project else
                                                                         _workspace.start_folder())
        target = (base / name).resolve()
        if target.exists() and any(target.iterdir()) and not (target / "pyproject.toml").exists():
            raise FileExistsError(f"{target} is not empty")
        problem = _workspace.check_writable(target)
        if problem is not None:
            raise PermissionError(problem)
        if (target / "pyproject.toml").exists():
            d.trust.need(target)  # someone's project is there already
        from . import trust as _trust

        created = _trust.create(target, lambda: _project.init(target, package=package))
        d.agent.on_ui(lambda: d.projects.open(str(created.root)))
        return d.agent.on_ui(lambda: project_info(d))

    @tool(writes=True, title="Adding a dependency")
    def add_dependency(spec: str, dev: bool = False) -> Any:
        """Adds a package to the open project with uv add (e.g. "httpx", "sqlalchemy>=2").

        dev: a development dependency (tests, tools).
        """
        project = d.agent.on_ui(lambda: d.projects.project)
        if project is None:
            raise ValueError("no project is open; create one with create_project")
        d.trust.need(project.root)
        result = project.add(spec, dev=dev)
        d.agent.on_ui(d.projects.refresh)
        return {"ok": result.ok, "output": result.output[-3000:]}

    @tool(title="Checking the project")
    def check_project() -> Any:
        """Runs ruff on the open project and returns what it reports."""
        project = d.agent.on_ui(lambda: d.projects.project)
        if project is None:
            raise ValueError("no project is open")
        d.trust.need(project.root)
        result = project.check()
        return {"ok": result.ok, "output": result.output[-6000:]}

    @tool(ui=True, title="Opening a file")
    def open_document(path: str) -> Any:
        """Opens a form (.pzform) or component (.pzcomp) of the project in a tab, so the other tools work on it.

        path: relative to the project folder.
        """
        root = d.agent.project_root().resolve()
        target = (root / path).resolve()
        if target != root and root not in target.parents:
            raise PermissionError(f"{path} is outside the project folder")
        if not target.is_file():
            raise FileNotFoundError(path)
        d.open_path(target)
        return {"open": d.doc.display_name}

    @tool(writes=True, title="Running the app")
    def run_app(form: str = "") -> Any:
        """Runs the app the way the user would, in the project's own environment, without showing a window: \
returns what it printed (errors and tracebacks included) and a picture of its window. It runs the files \
on disk, so save_document first. Run it after building or changing an app, fix what it shows, run again.

        form: a .pzform, or a .py script that opens the app, relative to the project folder (default: the \
file the project starts from, its main form or its script, else the open form).
        """
        target, project, note = d.agent.on_ui(lambda: _run_target(d, form))
        result = run_form_check(target, project)
        if note and isinstance(result, list):
            result[0] += f" {note}"
        return result

    @tool(title="Updating the plan")
    def update_plan(steps: List[Dict[str, str]]) -> Any:
        """Shows the plan of a multi-step job (an app, several forms) as a checklist in the Agent panel. \
Call it at the start with every step, and again whenever a step starts or ends.

        steps: every step in order, each {"step": "Build the login form", "status": "pending"}; status is \
pending, in_progress or done.
        """
        clean = _plan_steps(steps)
        left = [s["step"] for s in clean if s["status"] != "done"]
        return {"steps": len(clean), "left": left}

    update_plan.schema["properties"]["steps"]["items"] = {
        "type": "object", "required": ["step", "status"],
        "properties": {"step": {"type": "string"}, "status": {"type": "string", "enum": list(PLAN_STATUSES)}}}
    @tool(ui=True, title="Listing the editor's commands")
    def list_commands() -> Any:
        """The commands of the designer's menus and command palette that run_command takes: id, label, menu,
        key binding, whether it can run now and, for toggles, whether it is on."""
        from . import commands as _commands

        out = []
        for action in _commands.ACTIONS:
            if action.id not in AGENT_COMMANDS:
                continue
            item: Dict[str, Any] = {"id": action.id, "label": action.text, "menu": action.group,
                                    "enabled": bool(action.enabled(d))}
            if action.keys:
                item["keys"] = action.keys
            if action.checked is not None:
                item["on"] = bool(action.checked(d))
            out.append(item)
        return out

    @tool(ui=True, edits=True, title="Running an editor command")
    def run_command(command: str) -> Any:
        """Runs a command of the designer's menus or command palette, as the user would: undo, redo, group the
        selection in a row, column or grid, bring to front, add auto layout, zoom, show or hide a dock, the grid,
        the quick bar, Several sizes... It works on the open document and its selection (select_controls first).

        command: an id of list_commands, e.g. "undo", "group_row", "several_sizes", "zoom_fit".
        """
        from . import commands as _commands

        if command not in AGENT_COMMANDS or command not in _commands.BY_ID:
            raise ValueError(f"unknown command {command!r}; use one of: {', '.join(sorted(AGENT_COMMANDS))}")
        action = _commands.BY_ID[command]
        if not action.enabled(d):
            raise ValueError(f"{action.text} cannot run now (nothing selected, or no form open)")
        d.later(d.run_action(command))
        if command in ("undo", "redo"):
            _sync_editor(d)
        out: Dict[str, Any] = {"ran": command}
        if action.checked is not None:
            out["on"] = bool(action.checked(d))
        if not d.nothing_open and not getattr(d.doc, "is_shader", False):
            out["selection"] = list(d.doc.selection)
        return out

    @tool(ui=True, title="Listing the tabs")
    def list_tabs() -> Any:
        """The documents open in the editor's tabs: index, name, kind (form, component or shader), file,
        whether it has unsaved changes and which one is in front."""
        return _tabs(d)

    @tool(ui=True, title="Switching tabs")
    def switch_tab(tab: str) -> Any:
        """Brings an open tab to the front, so the other tools work on its document.

        tab: its index, name or file, as list_tabs gives them.
        """
        d.select_doc(_tab_index(d, tab))
        return {"active": d.doc.display_name}

    @tool(ui=True, edits=True, title="Closing a tab")
    def close_tab(tab: str = "") -> Any:
        """Closes an open tab (the one in front when tab is ""). A tab with unsaved changes is not closed: save
        it first (save_document), or ask the user.

        tab: its index, name or file, as list_tabs gives them.
        """
        index = _tab_index(d, tab) if tab else d.active_doc
        doc = d.docs[index]
        if getattr(doc, "dirty", False):
            raise ValueError(f"{doc.display_name} has unsaved changes; save it first or ask the user")
        d.later(d.close_doc(index))
        return {"closed": doc.display_name, "tabs": [t["name"] for t in _tabs(d)]}

    @tool(ui=True, runs=True, title="Trying the form on the canvas")
    def try_form(on: bool = True) -> Any:
        """Runs the open form or component on the canvas with its code, so the user (and you, with
        screenshot_form) can use it; on=False goes back to its design. Save nothing first: it runs what is in
        the editor.

        on: True tries it, False ends trying it.
        """
        from . import try_mode

        if on:
            d.later(try_mode.start(d))
        else:
            d.later(try_mode.stop(d))
        return {"trying": try_mode.active(d)}

    @tool(ui=True, edits=True, title="Changing the component's properties")
    def set_component_property(name: str, type: str = "", default: Optional[str] = None,  # noqa: A002
                               public: Optional[bool] = None, description: Optional[str] = None,
                               new_name: str = "", remove: bool = False) -> Any:
        """Adds, changes or removes a property of the open component (.pzcomp): a public one is a prop its
        parent passes, a private one is its state. It is written in the component's class.

        name: the property; a new one is added when the component has none called that.
        type: its Python type: "str", "int", "float", "bool", "Color", "list[str]", "Choice['a', 'b']"...
        default: its default as Python source, e.g. "'Send'", "3", "True", "[]".
        new_name: renames it (its bindings follow).
        remove: removes it.
        """
        doc = _scene_doc(d)
        found = doc.member(name)
        if remove:
            if found is None:
                raise ValueError(f"the component has no property {name!r}")
            doc.remove_member(name)
        else:
            if found is None:
                found = doc.add_member(name, type or "str", public=True if public is None else public,
                                       description=description or "")
                name = found.name
            changes: Dict[str, Any] = {}
            if type and type != found.type:
                changes["type"] = type
            if public is not None:
                changes["public"] = public
            if description is not None:
                changes["description"] = description
            if changes:
                name = doc.update_member(name, **changes)
            if default is not None:
                doc.set_member_source(name, default)
            if new_name and new_name != name:
                name = doc.update_member(name, name=new_name)
        d.agent.wrote_code(doc)
        _sync_editor(d)
        return _component_info(doc)

    @tool(ui=True, edits=True, title="Changing the component's events")
    def set_component_event(name: str, description: Optional[str] = None, new_name: str = "",
                            remove: bool = False) -> Any:
        """Declares, renames or removes an event of the open component, which its parent wires like any
        control's event (the component raises it with self.emit("name", value)).

        name: the event; it is declared when the component has none called that.
        """
        doc = _scene_doc(d)
        events = doc.custom_events
        if remove:
            if name not in events:
                raise ValueError(f"the component has no event {name!r}")
            doc.remove_event(name)
        elif name not in events:
            doc.add_event(name, description or "")
        else:
            doc.update_event(name, new_name=new_name or None, description=description)
        d.agent.wrote_code(doc)
        _sync_editor(d)
        return _component_info(doc)

    @tool(ui=True, edits=True, title="Binding a property")
    def bind_property(control: str, prop: str, expression: str = "") -> Any:
        """Makes a prop of a control inside the open component follow one of its properties (or any Python
        expression of them), so the component shows what its parent passes; "" removes the binding.

        control: a control of the component.
        prop: the control's prop, e.g. "text", "value", "visible".
        expression: e.g. "title", "f'{count} items'", "not loading".
        """
        doc = _scene_doc(d)
        found = doc.form.get(control)
        if found is None:
            raise ValueError(f"there is no control named {control!r}")
        if prop not in ("visible", "enabled") and _components.get(found.type).prop(prop) is None:
            raise ValueError(f"{found.type} has no prop {prop!r}")
        if expression:
            ast.parse(expression, mode="eval")
        doc.set_binding(control, prop, expression or None)
        return {"bindings": dict(doc.scene.bindings)}

    tools = [get_document, add_control, add_controls, update_control, remove_controls, set_form, select_controls, wire_event,
             set_handler, set_code, new_document, save_document, screenshot_form, get_project, create_project,
             add_dependency, check_project, open_document, run_app, update_plan, list_commands, run_command,
             list_tabs, switch_tab, close_tab, try_form, set_component_property, set_component_event,
             bind_property]
    root = d.agent.project_root()
    return tools + pyzed_tools() + file_tools(root)


def project_info(d: "Designer") -> Dict[str, Any]:
    """What the agent knows about the open project (on the UI thread)."""
    project = getattr(d.projects, "project", None)
    if project is None:
        return {"project": None, "folder": str(d.agent.project_root()),
                "note": "No project is open. create_project makes one; forms can also live in this folder."}
    root = Path(project.root)
    files = []
    try:
        from ..agents.tools import walk

        for path in walk(root):
            rel = path.relative_to(root)
            if any(part.startswith(".") for part in rel.parts):
                continue
            files.append(rel.as_posix())
            if len(files) >= 200:
                break
    except OSError:
        pass
    return {
        "project": project.name, "folder": str(root), "version": project.version,
        "environment": project.environment.describe(), "branch": d.projects.branch,
        "main_form": project.main_form.relative_to(root).as_posix() if project.main_form.exists() else None,
        "forms": [p.relative_to(root).as_posix() for p in project.forms()],
        "package": project.src_dir.relative_to(root).as_posix() if project.src_dir else None,
        "dependencies": [str(dep.name) + (" (dev)" if dep.dev else "") for dep in project.dependencies()],
        # an old pyzed-ui or packages not installed: fix them before blaming the forms
        "problems": [problem.message for problem in project.problems()],
        "files": files,
    }


PLAN_STATUSES = ("pending", "in_progress", "done")


def _plan_steps(steps: Any) -> List[Dict[str, str]]:
    """The steps of an ``update_plan`` call, checked: each a ``step`` text and a known ``status``."""
    if not isinstance(steps, list) or not steps:
        raise ValueError("steps must be a non-empty list of {step, status}")
    clean = []
    for item in steps:
        if not isinstance(item, dict) or not str(item.get("step") or "").strip():
            raise ValueError("each step needs a 'step' text")
        status = str(item.get("status") or "pending")
        if status not in PLAN_STATUSES:
            raise ValueError(f"unknown status {status!r}: use pending, in_progress or done")
        clean.append({"step": str(item["step"]).strip(), "status": status})
    return clean


def plan_of(messages: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """The thread's current plan: the steps of its last ``update_plan`` call (empty without one)."""
    for message in reversed(messages):
        content = message.get("content")
        if message.get("role") != "assistant" or not isinstance(content, list):
            continue
        for block in reversed(content):
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use" and block.get("name") == "update_plan":
                steps = (block.get("input") or {}).get("steps")
            elif block.get("type") == "plan":  # an external agent's plan (see acp.ACPAgent)
                steps = block.get("steps")
            else:
                continue
            try:
                return _plan_steps(steps)
            except ValueError:
                return []
    return []


def _run_target(d: "Designer", form: str) -> Tuple[Path, Any, str]:
    """The form ``run_app`` runs, its project and a note on unsaved changes (on the UI thread)."""
    project = getattr(d.projects, "project", None)
    root = d.agent.project_root().resolve()
    if form:
        target = (root / form).resolve()
        if target != root and root not in target.parents:
            raise PermissionError(f"{form} is outside the project folder")
        if not target.is_file():
            raise FileNotFoundError(form)
    elif project is not None and project.startup.is_file():
        target = project.startup.resolve()
    elif d.doc.path is not None and not getattr(d.doc, "is_scene", False):
        target = d.doc.path.resolve()
    else:
        raise ValueError("there is no saved form or script to run: save the open form (save_document), give the "
                         "script that opens the app (form=\"main.py\") or create a project")
    d.trust.need(d.trust.root_of(target))
    if project is not None:
        d.trust.need(project.root)
    unsaved = [x.display_name for x in d.panes.all_docs() if getattr(x, "dirty", False)]
    note = f"Not saved (not included): {', '.join(unsaved)}; save_document saves the open one." if unsaved else ""
    return target, project, note


def run_form_check(path: Path, project: Any = None, *, timeout: float = 240.0) -> Any:
    """Runs the form at ``path`` off-screen in its own process, like ``uv run pyzed run`` would (in the
    project's environment when the designer lacks its dependencies), and returns its output and picture. A
    ``.py`` path is a script that opens the app (``pz.run``), run like ``uv run main.py``."""
    from ..mcp import preview as _preview
    from .model import Form

    size: Optional[Tuple[int, int]] = None
    if path.suffix != ".py":
        form = Form.from_json(path.read_text(encoding="utf-8"))
        size = (int(form.width) or 480, int(form.height) or 320)
    with tempfile.TemporaryDirectory(prefix="pyzed-run-") as tmp:
        script, out = Path(tmp) / "run_app.py", Path(tmp) / "window.png"
        if size is None:
            script = path
        else:
            script.write_text("import pyzed as pz\nfrom pyzed.designer.runtime import open_form\n"
                              f"pz.run(open_form({str(path)!r}))\n", encoding="utf-8")
        python, env = _preview_python(project)
        cwd = project.root if python is not None else path.parent
        if python is None or env is None:  # the designer has what the form needs: run it with this same pyzed
            python, env = _preview.this_python()
        env.update(PYZED_RELOAD="0", PYTHONUNBUFFERED="1")
        env.pop("PYZED_DESIGNER_RUN", None)
        rest = [str(script), str(out), *((str(size[0]), str(size[1])) if size else ())]
        # off-screen first; when the renderer fails (not the form), in a window for a moment
        for window in (False, True):
            cmd = [*python, "-m", "pyzed.mcp.preview", *(["--window"] if window else []), *rest]
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout,
                                        cwd=str(cwd), env=env, stdin=subprocess.DEVNULL,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except subprocess.TimeoutExpired:
                return {"ok": False, "output": f"{path.name} did not start within {timeout:g} seconds"}
            except OSError as err:
                return {"ok": False, "output": f"could not start {path.name}: {err}"}
            output = "\n".join(x for x in (result.stdout.strip(), result.stderr.strip()) if x)[-6000:]
            if result.returncode == 0 and out.is_file():
                break
            log = Path(f"{out}.log")
            output = output or (log.read_text(encoding="utf-8", errors="replace")[-6000:] if log.is_file() else "")
            if window or _form_error(output):
                return {"ok": False, "output": output or f"{path.name} did not start"}
        shown = f" ({size[0]}x{size[1]})" if size else ""
        text = f"{path.name} started{shown}." + (f" Its output:\n{output}" if output else " It printed nothing.")
        return [text, Image(out.read_bytes(), "image/png")]


def _shot_caption(doc: Any, size: Optional[Tuple[int, int]]) -> str:
    """What goes with a screenshot of a form: its size, and what does not fit in the others."""
    form = doc.form
    width, height = _shot_size(form, size)
    misfits = "; ".join(f"in {name}: {', '.join(names)}" for name, names in _misfits(form).items())
    return f"Screenshot of {doc.display_name} ({width}x{height})." + (f" Does not fit {misfits}." if misfits else "")


def _shot_size(form: Any, size: Optional[Tuple[int, int]]) -> Tuple[int, int]:
    """The size of a screenshot: the form's, or the one asked for (a 0 in it is the form's)."""
    from .sizes import bounded

    own = (int(form.width) or 480, int(form.height) or 320)
    if size is None:
        return own
    width, height = bounded((size[0] or own[0], size[1] or own[1]))
    return int(width), int(height)


def screenshot_job(d: "Designer", size: Optional[Tuple[int, int]] = None) -> Callable[[], bytes]:
    """A function that renders the open form (in a window of ``size``) and returns the PNG. Call this on the UI
    thread (it copies the form and its code) and the function it returns in a worker (it takes a few seconds).

    The form runs in its own process: the project's environment when the designer lacks its packages (as
    ``run_app`` does), else this same Pyzed. It is drawn off-screen; when that fails (a driver that cannot
    draw without a window) the form opens in a window for a moment and the window is captured instead."""
    from .model import identifier

    doc = d.doc
    if getattr(doc, "is_scene", False):
        raise ValueError("Screenshots show forms; this tab is a component")
    d.trust.need()  # its code runs
    form = doc.form.copy()
    form.code = None
    data, code = form.to_json(), doc.code
    stem = doc.path.stem if doc.path is not None else identifier(form.name) or "form"
    folder = str(doc.path.resolve().parent if doc.path is not None else d.agent.project_root())
    size = _shot_size(form, size)
    python, env = _preview_python(getattr(d.projects, "project", None))

    def render() -> bytes:
        from ..mcp.preview import render as run

        with tempfile.TemporaryDirectory(prefix="pyzed-shot-") as tmp:
            path = Path(tmp) / f"{stem}.pzform"
            path.write_text(data, encoding="utf-8")
            path.with_suffix(".py").write_text(code, encoding="utf-8")
            script = (f"import sys\nsys.path.insert(0, {folder!r})\nimport pyzed as pz\n"
                      f"from pyzed.designer.runtime import open_form\napp = open_form({str(path)!r})\n"
                      f"app.size = {size!r}\npz.run(app)\n")
            try:
                return run(script, size=size, timeout=SHOT_TIMEOUT, python=python, env=env)
            except RuntimeError as err:
                if _form_error(str(err)):
                    raise  # the form's own error: a window would show the same one
                try:
                    return run(script, size=size, timeout=WINDOW_TIMEOUT, window=True, python=python, env=env)
                except RuntimeError as again:
                    raise RuntimeError(f"{err}\n\nIn a window it failed too: {again}") from None

    return render


#: How long a screenshot may take (the first ``uv run`` of a project installs its packages), and its retry
#: in a window.
SHOT_TIMEOUT = 120.0
WINDOW_TIMEOUT = 60.0


def _preview_python(project: Any) -> Tuple[Optional[List[str]], Optional[Dict[str, str]]]:
    """The interpreter that renders forms: the project's environment through ``uv run`` when the designer
    cannot import its packages (a compiled Pyzed Design...), else this one (``None, None``)."""
    from .. import project as _project

    uv = _project.find_uv() if project is not None and not project.can_run_in_process else None
    if uv is None:
        return None, None
    return [uv, "run", "--project", str(project.root), "python"], _project._clean_env()


def _form_error(message: str) -> bool:
    """Whether a failed screenshot is the form's own fault (a Python error in its code), which a window would
    show the same, rather than the renderer's (a crash, a panic, no answer)."""
    return "Traceback (most recent call last)" in message and "panicked" not in message \
        and "PanicException" not in message


def _sync_editor(d: "Designer") -> None:
    """Shows the agent's code in the code editor when it is open on the changed handler or file."""
    if d.editing is None:
        return
    handler, _ = d.editing
    doc = d.doc
    d.editing = (handler, doc.code if handler == "*" else doc.handler_source(handler))
    d.code_revision += 1


def context_note(d: "Designer") -> str:
    """A short description of where the user is, sent with each message (the agent reads more with tools)."""
    doc = d.doc
    kind = "component" if getattr(doc, "is_scene", False) else "form"
    project = getattr(d.projects, "project", None)
    parts = [f"Project: {project.name} in {project.root}." if project is not None else
             f"No project is open; the folder is {d.agent.project_root()}."]
    projects = d.projects
    parts.append(f"Environment: {projects.environment.describe()}")
    if project is not None and projects.branch:
        parts.append(f"Git branch: {projects.branch}" + (f" (worktree {projects.worktree})." if projects.worktree
                                                          else "."))
    elsewhere = [root.name for root in projects.window if project is None or root != project.root]
    if elsewhere:
        parts.append(f"Also open in this window (not active): {', '.join(elsewhere[:8])}.")
    others = [x.display_name for x in d.panes.all_docs() if x is not doc]
    parts.append(f"Open {kind}: {doc.display_name} ({len(doc.form.controls)} controls"
                 + (f", saved as {doc.path.name}" if doc.path is not None else ", not saved yet") + ").")
    if others:
        parts.append(f"Other tabs: {', '.join(others[:8])}.")
    if doc.selection:
        parts.append(f"Selected: {', '.join(doc.selection[:8])}.")
    if d.editing is not None:
        handler, _ = d.editing
        parts.append("The code editor shows the whole module." if handler == "*"
                     else f"The code editor shows the handler {handler}().")
    return " ".join(parts) + _document_note(doc)


#: How much of the open document goes with each message (more is read with get_document).
NOTE_LIMIT = 12_000


def _document_note(doc: Any) -> str:
    """The open document as the agent would read it with get_document, when it is small enough: its form
    settings, controls and handlers module, so the agent starts working without looking first."""
    f = doc.form
    controls = json.dumps([_control_info(c) for c in f.controls], ensure_ascii=False, separators=(",", ":"),
                          default=str)
    head = (f"\nThe {('component' if getattr(doc, 'is_scene', False) else 'form')}: name {f.name!r}, title "
            f"{f.title!r}, {f.width:g}x{f.height:g}, theme {f.theme!r}, grid {f.grid}.")
    misfits = _misfits(f)
    if misfits:
        head += f" Does not fit in a window of another size: {json.dumps(misfits, ensure_ascii=False)}."
    if len(controls) > NOTE_LIMIT:
        names = ", ".join(f"{c.name} ({c.type})" for c in f.controls[:200])
        return f"{head}\nIts controls (get_document has their props): {names}."
    code = doc.code or ""
    note = f"{head}\nIts controls: {controls}"
    if code.strip() and len(code) + len(controls) <= NOTE_LIMIT:
        note += f"\nIts handlers module:\n```python\n{code}\n```"
    elif code.strip():
        note += f"\nIts handlers module has {code.count(chr(10)) + 1} lines (get_document reads it)."
    return note

