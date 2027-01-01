"""Keeps what the designer shows in step with the disk while something else changes the project.

An AI agent edits the project in two ways: with the editor's tools (the open form changes at once) and by
writing files itself (Codex, Claude Code or Gemini CLI with their own tools, a script, ``uv``). ``LiveFiles``
covers the second: about every half second it looks at the files of the open tabs and of the code editor
(a ``stat`` each, nothing more when they did not change) and reads again those that changed on disk, so
the canvas, the form's code and the code editor show the new version at once. While an agent works it also
reads the project's tree again in the background, so the Project tab shows new, moved and deleted files.

A tab with unsaved changes keeps them: the designer says once that its file changed on disk. A save of
the designer itself is told apart by ``Document.saves``, so saving never reloads (and keeps undo).
"""

from __future__ import annotations

import hashlib
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple

from .. import _core
from .locale import tr

if TYPE_CHECKING:  # pragma: no cover
    from .app import Designer

#: Seconds between two looks at the open files.
EVERY = 0.5
#: Seconds between two reads of the project's tree while an agent works.
TREE_EVERY = 1.5
#: Seconds an agent outside Pyzed counts as working after its last call to the editor.
OUTSIDE_WORKING = 30.0

_Stamp = Optional[Tuple[int, int]]


def _stamp(path: Path) -> _Stamp:
    try:
        info = path.stat()
    except OSError:
        return None
    return info.st_mtime_ns, info.st_size


def _digest(path: Path) -> Optional[str]:
    try:
        return hashlib.blake2b(path.read_bytes(), digest_size=16).hexdigest()
    except OSError:
        return None


class _Seen:
    """What a tab's files were like the last time they were looked at."""

    __slots__ = ("doc", "saves", "stamps", "digests", "warned")

    def __init__(self, doc: Any, paths: List[Path]) -> None:
        self.doc = doc
        self.saves = getattr(doc, "saves", 0)
        self.stamps = {p: _stamp(p) for p in paths}
        self.digests = {p: _digest(p) for p in paths}
        self.warned = False


