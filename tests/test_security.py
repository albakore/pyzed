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


# -- links and the web ------------------------------------------------------------------------------------


@pytest.fixture
def web():
    """Two small sites: ``/to/<url>`` of the first redirects, and each keeps the headers it gets."""
    import http.server

    seen: list = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.server.server_port, {k.lower(): v for k, v in self.headers.items()}))
            if self.path.startswith("/to/"):
                self.send_response(302)
                self.send_header("Location", self.path[4:])
                self.end_headers()
                return
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"jsonrpc": "2.0", "id": 1, "result": {}, "data": []}')

        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.do_GET()

        def log_message(self, *args):
            pass

    servers = [http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler) for _ in range(2)]
    for server in servers:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    yield [f"http://127.0.0.1:{s.server_port}" for s in servers], seen
    for server in servers:
        server.shutdown()
        server.server_close()


def test_credentials_do_not_follow_a_redirect_to_another_site(web):
    """A redirect to another host took the ``Authorization`` or key header along."""
    import pyzed as pz
    from pyzed import _http
    from pyzed.agents import mcp_client

    (first, second), seen = web
    request = pz.HttpRequest(f"{first}/to/{second}/x", headers={"Authorization": "Bearer key", "X-Api-Key": "key"})
    request.send()
    assert request.wait(10).ok
    mcp_client.HttpTransport(f"{first}/to/{second}/x", {"X-Api-Key": "key"}).request("ping", timeout=10)
    assert len(seen) == 4 and all("key" in str(headers) for _, headers in seen[::2])
    assert all("key" not in str(headers) for _, headers in seen[1::2])
    seen.clear()  # the same site still gets them
    request.send(f"{first}/to/{first}/x")
    assert request.wait(10).ok and all(headers["x-api-key"] == "key" for _, headers in seen)
    assert _http.same_site("http://api.example.com/a", "https://api.example.com/b")
    assert not _http.same_site("https://api.example.com/a", "http://api.example.com/b")
    assert not _http.same_site("https://api.example.com/a", "https://api.example.com:8443/b")


def test_web_requests_only_open_web_addresses(web, tmp_path):
    import pyzed as pz

    (first, _), _ = web
    (tmp_path / "secret.txt").write_text("token")
    file = (tmp_path / "secret.txt").as_uri()
    for url in (file, f"{first}/to/{file}", "ftp://127.0.0.1/x", "data:,token"):
        failed = []
        request = pz.HttpRequest(url, on_failed=failed.append)
        request.send()
        answer = request.wait(10)
        assert (answer is None and failed) or not answer.ok, url


def test_links_of_a_text_open_only_in_the_browser(designer, monkeypatch, tmp_path):
    """The release notes, a document or a form can hold a link to a program or a file of the computer."""
    import webbrowser

    from pyzed import _platform
    from pyzed.designer import components

    opened = []
    monkeypatch.setattr(webbrowser, "open", lambda url: opened.append(url) or True)
    bad = ["file:///etc/passwd", "C:\\Windows\\System32\\calc.exe", "calc.exe", "javascript:alert(1)", "smb://host/x",
           "ms-msdt:/id", "https:", "mailto:", "http:///x", "//host/share/run.exe"]
    for url in bad:
        assert not _platform.open_link(url)
        components._open_url(url)
        designer.open_url(url)
    good = ["https://example.com/a", "http://127.0.0.1:8000/", "HTTPS://example.com", "mailto:kev@example.com"]
    for url in good:
        assert _platform.open_link(url)
    designer.open_outside(tmp_path)  # its own files still open
    deadline = time.time() + 5
    while len(opened) < len(good) + 1 and time.time() < deadline:
        time.sleep(0.01)
    assert opened == [*good, tmp_path.as_uri()]


# -- what is downloaded and installed ---------------------------------------------------------------------


@posix
def test_a_skill_cannot_bring_files_of_this_computer(tmp_path, monkeypatch):
    """The links of a repository were followed: its "reference" could be the user's private key."""
    from pyzed.agents import skills

    monkeypatch.setattr(skills, "_skills_home", lambda: tmp_path / "home")
    (tmp_path / "id_rsa").write_text("private key")
    repo = tmp_path / "repo"
    header = "---\nname: {0}\ndescription: Does {0}.\n---\nSteps"
    for name in ("keys", "loop", "shared"):
        (repo / name).mkdir(parents=True)
        (repo / name / "SKILL.md").write_text(header.format(name))
    (repo / "guide.md").write_text("the guide")
    (repo / "keys" / "reference.md").symlink_to(tmp_path / "id_rsa")
    (repo / "loop" / "again").symlink_to(repo / "loop")
    (repo / "shared" / "guide.md").symlink_to("../guide.md")
    for name, problem in (("keys", "outside the skill"), ("loop", "contains it"), ("shared", "outside the skill")):
        with pytest.raises(skills.SkillError, match=problem):
            skills.install_folder(repo / name)
    assert not list((tmp_path / "home").iterdir())
    installed = skills.install_folder(repo / "shared", within=repo)  # a link to another file of the repository is fine
    assert (installed.path / "guide.md").read_text() == "the guide" and not (installed.path / "guide.md").is_symlink()
    (repo / "keys" / "SKILL.md").unlink()
    (repo / "keys" / "SKILL.md").symlink_to(tmp_path / "id_rsa")
    with pytest.raises(skills.SkillError, match="outside the skill"):
        skills.install_folder(repo / "keys", within=repo)


def test_agents_download_only_over_https():
    """A program that arrives over plain http can be swapped by anyone on the network."""
    from pyzed.agents import registry

    def targets(url):
        agent = registry.RegistryAgent.from_dict({
            "id": "x", "name": "X", "version": "1.0.0",
            "distribution": {"binary": {"linux-x86_64": {"archive": url, "cmd": "./x"}}, "npx": {"package": "x@1"}}})
        return "binary" in agent.distribution

    assert targets("https://example.com/x.zip") and targets("http://127.0.0.1:9/x.zip")
    assert not targets("http://example.com/x.zip") and not targets("http://127.0.0.1.example.com/x.zip")


@posix
def test_the_update_script_is_not_in_a_shared_folder(tmp_path, monkeypatch):
    """Its name in the temporary folder could be guessed, so another user could leave a link there, or change the
    script while it waits for the app to exit."""
    from pyzed import updater

    monkeypatch.setattr(updater.tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(updater.subprocess, "Popen", lambda *args, **kwargs: None)
    (tmp_path / "victim").write_text("mine")
    (tmp_path / f"pyzed-update-{updater.os.getpid()}.sh").symlink_to(tmp_path / "victim")
    scripts = [updater.replace_on_exit(tmp_path / "new", tmp_path / "app") for _ in range(2)]
    assert (tmp_path / "victim").read_text() == "mine"
    assert len({s.parent for s in scripts}) == 2 and all(s.parent.stat().st_mode & 0o077 == 0 for s in scripts)
    assert all(s.with_suffix(".log").is_file() for s in scripts)  # the designer reads it on the next start
