"""Things that come from outside (a project's files, a repository, a page, a device) cannot reach further than
they should. Restricted mode has its own tests (``test_trust.py``)."""

import sys
import threading
import time
from pathlib import Path

import pytest
from test_project import shop  # noqa: F401 - the fixture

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


# -- the local network ------------------------------------------------------------------------------------


def test_a_discovered_device_only_describes_itself(web, tmp_path):
    """Any program of the network can answer a scan: its "description" could be a file of this computer, the
    router, or a redirect to either."""
    from pyzed.iot import DeviceDiscovery

    (first, second), seen = web
    finder = DeviceDiscovery()
    description = tmp_path / "desc.xml"
    description.write_text("<friendlyName>token</friendlyName>")
    assert finder._description(description.as_uri(), "127.0.0.1") == {}
    assert finder._description(f"{first}/desc.xml", "192.168.1.66") == {} and not seen
    finder._description(f"{first}/to/{second}/desc.xml", "127.0.0.1")
    assert [port for port, _ in seen] == [int(first.rsplit(":", 1)[1])]  # the redirect was not followed


class _Fake:
    """A server that answers the first bytes it gets with ``answer(them)`` and keeps the connection open."""

    def __init__(self, answer):
        import socket

        self.listener = socket.socket()
        self.listener.bind(("127.0.0.1", 0))
        self.listener.listen(1)
        self.port = self.listener.getsockname()[1]
        self.sock = None

        def serve():
            sock, _ = self.listener.accept()
            self.sock = sock
            sock.sendall(answer(sock.recv(4096)))

        self.thread = threading.Thread(target=serve, daemon=True)
        self.thread.start()

    def close(self):
        self.thread.join(5)
        self.listener.close()
        if self.sock is not None:
            self.sock.close()


def _failure(client):
    client.connect()
    deadline = time.time() + 10
    while client.running and time.time() < deadline:
        time.sleep(0.01)
    client.disconnect()
    return client.error


@pytest.mark.parametrize("frames, error", [
    (b"\x82\x7f" + (1 << 40).to_bytes(8, "big"), "more than 1000 bytes"),  # it says 1 TB
    (b"\x02\x7e\x03\x20" + bytes(800) + b"\x80\x7e\x03\x20" + bytes(800), "more than 1000 bytes"),  # in pieces
    (b"\x81\x82abcd12", "only clients mask"),
])
def test_a_websocket_server_cannot_fill_the_memory(frames, error):
    import re

    from pyzed.iot import WebSocket
    from pyzed.iot.websocket import accept_key

    def answer(request):
        key = re.search(rb"Sec-WebSocket-Key: (\S+)", request).group(1).decode()
        return f"HTTP/1.1 101 OK\r\nSec-WebSocket-Accept: {accept_key(key)}\r\n\r\n".encode() + frames

    server = _Fake(answer)
    try:
        assert error in _failure(WebSocket(f"ws://127.0.0.1:{server.port}/", max_size=1000))
    finally:
        server.close()
    assert WebSocket().max_size == 64 * 1024 * 1024


def test_a_websocket_header_cannot_add_others():
    from pyzed.iot import WebSocket

    server = _Fake(lambda _: b"")
    try:
        client = WebSocket(f"ws://127.0.0.1:{server.port}/", headers={"X-Name": "a\r\nAuthorization: evil"})
        assert "line break" in _failure(client)
    finally:
        server.close()


def test_an_mqtt_broker_cannot_fill_the_memory():
    from pyzed.iot import MqttClient

    server = _Fake(lambda _: b"\x20\x02\x00\x00" + b"\x30\xff\xff\xff\x7f" + bytes(100))  # a message of 256 MB
    try:
        client = MqttClient("127.0.0.1", server.port, reconnect=0)
        assert "more than 67108864 bytes" in _failure(client)
    finally:
        server.close()


def test_a_dns_name_cannot_grow_without_end():
    from pyzed.iot import discovery

    data = bytes(12) + b"\x3fa" + b"a" * 62 + b"\xc0\x0c"  # a label and a pointer to itself
    with pytest.raises(ValueError, match="too long|a loop"):
        discovery._read_name(data, 12)


# -- what an app carries ----------------------------------------------------------------------------------


