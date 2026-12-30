"""Ready-made tools: what an agent needs to know Pyzed, and to work with files in a project.

``pyzed_tools()`` are the tools of the Pyzed MCP server (components, icons, themes, docs, examples,
generators, checks and screenshots), without needing the MCP SDK. ``file_tools(root)`` read, search
and write files, never outside ``root``.
"""

from __future__ import annotations

import fnmatch
import json
import os
from pathlib import Path
from typing import Any, Collection, Dict, Iterator, List, Optional, Sequence, Union

from .agent import Image, Tool, tool

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "target", "__pycache__", "dist", "build", ".ruff_cache"}
#: Bytes of a file ``read_file`` returns at most.
READ_LIMIT = 200_000


def pyzed_tools(*, screenshots: bool = True) -> List[Tool]:
    """Knowledge, generator, checking and screenshot tools about Pyzed (the Pyzed MCP server's tools; they
    change nothing). ``screenshots=False`` leaves out ``screenshot``, which runs the code it is given."""
    from ..mcp import knowledge, scaffold, validate

    @tool(title="Reading a Pyzed guide")
    def get_guide(topic: str = "overview", lang: str = "en") -> str:
        """How Pyzed works.

        topic: "overview" (architecture, API layers, components, designer), "best-practices", "design" (UI/UX rules), "app-architecture" (structuring large apps), "cookbook" (runnable recipes) or a topic of list_guides ("games", "shaders", "animation"...).
        lang: "en" or "es".
        """
        return knowledge.guide(topic, lang)

    @tool(title="Planning an app")
    def plan_app(description: str) -> Any:
        """Where to start for an app or screen: the closest blocks and examples, the components and guide topics it needs, the docs to read and the steps to build it. Call it first.

        description: what the user asked for, in their words.
        """
        return knowledge.plan(description)

    @tool(title="Listing the guides")
    def list_guides() -> Any:
        """Every topic get_guide takes, with what it covers."""
        return knowledge.guides()

    @tool(title="Searching the reference")
    def search_reference(query: str, lang: str = "en", limit: int = 20) -> Any:
        """Searches Pyzed's whole reference (widgets, components, classes, functions, modules, designer controls).

        query: words to look for; returns the ids read_reference takes.
        """
        return knowledge.search_reference(query, lang, limit)

    @tool(title="Reading the reference")
    def read_reference(name: str, lang: str = "en") -> Any:
        """The reference page of anything in Pyzed: signature, description, parameters and members.

        name: "pz.shader", "pyzed.game.vector", "ui.virtual_list", "App"...
        """
        return knowledge.read_reference(name, lang)

    @tool(title="Reading the editor's key bindings")
    def editor_keymap() -> Any:
        """The default key bindings of Pyzed's code editor (ui.editor), by action, and how to change them."""
        return knowledge.editor_keymap()

    @tool(title="Listing components")
    def list_components(kind: str = "all", query: str = "", category: str = "") -> Any:
        """Lists Pyzed widgets and components with a one-line summary.

        kind: "widget" (pz.*), "ui" (pz.ui.*), "designer" (types of the designer's Insert panel), "component" or "all".
        query: filters by name or summary.
        category: keeps one section, e.g. "Layout".
        """
        return knowledge.list_components(kind, query, category)

    @tool(title="Reading a component's reference")
    def describe_component(name: str) -> Any:
        """The signature, documentation and parameters of a widget or component, or the props and events of a
        type of the designer.

        name: "pz.column", "ui.button", "designer:button" or a bare name.
        """
        return knowledge.describe_component(name)

    @tool(title="Searching icons")
    def search_icons(query: str = "", limit: int = 40) -> Any:
        """Finds bundled Lucide icon names (for icon=... and pz.icon); every word of query must match."""
        return knowledge.search_icons(query, limit)

    @tool(title="Listing themes")
    def list_themes() -> Any:
        """The built-in themes and the color tokens styles and components accept."""
        return knowledge.list_themes()

    @tool(title="Reading the documentation")
    def read_docs(slug: str, lang: str = "en") -> str:
        """The Markdown of a documentation page, e.g. "guides/layout" or "editor/code-editor".

        slug: the page, as list_docs returns it.
        lang: "en" or "es".
        """
        return knowledge.read_docs(slug, lang)

    @tool(title="Listing the documentation")
    def list_docs() -> Any:
        """Every page of the official documentation, with the slug read_docs takes."""
        return knowledge.list_docs()

    @tool(title="Listing the examples")
    def list_examples(kind: str = "", query: str = "") -> Any:
        """The example apps of Pyzed to learn from.

        kind: "app", "blocks" (whole screens to copy), "games", "showcase", "integrations" (backend projects), "tutorial" or "designer"; empty for all.
        query: filters by name or summary.
        """
        return knowledge.list_examples(kind, query)

    @tool(title="Reading an example")
    def read_example(name: str) -> str:
        """The full source code of an example app.

        name: from list_examples, e.g. "todo".
        """
        return knowledge.read_example(name)

    @tool(title="Writing an app skeleton")
    def new_app(title: str = "My App", layout: str = "simple", theme: str = "Pyzed Dark") -> str:
        """The code of a runnable pz.App script.

        layout: "simple" (a counter to build on) or "workspace" (a Zed-like window).
        """
        return scaffold.app(title, theme=theme, layout=layout)

    @tool(title="Writing a component skeleton")
    def new_component_code(name: str, description: str = "", props: Optional[List[Any]] = None,
                           events: Optional[Dict[str, Any]] = None) -> Any:
        """The skeleton of a reusable pz.Component written in code (not a designed .pzcomp).

        props: a list of {"name", "type"?, "default"?, "doc"?}.
        events: {"change": "what it means"}.
        """
        return scaffold.component(name, description=description, props=props or (), events=events)

    @tool(title="Writing a form")
    def new_form(name: str, title: str = "", controls: Optional[List[Any]] = None, width: float = 480,
                 height: float = 320, theme: str = "Pyzed Dark", form_events: Optional[List[Any]] = None,
                 sizes: Optional[List[Any]] = None, resizable: bool = True) -> Any:
        """A visual designer form as files: the <name>.pzform layout and the <name>.py handlers module.

        controls: [{"type": "input", "name": "email", "props": {"placeholder": "Email"}}, {"type": "button", "name": "send", "props": {"text": "Send"}, "events": ["click"]}] (x/y/width/height optional, stacked when missing; "anchor": "top_wide", "bottom_right", "full" or a list of edges says what each one follows when the window changes size).
        form_events: "load", "close", "key", "resize".
        sizes: other window sizes to check and to show in the designer, e.g. [[390, 640]].
        resizable: whether the user can change the size of its window.
        """
        return scaffold.form(name, title=title, width=width, height=height, theme=theme, controls=controls or (),
                             form_events=form_events or (), sizes=sizes or (), resizable=resizable)

    @tool(title="Checking code")
    def validate_code(code: str) -> Any:
        """Checks Pyzed code without running it: unknown names, wrong keyword arguments, missing view() or
        render(), side effects in view(), lambdas in loops, plus ruff when installed."""
        return validate.check_code(code)

    @tool(title="Reviewing the design")
    def review_design(code: str) -> Any:
        """Reviews the design of Pyzed code against get_guide("design"): fixed colors instead of theme tokens, spacing and text sizes off the scales, icon buttons without a tooltip, vague button labels, inputs without a label, tables without an empty state, several primary buttons. Returns the issues and the checklist to go through on a screenshot."""
        return validate.check_design(code)

    @tool(title="Checking a form")
    def validate_form(form: str, handlers: str = "") -> Any:
        """Validates the JSON of a .pzform and, when given, that its handlers module defines every handler."""
        return validate.check_form(form, handlers)

    @tool(writes=True, title="Taking a screenshot")
    def screenshot(code: str, width: int = 800, height: int = 600, theme: str = "") -> Any:
        """Runs Pyzed code off-screen (no window) and returns a picture of its UI, to check how it looks.

        code: a script defining a pz.App (pz.run is intercepted) or a top-level preview() function that returns a widget.
        theme: "Pyzed Light", "Pyzed Dark"... to see it in that theme instead of its own (check both).
        """
        from ..mcp.preview import render

        shown = f" in {theme}" if theme else ""
        return [f"Screenshot of the app at {width}x{height}{shown}.",
                Image(render(code, size=(width, height), theme=theme or None), "image/png")]

    out = [plan_app, get_guide, list_guides, search_reference, read_reference, editor_keymap, list_components, describe_component, search_icons, list_themes, read_docs, list_docs,
           list_examples, read_example, new_app, new_component_code, new_form, validate_code, review_design, validate_form]
    return out + [screenshot] if screenshots else out


