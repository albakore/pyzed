"""Pyzed's own tools served to other agents over MCP: the designer hands its tools (the open form, its
code, the project, Pyzed's knowledge) to an external agent such as Claude Code, so it controls the editor
like the built-in agent does.

    from pyzed import agents
    from pyzed.agents import mcp_host

    server = mcp_host.ToolServer(agents.Agent(tools=[...]), name="pyzed_editor")
    server.acp_entry()   # the ``mcpServers`` entry of an ACP session (Streamable HTTP)
    ...
    server.close()

The server listens on ``127.0.0.1`` at a random port and path and wants a bearer token, so only the
agent it was handed to can call it. Agents that only start local servers get ``bridge_entry()``: a small
program (``python -m pyzed.agents.mcp_host URL``) that relays stdin/stdout to it.

Agents that run outside the designer (Claude Code or Codex in a terminal, Zed, Cursor...) reach it through
Pyzed's own MCP server (``pyzed mcp``): the designer publishes where its server listens in a file only
the user can read, and ``designers()`` / ``LiveDesigner`` find it and call its tools.
"""

from __future__ import annotations

import http.server
import json
import os
import secrets as _random
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from . import _localhttp
from .agent import Agent

#: The MCP versions this server answers with (the client's when it is one of these).
VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")


def mcp_content(result: Dict[str, Any]) -> Dict[str, Any]:
    """An agent's ``tool_result`` block as the result of MCP's ``tools/call``."""
    content = result.get("content")
    blocks: List[Dict[str, Any]] = []
    for part in content if isinstance(content, list) else [{"type": "text", "text": str(content or "")}]:
        if part.get("type") == "text":
            blocks.append({"type": "text", "text": str(part.get("text") or "")})
        elif part.get("type") == "image":
            source = part.get("source") or {}
            blocks.append({"type": "image", "data": source.get("data", ""),
                           "mimeType": source.get("media_type", "image/png")})
    return {"content": blocks, "isError": bool(result.get("is_error"))}