class LiveFiles:
    """Rereads the open files that changed on disk, and the Project tab while an agent works."""

    def __init__(self, designer: "Designer") -> None:
        self.d = designer
        self._seen: Dict[int, _Seen] = {}
        self._stamps: Dict[Path, _Stamp] = {}
        self._tree_read = 0.0
        self._tree_reading = False
        self._tree: Optional[Tuple[Path, List[str], Dict[str, str]]] = None

    # -- the subscription -----------------------------------------------------------------------------
    def subscriptions(self) -> List[Any]:
        return [_core.every(EVERY, self.tick, key="designer-live-files")]

    def tick(self) -> Any:
        """Looks at the disk; returns ``pz.UNCHANGED`` when nothing shown changed."""
        changed = self._apply_tree()
        changed = self.check() or changed
        if self.agent_working() and time.monotonic() - self._tree_read >= TREE_EVERY:
            self.read_tree()
        return None if changed else _core.UNCHANGED

    def agent_working(self) -> bool:
        """Whether an agent is working: in the Agent panel, or outside Pyzed through its MCP server."""
        agent = getattr(self.d, "agent", None)
        if agent is None:
            return False
        outside = getattr(agent, "outside_at", 0.0)
        return bool(agent.running) or (outside and time.monotonic() - outside < OUTSIDE_WORKING)

    # -- open tabs and code buffers -------------------------------------------------------------------
    def check(self) -> bool:
        """Rereads every open file that changed on disk; ``True`` if something shown changed."""
        changed = self._check_buffers()
        alive = set()
        for pane in self.d.panes.every():
            for i, doc in enumerate(list(pane.docs)):
                alive.add(id(doc))
                changed = self._check_doc(pane, i, doc) or changed
        for key in [k for k in self._seen if k not in alive]:
            del self._seen[key]
        return changed

    def _check_doc(self, pane: Any, index: int, doc: Any) -> bool:
        if doc.path is None:
            return False
        paths = [p for p in (doc.path, getattr(doc, "code_path", None)) if p is not None]
        seen = self._seen.get(id(doc))
        if seen is None or seen.doc is not doc:
            self._seen[id(doc)] = _Seen(doc, paths)
            return False
        stamps = {p: _stamp(p) for p in paths}
        if stamps == seen.stamps:
            return False
        if doc.dirty or getattr(doc, "saves", 0) != seen.saves:  # the designer saved it, or it has edits
            fresh = _Seen(doc, paths)
            if doc.dirty and fresh.digests != seen.digests and not seen.warned:
                fresh.warned = True
                self._warn(doc.display_name)
            self._seen[id(doc)] = fresh
            return False
        fresh = _Seen(doc, paths)
        if fresh.digests == seen.digests:  # touched, not changed
            self._seen[id(doc)] = fresh
            return False
        if doc.path.exists():
            self.reload_doc(pane, index, doc)
        else:
            self._seen[id(doc)] = fresh
        return True

    def reload_doc(self, pane: Any, index: int, doc: Any) -> bool:
        """Opens ``doc``'s file again in its tab, keeping the selection; ``False`` if it could not be read."""
        from . import scene as _scene

        try:
            fresh = _scene.open_document(doc.path)
        except (OSError, ValueError, KeyError, TypeError):
            return False
        fresh.selection = [n for n in getattr(doc, "selection", []) if fresh.form.get(n) is not None]
        pane.docs[index] = fresh
        paths = [p for p in (fresh.path, getattr(fresh, "code_path", None)) if p is not None]
        self._seen.pop(id(doc), None)
        self._seen[id(fresh)] = _Seen(fresh, paths)
        if fresh.path.suffix == _scene.SUFFIX:  # forms using this component draw its new version
            try:
                _scene.reload_dependents(fresh.path)
            except Exception:  # noqa: BLE001 - a component that does not import yet keeps the old classes
                pass
        self.d.code_revision += 1
        return True

    def _check_buffers(self) -> bool:
        from . import files as _files

        changed = False
        open_paths = set()
        for buffer in self.d.buffers.items:
            open_paths.add(buffer.path)
            stamp = _stamp(buffer.path)
            if stamp is None or self._stamps.get(buffer.path) == stamp:
                continue
            self._stamps[buffer.path] = stamp
            text = _files.read_text(buffer.path)
            if text is None or text == buffer.saved:  # the designer saved it, or nothing changed
                continue
            if buffer.dirty:
                self._warn(buffer.name)
                continue
            buffer.text = buffer.saved = text
            buffer.revision += 1  # its editor gets the new text
            changed = True
        for path in [p for p in self._stamps if p not in open_paths]:
            del self._stamps[path]
        if changed:
            self.d.code_revision += 1
        return changed

    def _warn(self, name: str) -> None:
        self.d.notify(tr("{name} changed on disk", name=name),
                      tr("Your unsaved changes are kept: save to keep yours, or close the tab without saving to "
                         "see the new version."), kind="warning", seconds=6)

    def reload_path(self, path: Path) -> bool:
        """Rereads ``path`` where it is open without unsaved changes, now (the agent just wrote it)."""
        found = self.d.panes.find_path(path)
        changed = self._check_buffers()
        if found is not None:
            pane, i = found
            doc = pane.docs[i]
            if not doc.dirty:
                changed = self.reload_doc(pane, i, doc) or changed
        return changed

    # -- the Project tab --------------------------------------------------------------------------------
    def read_tree(self) -> None:
        """Lists the project's files and their git status again on a worker thread."""
        from .workspace import git_status, list_entries

        files = getattr(getattr(self.d, "projects", None), "files", None)
        root = getattr(files, "root", None)
        self._tree_read = time.monotonic()
        if root is None or self._tree_reading:
            return
        self._tree_reading = True

        def work() -> None:
            try:
                found = (root, list_entries(root), git_status(root)) if root.is_dir() else None
            except OSError:
                found = None
            self._tree, self._tree_reading = found, False

        threading.Thread(target=work, daemon=True, name="pyzed-live-tree").start()

    def _apply_tree(self) -> bool:
        tree, self._tree = self._tree, None
        files = getattr(getattr(self.d, "projects", None), "files", None)
        if tree is None or files is None or files.root != tree[0]:
            return False
        _, entries, status = tree
        if entries == files.entries and status == files.status:
            return False
        files.entries, files.status = entries, status
        return True
