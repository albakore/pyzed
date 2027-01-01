"""What an agent (or any other program) changes on disk shows in the designer at once."""

import itertools
import os
import time

from pyzed import _core
from pyzed.designer.document import Document
from pyzed.designer.model import Form


_writes = itertools.count(1)


def _later(*paths):
    """Moves the files' times forward, each write a few seconds after the one before (Windows and some disks
    keep coarse times, and two quick writes of the same size would look alike)."""
    stamp = time.time() + 3 * next(_writes)
    for path in paths:
        os.utime(path, (stamp, stamp))


def _designer(tmp_path, monkeypatch):
    from pyzed.designer.app import Designer

    path = tmp_path / "main.pzform"
    doc = Document(Form(name="main"))
    doc.add("button", 10, 10)
    doc.save(path)
    d = Designer(path, language_servers=False)
    toasts = []
    monkeypatch.setattr(d, "notify", lambda title, *a, **k: toasts.append(title))
    assert d.live.tick() is _core.UNCHANGED  # the first look only remembers the files
    return d, path, toasts


def test_a_form_written_by_another_program_shows_at_once(tmp_path, monkeypatch):
    d, path, toasts = _designer(tmp_path, monkeypatch)
    d.doc.select(d.doc.form.names()[0])
    other = Document.open(path)
    label = other.add("label", 60, 60).name
    other.code = "def main_load(event):\n    pass\n"
    other.save()
    _later(path, other.code_path)

    assert d.live.tick() is None  # drawn again
    assert d.doc.form.get(label) is not None
    assert d.doc.code == other.code
    assert d.doc.selection == other.form.names()[:1]  # the selection stays
    assert d.live.tick() is _core.UNCHANGED and not toasts


def test_the_designer_s_own_save_does_not_reload(tmp_path, monkeypatch):
    d, path, toasts = _designer(tmp_path, monkeypatch)
    doc = d.doc
    doc.add("label", 60, 60)
    doc.commit()
    assert d.live.tick() is _core.UNCHANGED
    doc.save()
    _later(path)
    d.live.tick()
    assert d.doc is doc and doc.history.can_undo and not toasts


def test_unsaved_changes_are_kept_and_the_user_is_told(tmp_path, monkeypatch):
    d, path, toasts = _designer(tmp_path, monkeypatch)
    doc = d.doc
    mine = doc.add("label", 60, 60).name
    doc.commit()
    other = Document.open(path)
    other.add("input", 100, 100)
    other.save()
    _later(path)

    d.live.tick()
    d.live.tick()
    assert d.doc is doc and doc.form.get(mine) is not None
    assert toasts == ["main.pzform changed on disk"]  # once


def test_code_files_follow_the_disk(tmp_path, monkeypatch):
    d, _, toasts = _designer(tmp_path, monkeypatch)
    script = tmp_path / "logic.py"
    script.write_text("x = 1\n", encoding="utf-8")
    d.buffers.open(script)
    buffer = d.buffers.items[d.buffers.index_of(script)]
    d.live.tick()

    script.write_text("x = 2\n", encoding="utf-8")
    _later(script)
    revision = buffer.revision
    assert d.live.tick() is None
    assert buffer.text == buffer.saved == "x = 2\n" and buffer.revision == revision + 1

    buffer.text = "x = 3  # mine\n"  # unsaved
    script.write_text("x = 4\n", encoding="utf-8")
    _later(script)
    d.live.tick()
    assert buffer.text == "x = 3  # mine\n" and toasts == ["logic.py changed on disk"]

    d.buffers.save(d.buffers.index_of(script))  # the designer's own save
    d.live.tick()
    assert buffer.text == "x = 3  # mine\n" and toasts.count("logic.py changed on disk") == 1


def test_the_project_tab_follows_an_agent_s_files(tmp_path, monkeypatch):
    d, _, _ = _designer(tmp_path, monkeypatch)
    files = d.projects.files
    files.attach(tmp_path)
    (tmp_path / "ui").mkdir()
    (tmp_path / "ui" / "settings.pzform").write_text(Form(name="settings").to_json(), encoding="utf-8")
    assert "ui/settings.pzform" not in files.entries

    d.agent.outside_at = time.monotonic()  # an agent outside Pyzed is working
    assert d.live.agent_working()
    d.live._tree_read = 0
    d.live.tick()
    for _ in range(200):
        if d.live._tree is not None:
            break
        time.sleep(0.01)
    d.live.tick()
    assert "ui/settings.pzform" in files.entries
