"""Things that come from outside (a project's files, a repository, a page, a device) cannot reach further than
they should. Restricted mode has its own tests (``test_trust.py``)."""

import sys
import threading
import time
from pathlib import Path

import pytest

from pyzed import agents
from pyzed.agents import providers

posix = pytest.mark.skipif(sys.platform == "win32", reason="needs symbolic links and shell scripts")


# -- the files an agent can reach -------------------------------------------------------------------------


def _shop(tmp_path: Path) -> Path:
    """A project with secrets of several kinds, and links that lead out of it."""
    outside, root = tmp_path / "home", tmp_path / "shop"
    for folder in (outside / "docs", root / "src", root / ".git"):
        folder.mkdir(parents=True)
    (outside / "notes.txt").write_text("token outside")
    (outside / "docs" / "diary.txt").write_text("token diary")
    (root / "src" / "app.py").write_text("token = load()\n")
    (root / ".git" / "config").write_text("url = https://token@github.com/me/shop\n")
    for name in (".env", ".ENV.local", "Release.KEYSTORE", "server.JKS", ".htpasswd", "client_secret_12.json", "id_dsa"):
        (root / name).write_text("token")
    if sys.platform != "win32":
        (root / "notes.txt").symlink_to(outside / "notes.txt")
        (root / "docs").symlink_to(outside / "docs")
        (root / "innocent.txt").symlink_to(root / ".env")
    return root


@pytest.mark.parametrize("server", [False, True], ids=["agent", "mcp"])
def test_file_tools_stay_in_the_project_and_away_from_secrets(tmp_path, server):
    from pyzed.mcp import projects

    root = _shop(tmp_path)
    if server:
        listed = projects.list_files(root)["files"]
        read, write = (lambda p: projects.read_file(root, p)), (lambda p: projects.write_files(root, {p: "x"}))
    else:
        tools = {t.name: t.func for t in agents.file_tools(root)}
        listed = tools["list_files"]()["files"]
        assert tools["search_text"]("token", "*")["matches"] == ["src/app.py:1: token = load()"]
        read, write = tools["read_file"], (lambda p: tools["write_file"](p, "x"))
    assert listed == ["src/app.py"]
    hidden = [".env", ".ENV.local", "Release.KEYSTORE", "server.JKS", ".htpasswd", "client_secret_12.json", "id_dsa",
              ".git/config", ".git/hooks/pre-commit", "../home/notes.txt"]
    if sys.platform != "win32":
        hidden += ["notes.txt", "docs/diary.txt", "innocent.txt"]
    for path in hidden:
        with pytest.raises(PermissionError):
            read(path)
        with pytest.raises(PermissionError):
            write(path)
    assert not (root / ".git" / "hooks").exists()


# -- an agent that writes code and runs it ------------------------------------------------------------------


def _tools():
    ran = []

    @agents.tool(edits=True)
    def edit() -> str:
        """Changes the form."""
        return ran.append("edit") or "ok"

    @agents.tool(runs=True)
    def look() -> str:
        """Runs the form to look at it."""
        return ran.append("look") or "ok"

    return [edit, look], ran


def test_running_code_needs_an_ok_and_read_only_changes_nothing():
    tools, ran = _tools()
    asked = []

    def agent(answer=None, **settings):
        confirm = None if answer is None else (lambda tool, args: asked.append(tool.name) or answer)
        return agents.Agent("x", tools=tools, settings=providers.AgentSettings(**settings), confirm=confirm)

    assert not agent(True).call_tool("edit", {})["is_error"] and asked == []  # undone in one step: never asks
    assert agent(False).call_tool("look", {})["is_error"] and asked == ["look"] and ran == ["edit"]
    assert agent().call_tool("look", {})["is_error"] and ran == ["edit"]  # nobody to ask
    assert not agent(True).call_tool("look", {})["is_error"] and ran == ["edit", "look"]
    assert not agent(confirm_writes=False).call_tool("look", {})["is_error"]  # the user turned the question off

    ran.clear(), asked.clear()
    reader = agent(False, profile="ask", confirm_writes=False)
    assert [t.name for t in reader.active_tools()] == ["look"]
    assert reader.call_tool("edit", {})["is_error"] and reader.call_tool("look", {})["is_error"]
    assert asked == ["look"] and ran == []


@pytest.fixture
def designer(monkeypatch):
    from pyzed.agents import secrets
    from pyzed.designer.app import Designer

    monkeypatch.setattr(providers, "_last", None)
    secrets.use(secrets.SecretStore(None))
    return Designer(language_servers=False)


def test_the_agent_asks_before_running_the_code_it_wrote(designer, monkeypatch):
    from pyzed.designer import agent_tools

    c = designer.agent
    tools = {t.name: t for t in agent_tools.designer_tools(designer)}
    read_only = {t.name for t in tools.values() if not (t.writes or t.edits)}
    assert not read_only & {"add_control", "add_controls", "update_control", "remove_controls", "set_form",
                            "wire_event", "set_handler", "set_code", "write_file", "run_app", "screenshot"}
    look, asked = tools["screenshot_form"], []

    def answer(allow):
        """Asks ``_confirm`` from a worker, like the agent does, and answers the question if it comes."""
        result = []
        worker = threading.Thread(target=lambda: result.append(c._confirm(look, {})))
        worker.start()
        while worker.is_alive():
            c._drain()
            if c.pending is not None:
                asked.append(c.pending.tool.name)
                c.answer(allow)
            time.sleep(0.001)
        return result[0]

    assert answer(False) and asked == []  # the user's own form
    tools["set_code"].func("import os\n")
    assert not answer(False) and not answer(False) and asked == ["screenshot_form"] * 2
    assert answer(True) and answer(False) and len(asked) == 3  # allowed: the same code runs again
    tools["set_code"].func("import sys\n")
    assert not answer(False) and len(asked) == 4  # other code
    designer.agent.keep()
    assert answer(False) and len(asked) == 4
    c.settings.mode = "read"
    assert not answer(False) and len(asked) == 5  # read-only: always asks


def test_a_live_component_does_not_run_what_the_agent_writes(designer, tmp_path):
    from pyzed.designer import agent_tools, component_view
    from pyzed.designer.scene import new_component

    mark = tmp_path / "mark"
    designer.doc = new_component("Rating", tmp_path / "rating.pzcomp", width=200, height=60, icon="star")
    set_code = next(t for t in agent_tools.designer_tools(designer) if t.name == "set_code").func
    code = designer.doc.code + f"\n\nimport pathlib\npathlib.Path({str(mark)!r}).write_text('ran')\n"
    component_view.set_live(designer, True)
    set_code(code)
    designer.view()
    assert not component_view.state(designer.doc).live and not mark.exists()
    component_view.set_live(designer, True)  # the user turns it on again
    designer.view()
    assert mark.exists()