def test_an_android_app_does_not_carry_the_secrets_of_the_project(shop, tmp_path):  # noqa: F811
    """The whole project goes in the package, which anyone can unpack: its ``.env`` went too."""
    from pyzed import android

    root = shop.root
    for name in (".env", "deploy.key", "ui/id_rsa", "certs/client.pem"):
        (root / name).parent.mkdir(exist_ok=True)
        (root / name).write_text("-----BEGIN PRIVATE KEY-----")
    (root / "certs" / "broker.pem").write_text("-----BEGIN CERTIFICATE-----")
    said: list = []
    app = android.project_app(shop, tmp_path / "app", report=said.append) / "project"
    assert not any((app / name).exists() for name in (".env", "deploy.key", "ui/id_rsa", "certs/client.pem"))
    assert (app / "certs" / "broker.pem").is_file() and (app / "ui" / "main.pzform").is_file()
    assert len(said) == 1 and ".env, certs/client.pem, deploy.key, ui/id_rsa" in said[0]
    app = android.project_app(shop, tmp_path / "app", include=[".env", "certs"], report=said.append) / "project"
    assert (app / ".env").is_file() and (app / "certs" / "client.pem").is_file() and not (app / "deploy.key").exists()


# -- spreadsheets -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("formula, value", [
    ("=#N/é", "#ERROR!"), ("=LEN()", "#VALUE!"), ("=ISBLANK()", "#VALUE!"), ("=EXACT(1)", "#VALUE!"),
    ("=TRANSPOSE({1,2;3})", "#ERROR!"), ('=MID("hello",3,1E30)', "llo"), ("=SEQUENCE(1E19,2)", "#VALUE!"),
    ("=OFFSET(B1,1E30,1)", "#REF!"), ("=OFFSET(B1,-1E30,1)", "#REF!"), ("=NETWORKDAYS(1,1E12)", 714285714285),
    ("=NETWORKDAYS(45292,45322)", 23), ("=NETWORKDAYS(45322,45292)", -23), ("=NETWORKDAYS(45297,45298)", 0),
    ("=MODE({3,1,2,1,3,3})", 3), ("=MODE({2,1,1,2})", 2), ("=MODE({1,2})", "#N/A"),
    ("=" + "(" * 50 + "1" + ")" * 50, 1), ("=" + "(" * 100_000 + "1" + ")" * 100_000, "#ERROR!"),
    ("=" + "-" * 100_000 + "1", "#ERROR!"), ("=" + "ABS(" * 100_000 + "1" + ")" * 100_000, "#ERROR!"),
    ("=1" + "+1" * 4000, 4001), ("=1" + "+1" * 1_000_000, "#ERROR!"), ("=1" + "%" * 1_000_000, "#ERROR!"),
    ('=LEN(REPT("ab",25000))', 50_000), ('=REPT(REPT("a",30000),30000)', "#VALUE!"),
    ('=SUBSTITUTE(REPT("a",30000),"a",REPT("b",30000))', "#VALUE!"),
    ('=REPT("a",30000)&REPT("b",30000)', "#VALUE!"), ("=SUM(A2:XFD1048576)", 0),
    ("=SUM(B1:B1048576*B1:XFD1)", "#NUM!"), ("=COUNTBLANK(B2:XFD1048576)", "#NUM!"),
])
def test_a_formula_cannot_close_the_app(formula, value):
    """Each of these ended the process (a panic, the end of the stack or of the memory) or never returned; a
    formula also arrives in a file somebody sends."""
    import pyzed as pz

    book = pz.Workbook()
    book["A1"] = formula
    result = book["A1"]
    if formula == "=COUNTBLANK(B2:XFD1048576)":
        assert result in (0, "#NUM!")
    else:
        assert result == value


def test_random_formulas_return_a_value():
    """Every function, with odd arguments: whatever they are, the cell gets a value or an error."""
    import random

    import pyzed as pz

    numbers = ["0", "-1", "1E308", "-1E308", "1E19", "0.5", "1E10", "4294967296"]
    others = ['""', '"é"', '"2024-01-31"', '"0."', "TRUE", "#N/A", "B1:C3", "B1", "B:B", "3:3", "{1,2;3,4}", "", "Z9:A1"]
    dice = random.Random(7)
    book = pz.Workbook()
    for row, values in enumerate([[1, "é"], [-3.5, True], [45000, ""]]):
        for col, value in enumerate(values):
            book[f"{'BC'[col]}{row + 1}"] = value
    for name, _, _ in pz.Workbook.functions():
        for _ in range(60):
            args = [dice.choice(numbers if dice.random() < 0.6 else others) for _ in range(dice.randrange(6))]
            book["A1"] = f"={name}({','.join(args)})"
            book["A1"]  # it did not raise