#: Files the file tools never list, read, search or write: keys and credentials a prompt injection could
#: otherwise send to the model's provider. Matched against the file name, whatever its case.
SECRET_FILES = (".env", ".env.*", ".envrc", "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore", "*.ppk", "*.kdbx",
                "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", ".netrc", "_netrc", ".pypirc", ".npmrc", ".pgpass",
                ".htpasswd", ".git-credentials", "credentials.json", "client_secret*.json", "service_account*.json",
                "service-account*.json")


def is_secret(path: Union[str, Path], hidden: Sequence[str] = SECRET_FILES) -> bool:
    """Whether the name of ``path`` matches a pattern of ``hidden``. Case does not count: ``.ENV`` is the same
    file as ``.env`` on macOS and Windows."""
    name = Path(path).name.casefold()
    return any(fnmatch.fnmatchcase(name, pattern.casefold()) for pattern in hidden)


def _guard(root: Path, target: Path, hidden: Sequence[str]) -> Optional[str]:
    """Why an agent can't have ``target`` (resolved), or ``None`` when it can."""
    if target != root and root not in target.parents:
        return "is outside the project folder"
    parts = target.relative_to(root).parts
    if any(part.casefold() == ".git" for part in parts):
        # its config may hold a token, and git runs the hooks and programs written there
        return "belongs to git, so the agent cannot open it"
    if is_secret(target, hidden) or (os.name == "nt" and any(":" in part for part in parts)):  # .env::$DATA
        return "may hold secrets, so the agent cannot open it"
    return None