class ToolServer:
    """An agent's tools served over MCP's Streamable HTTP on ``127.0.0.1`` (answers as plain JSON)."""

    def __init__(self, agent: Agent, *, name: str = "pyzed_editor", instructions: str = "",
                 on_call: Optional[Callable[[str, Dict[str, Any]], None]] = None) -> None:
        self.agent = agent
        self.name = name
        self.instructions = instructions
        #: Told about every tool call (its name and arguments), before it runs.
        self.on_call = on_call
        self.token = _random.token_urlsafe(24)
        self.path = f"/mcp/{_random.token_urlsafe(12)}"
        server = self

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            timeout = 30

            def _reply(self, status: int, body: Optional[Dict[str, Any]] = None) -> None:
                data = json.dumps(body).encode() if body is not None else b""
                self.send_response(status)
                if body is not None:
                    self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _allowed(self) -> bool:
                # its own address only (no DNS rebinding, no web page), with the token it was handed
                origin = self.headers.get("Origin")
                return (self.path == server.path and self.headers.get("Host") == server.host
                        and _random.compare_digest((self.headers.get("Authorization") or "").encode(),
                                                   f"Bearer {server.token}".encode())
                        and (origin is None or origin == f"http://{server.host}"))

            def do_POST(self) -> None:  # noqa: N802 - http.server API
                if not self._allowed():
                    return self._reply(404)
                length = int(self.headers.get("Content-Length") or 0)
                try:
                    message = json.loads(self.rfile.read(length) or b"null")
                except ValueError:
                    return self._reply(400, {"jsonrpc": "2.0", "id": None,
                                             "error": {"code": -32700, "message": "Parse error"}})
                if isinstance(message, list):
                    answers = [a for a in (server.handle(m) for m in message) if a is not None]
                    return self._reply(200, answers) if answers else self._reply(202)  # type: ignore[arg-type]
                answer = server.handle(message)
                self._reply(202) if answer is None else self._reply(200, answer)

            def do_GET(self) -> None:  # noqa: N802 - no server-to-client stream
                self._reply(405 if self._allowed() else 404)

            def do_DELETE(self) -> None:  # noqa: N802
                self._reply(405 if self._allowed() else 404)

            def log_message(self, *args: Any) -> None:
                pass

        self._httpd = _localhttp.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._httpd.daemon_threads = True
        self.host = f"127.0.0.1:{self._httpd.server_address[1]}"
        self.url = f"http://{self.host}{self.path}"
        threading.Thread(target=self._httpd.serve_forever, daemon=True, name=f"pyzed-mcp-{name}").start()

    # -- MCP --------------------------------------------------------------------------------------
    def handle(self, message: Any) -> Optional[Dict[str, Any]]:
        """Answers one JSON-RPC message (``None`` for a notification)."""
        if not isinstance(message, dict) or "method" not in message:
            return None
        ident, method, params = message.get("id"), message["method"], message.get("params") or {}
        if ident is None:
            return None
        try:
            result = self._result(method, params if isinstance(params, dict) else {})
        except LookupError as err:
            return {"jsonrpc": "2.0", "id": ident, "error": {"code": -32601, "message": str(err)}}
        except Exception as err:  # noqa: BLE001 - reported to the agent
            return {"jsonrpc": "2.0", "id": ident, "error": {"code": -32603, "message": str(err)}}
        return {"jsonrpc": "2.0", "id": ident, "result": result}

    def _result(self, method: str, params: Dict[str, Any]) -> Any:
        if method == "initialize":
            from .mcp_client import _version

            asked = params.get("protocolVersion")
            info = {"protocolVersion": asked if asked in VERSIONS else VERSIONS[0],
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": self.name, "version": _version()}}
            if self.instructions:
                info["instructions"] = self.instructions
            return info
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": [{"name": t.name, "description": t.description, "inputSchema": t.schema,
                               **({"title": t.title} if t.title else {}),
                               "annotations": {"readOnlyHint": not (t.writes or t.edits or t.runs)}}
                              for t in self.agent.active_tools()]}
        if method == "tools/call":
            name, args = str(params.get("name") or ""), params.get("arguments") or {}
            args = args if isinstance(args, dict) else {}
            if self.on_call is not None:
                self.on_call(name, args)
            return mcp_content(self.agent.call_tool(name, args))
        raise LookupError(f"Unknown method {method}")

    # -- handing it to an agent -------------------------------------------------------------------
    def acp_entry(self) -> Dict[str, Any]:
        """The server as an ACP ``mcpServers`` entry (Streamable HTTP, with its token)."""
        return {"type": "http", "name": self.name, "url": self.url,
                "headers": [{"name": "Authorization", "value": f"Bearer {self.token}"}]}

    def bridge_entry(self) -> Optional[Dict[str, Any]]:
        """The server as a local (stdio) ACP entry, for agents without HTTP servers (``None`` in a frozen app)."""
        if getattr(sys, "frozen", False):
            return None
        return {"name": self.name, "command": sys.executable, "args": ["-m", "pyzed.agents.mcp_host", self.url],
                "env": [{"name": "PYZED_MCP_TOKEN", "value": self.token}]}

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()


# -- agents outside the designer ---------------------------------------------------------------------------
def live_dir() -> Path:
    """Where running designers say where their editor's server listens (one file each, only the user's)."""
    from ..designer.settings import config_dir

    return config_dir() / "agents" / "live"


def publish(server: ToolServer, project: str = "", *, folder: Optional[Path] = None) -> Optional[Path]:
    """Writes where ``server`` listens (its address and token, the project open) for ``designers()``; the file
    is readable by the user only and goes away with ``unpublish``. ``None`` when it could not be written."""
    folder = folder or live_dir()
    path = folder / f"{os.getpid()}-{server.name}.json"
    data = {"url": server.url, "token": server.token, "name": server.name, "project": project, "pid": os.getpid(),
            "started": time.time()}
    try:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file)
        os.chmod(path, 0o600)
    except OSError:
        return None
    return path


def unpublish(path: Optional[Path]) -> None:
    if path is not None:
        try:
            path.unlink()
        except OSError:
            pass


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        ctypes.windll.kernel32.CloseHandle(handle)
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except OSError:  # someone else's process: it exists
        return True
    return True


def _contains(project: str, folder: Path) -> bool:
    if not project:
        return False
    try:
        root = Path(project).resolve()
    except OSError:
        return False
    return folder == root or root in folder.parents