def _xlsx(path, sheet: str, **more: str):
    """Writes a small workbook with ``sheet`` as the XML of its only sheet."""
    import zipfile

    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    kind = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

    def link(what: str, target: str) -> str:
        return ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                f'<Relationship Id="r1" Type="{kind}/{what}" Target="{target}"/></Relationships>')

    files = {
        "[Content_Types].xml": "<Types/>",
        "_rels/.rels": link("officeDocument", "xl/workbook.xml"),
        "xl/workbook.xml": f'<workbook {ns} xmlns:r="{kind}"><sheets><sheet name="S" sheetId="1" r:id="r1"/></sheets>'
                           "</workbook>",
        "xl/_rels/workbook.xml.rels": link("worksheet", "worksheets/sheet1.xml"),
        "xl/worksheets/sheet1.xml": f"<worksheet {ns}>{sheet}</worksheet>", **more}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return path


def test_a_workbook_cannot_fill_the_memory(tmp_path):
    """Two cells a million rows apart asked for 549 GB, and a few kilobytes can unpack into gigabytes."""
    import pyzed as pz

    far = ('<cols><col min="1" max="4294967295" width="1e300"/><col min="2" max="2" width="NaN"/></cols><sheetData>'
           '<row r="1" ht="1e300" customHeight="1"><c r="A1"><v>1</v></c></row>'
           '<row r="1048576"><c r="XFD1048576"><v>2</v></c></row></sheetData>'
           '<mergeCells count="1"><mergeCell ref="A1:B2"/></mergeCells>')
    book = pz.Workbook.open(_xlsx(tmp_path / "book.xlsx", far))
    assert (book["A1"], book["XFD1048576"]) == (1, 2)
    with pytest.raises(Exception, match="unpacks into much more"):
        pz.Workbook.open(_xlsx(tmp_path / "book.xlsx", "<sheetData/>", **{"xl/big.xml": " " * (300 << 20)}))


def test_a_workbook_keeps_shared_and_array_formulas(tmp_path):
    import pyzed as pz

    cells = ('<sheetData><row r="1"><c r="A1"><v>2</v></c><c r="B1"><f t="shared" ref="B1:B2" si="0">A1*10</f><v>20</v>'
             '</c><c r="C1"><f t="array" ref="C1:C2">A1:A2*3</f><v>6</v></c></row>'
             '<row r="2"><c r="A2"><v>5</v></c><c r="B2"><f t="shared" si="0"/><v>50</v></c></row></sheetData>')
    book = pz.Workbook.open(_xlsx(tmp_path / "book.xlsx", cells))
    assert [book[c] for c in ("B1", "B2", "C1", "C2")] == [20, 50, 6, 15]
    assert book.formula("B2") == "=A2*10"


# -- pictures ---------------------------------------------------------------------------------------------


def test_an_svg_only_reads_the_pictures_of_its_folder(tmp_path):
    """An SVG could show any image of the disk, and on Windows a link to ``\\\\server\\share`` sent the user's
    password hash to that server."""
    import struct
    import zlib

    import pyzed as pz
    from pyzed import _core

    def png(path, color):
        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

        path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
                         + chunk(b"IDAT", zlib.compress(b"\0" + bytes(color))) + chunk(b"IEND", b""))

    folder = tmp_path / "art"
    folder.mkdir()
    png(folder / "own.png", (0, 255, 0))
    png(tmp_path / "private.png", (255, 0, 0))

    def middle(href, name):
        """The color in the middle of an SVG (``name``.svg: they are cached by path) that shows ``href``."""
        picture = folder / f"{name}.svg"
        picture.write_text('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="40" '
                           f'height="40"><image width="40" height="40" xlink:href="{href}"/></svg>')

        class Show(pz.App):
            theme = "Pyzed Dark"

            def view(self):
                return pz.svg(str(picture), width=40, height=40)

        width, height, rgba, *_ = _core.screenshot_rgba(Show(), size=(40, 40), scale=1.0, wait=0.0)
        at = (height // 2 * width + width // 2) * 4
        return tuple(rgba[at:at + 3])

    green, nothing = middle("own.png", "own"), middle("missing.png", "missing")
    assert green[1] > 200 and green[0] < 60 and green != nothing
    assert middle("../private.png", "above") == nothing
    assert middle(str(tmp_path / "private.png"), "absolute") == nothing