def inside(root: Union[str, Path], path: Union[str, Path], hidden: Sequence[str] = SECRET_FILES) -> Path:
    """``path`` resolved under ``root``, links included. Raises ``PermissionError`` when it leads out of it, is one
    of the ``hidden`` files (see ``SECRET_FILES``) or belongs to git."""
    root = Path(root).resolve()
    target = (root / path).resolve()
    problem = _guard(root, target, hidden)
    if problem is not None:
        raise PermissionError(f"{path} {problem}")
    return target


def walk(root: Union[str, Path], hidden: Sequence[str] = SECRET_FILES,
         skip: Collection[str] = SKIP_DIRS) -> Iterator[Path]:
    """The files under ``root`` an agent may see, sorted: not those of the ``skip`` folders, the ``hidden`` ones,
    nor links to a file that ``inside`` would refuse."""
    root = Path(root)
    base = root.resolve()
    found: List[Path] = []
    for folder, dirs, files in os.walk(root):  # it does not follow links to folders
        dirs[:] = [d for d in dirs if d not in skip]
        found += [Path(folder, name) for name in files if not is_secret(name, hidden)]
    for path in sorted(found):
        try:
            if path.is_symlink() and _guard(base, path.resolve(), hidden) is not None:
                continue
            if path.is_file():
                yield path
        except OSError:
            continue


def file_tools(root: Path, hidden: Sequence[str] = SECRET_FILES) -> List[Tool]:
    """Tools to list, read, search and write files in ``root`` (and never outside it, not even through a link).
    Files whose name matches a pattern of ``hidden`` (keys, ``.env``... see ``SECRET_FILES``) and the ``.git``
    folder are out of their reach."""
    root = Path(root).resolve()

    def target_of(path: str) -> Path:
        return inside(root, path, hidden)

    @tool(title="Listing files")
    def list_files(pattern: str = "*", limit: int = 200) -> Any:
        """Files of the project whose path matches a glob pattern (e.g. "*.pzform", "ui/*.py").

        pattern: matched against the path relative to the project folder.
        """
        out: List[str] = []
        for path in walk(root, hidden):
            rel = path.relative_to(root)
            if fnmatch.fnmatch(rel.as_posix(), pattern) or fnmatch.fnmatch(path.name, pattern):
                out.append(rel.as_posix())
                if len(out) >= limit:
                    break
        return {"root": str(root), "files": out}

    @tool(title="Reading a file")
    def read_file(path: str) -> str:
        """The text of a file of the project.

        path: relative to the project folder.
        """
        target = target_of(path)
        data = target.read_bytes()[:READ_LIMIT]
        return data.decode("utf-8", "replace")

    @tool(title="Searching the project")
    def search_text(text: str, pattern: str = "*.py", limit: int = 60) -> Any:
        """Lines that contain text, in the project files matching pattern."""
        hits: List[str] = []
        for path in walk(root, hidden):
            rel = path.relative_to(root)
            if not (fnmatch.fnmatch(rel.as_posix(), pattern) or fnmatch.fnmatch(path.name, pattern)):
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            for number, line in enumerate(lines, 1):
                if text in line:
                    hits.append(f"{rel.as_posix()}:{number}: {line.strip()[:200]}")
                    if len(hits) >= limit:
                        return {"matches": hits, "truncated": True}
        return {"matches": hits}

    @tool(writes=True, title="Writing a file")
    def write_file(path: str, content: str) -> str:
        """Creates or replaces a text file of the project with content.

        path: relative to the project folder; folders are created.
        """
        target = target_of(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        existed = target.exists()
        target.write_bytes(content.encode("utf-8"))  # as given: no newline translation on Windows
        return json.dumps({"path": target.relative_to(root).as_posix(), "created": not existed,
                           "bytes": len(content.encode())})

    return [list_files, read_file, search_text, write_file]