def designers(folder: Optional[Path] = None, *, near: Optional[Path] = None) -> List[Dict[str, Any]]:
    """The designers running on this computer that serve their editor: the one whose project holds ``near``
    (a folder) first, then the most recently started. Files of designers that ended are removed."""
    folder = folder or live_dir()
    found: List[Dict[str, Any]] = []
    try:
        paths = sorted(folder.glob("*.json"))
    except OSError:
        return []
    for path in paths:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict) or not data.get("url") or not data.get("token"):
            continue
        if not _pid_alive(int(data.get("pid") or 0)):
            unpublish(path)
            continue
        found.append(data)
    where = near.resolve() if near is not None else None
    found.sort(key=lambda d: (not (where is not None and _contains(str(d.get("project") or ""), where)),
                              -float(d.get("started") or 0)))
    return found


class LiveDesigner:
    """A client of a running designer's editor server (``designers()`` gives the entries): lists and calls its
    tools as Pyzed's MCP server does for agents outside the designer."""

    def __init__(self, entry: Dict[str, Any]) -> None:
        url = str(entry["url"])
        if not url.startswith("http://127.0.0.1:"):
            raise ValueError("a designer serves its editor on 127.0.0.1 only")
        self.url = url
        self.token = str(entry["token"])
        self.project = str(entry.get("project") or "")
        self.pid = int(entry.get("pid") or 0)
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self._next = 0

    def request(self, method: str, params: Optional[Dict[str, Any]] = None, *, timeout: float = 3600) -> Any:
        """One JSON-RPC call; raises ``RuntimeError`` with the designer's error, or when it is not reachable."""
        self._next += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._next, "method": method, "params": params or {}}).encode()
        request = urllib.request.Request(self.url, data=body, method="POST", headers={
            "Content-Type": "application/json", "Accept": "application/json",
            "Authorization": f"Bearer {self.token}"})
        try:
            with self._opener.open(request, timeout=timeout) as response:
                answer = json.loads(response.read() or b"null")
        except (urllib.error.URLError, OSError, ValueError) as err:
            raise RuntimeError(f"Pyzed Design is not reachable: {err}") from err
        if not isinstance(answer, dict):
            raise RuntimeError("Pyzed Design gave no answer")
        if answer.get("error"):
            raise RuntimeError(str((answer["error"] or {}).get("message") or answer["error"]))
        return answer.get("result")

    def tools(self) -> List[Dict[str, Any]]:
        """The editor's tools: ``name``, ``description``, ``inputSchema``..."""
        return list((self.request("tools/list", timeout=30) or {}).get("tools") or [])

    def instructions(self) -> str:
        """How to use the editor (the designer's own instructions for agents)."""
        info = self.request("initialize", {"protocolVersion": VERSIONS[0], "capabilities": {},
                                           "clientInfo": {"name": "pyzed-mcp", "version": "1"}}, timeout=30) or {}
        return str(info.get("instructions") or "")

    def call(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Calls tool ``name``; the MCP result (``content`` blocks and ``isError``)."""
        return self.request("tools/call", {"name": name, "arguments": arguments or {}}) or {}


def bridge(url: str, token: str, stdin: Any = None, stdout: Any = None) -> None:
    """Relays newline-delimited JSON-RPC from ``stdin`` to the server at ``url`` and its answers to ``stdout``."""
    stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for line in stdin:
        if not line.strip():
            continue
        request = urllib.request.Request(url, data=line.encode(), method="POST", headers={
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {token}"})
        try:
            with opener.open(request, timeout=3600) as response:
                body = response.read()
        except (urllib.error.URLError, OSError) as err:
            try:
                ident = json.loads(line).get("id")
            except (ValueError, AttributeError):
                ident = None
            if ident is None:
                continue
            body = json.dumps({"jsonrpc": "2.0", "id": ident,
                               "error": {"code": -32603, "message": f"Pyzed Design is not reachable: {err}"}}).encode()
        if body.strip():
            stdout.write(body.decode() + "\n")
            stdout.flush()


if __name__ == "__main__":
    bridge(sys.argv[1], os.environ.get("PYZED_MCP_TOKEN", ""))
