"""Any AI agent through the Agent Client Protocol: Pyzed's knowledge in its instructions, its slash commands,
context and title, continuing a conversation, and agents outside the designer controlling it through Pyzed's
MCP server."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import textwrap
import time

import pytest

from pyzed import agents
from pyzed.agents import acp, mcp_host, providers

#: A small ACP agent: it reports what it was given and how its session opened. argv[1] is a JSON object of
#: its capabilities (``resume``, ``load``, ``system``).
AGENT = textwrap.dedent('''
    import json, sys
    caps = json.loads(sys.argv[1])
    seen = {}

    def send(msg):
        print(json.dumps(msg), flush=True)

    def update(session, body):
        send({"jsonrpc": "2.0", "method": "session/update", "params": {"sessionId": session, "update": body}})

    for line in sys.stdin:
        msg = json.loads(line)
        if "method" not in msg:
            continue
        method, ident, params = msg["method"], msg.get("id"), msg.get("params") or {}
        if method == "initialize":
            session_caps = {}
            if caps.get("system"):
                session_caps["systemPrompt"] = {}
            if caps.get("resume"):
                session_caps["resume"] = {}
            send({"jsonrpc": "2.0", "id": ident, "result": {"protocolVersion": 1, "agentCapabilities": {
                "loadSession": bool(caps.get("load")), "sessionCapabilities": session_caps}, "authMethods": []}})
        elif method == "session/new":
            seen["system"] = (params.get("systemPrompt") or {}).get("content", [{}])[0].get("text", "")
            seen["opened"] = "new"
            send({"jsonrpc": "2.0", "id": ident, "result": {"sessionId": "fresh"}})
            update("fresh", {"sessionUpdate": "available_commands_update", "availableCommands": [
                {"name": "compact", "description": "Compact the conversation"},
                {"name": "review", "description": "Review changes", "input": {"hint": "what to review"}}]})
        elif method in ("session/resume", "session/load"):
            if params["sessionId"] != "old":
                send({"jsonrpc": "2.0", "id": ident, "error": {"code": -32002, "message": "no such session"}})
                continue
            seen["opened"] = method
            if method == "session/load":  # the conversation, told again
                update("old", {"sessionUpdate": "user_message_chunk", "content": {"type": "text", "text": "hi"}})
                update("old", {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "OLD"}})
            send({"jsonrpc": "2.0", "id": ident, "result": {}})
        elif method == "session/prompt":
            s = params["sessionId"]
            update(s, {"sessionUpdate": "usage_update", "used": 1200, "size": 200000})
            update(s, {"sessionUpdate": "session_info_update", "title": "Login form"})
            update(s, {"sessionUpdate": "notice", "title": "Context compacted", "severity": "info"})
            texts = [b.get("text", "") for b in params["prompt"] if b.get("type") == "text"]
            report = {"session": s, "prompt": texts, **seen}
            update(s, {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": json.dumps(report)}})
            send({"jsonrpc": "2.0", "id": ident, "result": {"stopReason": "end_turn",
                                                           "usage": {"inputTokens": 10, "outputTokens": 5}}})
''')


def _agent(tmp_path, caps, **options):
    script = tmp_path / "agent.py"
    script.write_text(AGENT)
    config = providers.ACPAgentConfig("fake", sys.executable, [str(script), json.dumps(caps)], title="Fake")
    return acp.ACPAgent(config, cwd=tmp_path, settings=providers.AgentSettings(), mcp_servers=[], **options)


def test_the_agent_gets_pyzeds_knowledge_and_reports_its_commands_context_and_title(tmp_path):
    agent = _agent(tmp_path, {"system": True}, system_prompt="You are in Pyzed Design.")
    events = []
    try:
        report = json.loads(agent.run("hello", on_event=events.append))
    finally:
        agent.close()
    assert report["system"] == "You are in Pyzed Design." and report["opened"] == "new"
    assert report["prompt"] == ["hello"]  # nothing earlier to tell
    assert [c["name"] for c in agent.commands] == ["compact", "review"] and agent.commands[1]["hint"] == "what to review"
    assert agent.context == {"used": 1200, "size": 200000} and agent.title == "Login form"
    assert agent.usage == {"input": 10, "output": 5}
    kinds = [e.kind for e in events]
    assert {"commands", "usage", "title", "notice"} <= set(kinds)
    notice = next(e for e in events if e.kind == "notice")
    assert notice.text == "Context compacted" and notice.args["severity"] == "info"


def test_an_agent_without_system_prompts_still_works(tmp_path):
    agent = _agent(tmp_path, {}, system_prompt="Pyzed")
    try:
        report = json.loads(agent.run("hello"))
    finally:
        agent.close()
    assert report["system"] == ""  # it was not sent: the agent did not say it takes one


@pytest.mark.parametrize("caps, opened", [({"resume": True}, "session/resume"), ({"load": True}, "session/load")])
def test_a_saved_conversation_continues_in_its_session(tmp_path, caps, opened):
    earlier = [{"role": "user", "content": [{"type": "text", "text": "hi"}]},
               {"role": "assistant", "content": [{"type": "text", "text": "OLD"}]}]
    agent = _agent(tmp_path, caps, session="old", messages=list(earlier))
    try:
        report = json.loads(agent.run("go on"))
    finally:
        agent.close()
    assert report["session"] == "old" and report["opened"] == opened
    assert report["prompt"] == ["go on"]  # the agent has the conversation: it is not told again
    # session/load tells the conversation again: Pyzed already has it, so nothing is added twice
    assert [m["content"][0]["text"] for m in agent.messages if m["role"] == "assistant"].count("OLD") == 1


def test_a_conversation_the_agent_cannot_continue_goes_as_context(tmp_path):
    earlier = [{"role": "user", "content": [{"type": "text", "text": "Make a login form"}]},
               {"role": "assistant", "content": [{"type": "text", "text": "Done"},
                                                 {"type": "tool_use", "id": "1", "name": "add_controls", "input": {}}]}]
    agent = _agent(tmp_path, {"resume": True}, session="gone", messages=list(earlier))
    try:
        report = json.loads(agent.run("Now a password field"))
        again = json.loads(agent.run("And a button"))
    finally:
        agent.close()
    assert report["session"] == "fresh" and agent.opened == "new"
    context, asked = report["prompt"]
    assert "User: Make a login form" in context and "Assistant: Done" in context and "add_controls" in context
    assert asked == "Now a password field"
    assert again["prompt"] == ["And a button"]  # told once


def test_transcript_keeps_the_end_of_a_long_conversation():
    messages = [{"role": "user", "content": [{"type": "text", "text": "x" * 100}]},
                {"role": "user", "content": "the end"}]
    text = acp.transcript(messages, limit=20)
    assert text.startswith("…") and text.endswith("User: the end")


def test_sse_servers_go_only_to_agents_that_take_them(tmp_path):
    config = providers.MCPServerConfig("events", url="http://example.com/sse")
    entry = acp.mcp_entries([config])[0]
    assert entry["type"] == "sse"
    agent = acp.ACPAgent(providers.ACPAgentConfig("x", "x"), cwd=tmp_path, settings=providers.AgentSettings(),
                         mcp_servers=[entry])
    assert agent._servers() == []
    agent.capabilities = {"mcpCapabilities": {"sse": True}}
    assert agent._servers() == [entry]


def test_the_thread_keeps_the_agents_session():
    thread = agents.Thread(acp_session="abc", context_size=200000)
    again = agents.Thread.from_dict(json.loads(json.dumps(thread.to_dict())))
    assert again.acp_session == "abc" and again.context_size == 200000


# -- agents outside the designer --------------------------------------------------------------------------

def test_a_running_designer_is_found_and_called(tmp_path):
    @agents.tool
    def shout(text: str) -> str:
        """Shouts."""
        return text.upper()

    calls = []
    server = mcp_host.ToolServer(agents.Agent(tools=[shout]), name="pyzed_designer", instructions="Use me.",
                                 on_call=lambda name, args: calls.append(name))
    folder = tmp_path / "live"
    path = mcp_host.publish(server, str(tmp_path / "app"), folder=folder)
    try:
        assert path is not None and (os.name == "nt" or (path.stat().st_mode & 0o777) == 0o600)
        # a designer that ended leaves its file behind: it is not offered, and the file goes
        stale = folder / "999999-pyzed_designer.json"
        stale.write_text(json.dumps({"url": "http://127.0.0.1:1/x", "token": "t", "pid": 2 ** 22 + 12345}))
        found = mcp_host.designers(folder, near=tmp_path / "app" / "ui")
        assert [f["url"] for f in found] == [server.url] and not stale.exists()
        live = mcp_host.LiveDesigner(found[0])
        assert live.project == str(tmp_path / "app") and live.instructions() == "Use me."
        assert [t["name"] for t in live.tools()] == ["shout"]
        assert live.call("shout", {"text": "hi"})["content"][0]["text"] == "HI" and calls == ["shout"]
        with pytest.raises(ValueError):
            mcp_host.LiveDesigner({"url": "http://example.com/mcp", "token": "x"})
    finally:
        mcp_host.unpublish(path)
        server.close()
    assert mcp_host.designers(folder) == []


def test_pyzeds_mcp_server_drives_the_open_designer(tmp_path, monkeypatch):
    pytest.importorskip("mcp")
    from pyzed.mcp import create

    monkeypatch.setenv("PYZED_CONFIG_DIR", str(tmp_path / "config"))

    @agents.tool
    def get_document() -> dict:
        """The open document."""
        return {"controls": ["ok"]}

    @agents.tool
    def picture() -> object:
        """A picture."""
        return ["the form", agents.Image(b"\x89PNG\r\n\x1a\n" + b"0" * 16)]

    server = create(root=str(tmp_path))

    def text_of(result):
        content = result.content if hasattr(result, "content") else result
        content = content[0] if isinstance(content, tuple) else content
        return content

    async def closed():
        status = json.loads(text_of(await server.call_tool("designer_status", {}))[0].text)
        assert status["open"] is False
        with pytest.raises(Exception, match="not open"):
            await server.call_tool("designer", {"tool": "get_document"})

    asyncio.run(closed())
    editor = mcp_host.ToolServer(agents.Agent(tools=[get_document, picture]), name="pyzed_designer",
                                 instructions="The editor.")
    path = mcp_host.publish(editor, str(tmp_path))
    try:
        async def open_():
            status = json.loads(text_of(await server.call_tool("designer_status", {}))[0].text)
            assert status["open"] and status["project"] == str(tmp_path) and status["instructions"] == "The editor."
            assert {t["name"] for t in status["tools"]} == {"get_document", "picture"}
            doc = text_of(await server.call_tool("designer", {"tool": "get_document"}))
            assert json.loads(doc[0].text) == {"controls": ["ok"]}
            shot = text_of(await server.call_tool("designer", {"tool": "picture"}))
            assert shot[0].text == "the form" and shot[1].type == "image"
            with pytest.raises(Exception, match="nope"):
                await server.call_tool("designer", {"tool": "nope"})

        asyncio.run(open_())
    finally:
        mcp_host.unpublish(path)
        editor.close()

    async def no_code():
        tools = {t.name for t in await create(allow_code=False).list_tools()}
        assert "designer" not in tools and "designer_status" not in tools

    asyncio.run(no_code())


# -- the designer under the agent's control ------------------------------------------------------------------

def _designer(tmp_path):
    from pyzed.designer.agent_panel import AgentController
    from pyzed.designer.app import Designer

    d = Designer(tmp_path / "main.pzform", language_servers=False)
    d.agent = AgentController(d, store=agents.ThreadStore(tmp_path / "threads"))
    return d, {t.name: t for t in __import__("pyzed.designer.agent_tools", fromlist=["x"]).designer_tools(d)}


def test_the_agent_runs_editor_commands_and_switches_tabs(tmp_path):
    d, tools = _designer(tmp_path)
    tools["add_controls"].func(controls=[{"type": "button", "name": "ok"}, {"type": "button", "name": "cancel"}])
    names = {c["id"] for c in tools["list_commands"].func()}
    assert {"undo", "group_row", "several_sizes"} <= names and not names & {"save", "run", "export", "open"}
    tools["select_controls"].func(names=["ok", "cancel"])
    tools["run_command"].func(command="group_row")
    row = next(c for c in d.doc.form.controls if c.type == "row")
    assert d.doc.form.get("ok").parent == row.name
    tools["run_command"].func(command="undo")
    assert d.doc.form.get("ok").parent is None
    on = tools["run_command"].func(command="several_sizes")["on"]
    assert on is d.several_sizes is True
    with pytest.raises(ValueError, match="unknown command"):
        tools["run_command"].func(command="save")
    from pyzed.designer.scene import new_component

    new_component("Card", tmp_path / "card.pzcomp").save()
    d.open_path(tmp_path / "card.pzcomp")
    tabs = tools["list_tabs"].func()
    assert len(tabs) == 2 and tabs[1]["active"] and tabs[1]["kind"] == "component"
    tools["switch_tab"].func(tab="0")
    assert d.active_doc == 0 and d.doc.form.get("ok") is not None
    with pytest.raises(ValueError, match="unsaved"):
        tools["close_tab"].func(tab="0")
    tools["close_tab"].func(tab="1")
    assert len(d.docs) == 1


def test_the_agent_animates_controls(tmp_path):
    d, tools = _designer(tmp_path)
    tools["add_control"].func(type="button", name="send")
    info = tools["update_control"].func(name="send", animations=[{"preset": "fade_in_up", "on": "mount"},
                                                               {"preset": "pulse"}])
    assert info["animations"] == [{"preset": "fade_in_up", "on": "mount"}, {"preset": "pulse", "on": "mount"}]
    with pytest.raises(ValueError, match="unknown preset"):
        tools["update_control"].func(name="send", animations=[{"preset": "explode"}])
    with pytest.raises(ValueError, match="unknown trigger"):
        tools["update_control"].func(name="send", animations=[{"preset": "pulse", "on": "sometimes"}])
    tools["update_control"].func(name="send", animations=[])
    assert not d.doc.form.get("send").animations


def test_the_agent_designs_a_components_properties_events_and_bindings(tmp_path):
    from pyzed.designer.scene import new_component

    d, tools = _designer(tmp_path)
    with pytest.raises(ValueError, match="open a component"):
        tools["set_component_property"].func(name="title")
    new_component("Card", tmp_path / "card.pzcomp").save()
    d.open_path(tmp_path / "card.pzcomp")
    tools["add_control"].func(type="label", name="heading")
    info = tools["set_component_property"].func(name="title", type="str", default="'Hello'",
                                              description="The heading")
    assert {"name": "title", "type": "str", "default": '"Hello"', "public": True,
            "description": "The heading"} in info["properties"]
    assert "title: str = 'Hello'" in d.doc.code
    info = tools["set_component_event"].func(name="opened", description="When it opens")
    assert info["custom_events"] == {"opened": "When it opens"}
    assert tools["bind_property"].func(control="heading", prop="text", expression="title")["bindings"] == {
        "heading": {"text": "title"}}
    with pytest.raises(SyntaxError):
        tools["bind_property"].func(control="heading", prop="text", expression="title +")
    info = tools["set_component_property"].func(name="title", new_name="heading_text")
    assert d.doc.scene.bindings == {"heading": {"text": "heading_text"}}  # the binding follows the rename
    info = tools["set_component_property"].func(name="heading_text", remove=True)
    assert info["properties"] == []
    assert "custom_events" in tools["get_document"].func()


def test_the_designer_serves_agents_outside_it(tmp_path, monkeypatch):
    monkeypatch.setenv("PYZED_CONFIG_DIR", str(tmp_path / "config"))
    d, _ = _designer(tmp_path)
    c = d.agent
    c.settings.serve_editor = True
    c.serve_outside(True)
    try:
        found = mcp_host.designers()
        assert len(found) == 1 and found[0]["name"] == "pyzed_designer"
        live = mcp_host.LiveDesigner(found[0])
        assert "Pyzed Design" in live.instructions()
        names = {t["name"] for t in live.tools()}
        assert {"add_controls", "run_command", "list_tabs", "try_form", "set_component_property"} <= names
        assert "write_file" not in names  # the agent has its own files and shell
        result = {}

        def call():
            result.update(live.call("add_control", {"type": "button", "name": "go"}))

        import threading

        worker = threading.Thread(target=call)
        worker.start()
        for _ in range(2000):  # the UI thread runs the tool, as for the panel's agents
            c.poll()
            if not worker.is_alive():
                break
            time.sleep(0.005)
        worker.join(5)
        assert not result.get("isError"), result
        assert d.doc.form.get("go") is not None and c.outside_seen
    finally:
        c.set_serve_editor(False)
    assert mcp_host.designers() == [] and not c.settings.serve_editor


# -- only ACP agents in the panel ---------------------------------------------------------------------------

def _wait(d, done, seconds=30.0):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        d.agent.poll()
        if done():
            return
        time.sleep(0.01)
    raise AssertionError("timed out")


def test_only_acp_agents_answer_in_the_panel(tmp_path, monkeypatch):
    from pyzed.designer import agent_panel, agent_thread
    from pyzed.designer.agent_panel import INLINE_SYSTEM, AgentController
    from pyzed.designer.app import Designer

    script = tmp_path / "agent.py"
    script.write_text(AGENT)
    path = tmp_path / "agents.json"
    monkeypatch.setattr(providers, "config_path", lambda: path)
    providers.save(providers.AgentSettings(model="anthropic:claude-opus-5-5"), path)
    d = Designer(tmp_path / "main.pzform", language_servers=False)
    d.agent = c = AgentController(d, store=agents.ThreadStore(tmp_path / "threads"))
    t = d.theme
    assert not c.ready and c.models() == []
    assert agent_thread.thread_view(c, t) is not None and agent_panel.settings_view(d, t) is not None
    c.send("hi")  # no agent yet: the picker opens
    assert c.error == "Pick an AI agent first." and c.menu == "model" and not c.thread.messages
    # an API-key model from before only ACP agents: the first ACP agent takes over
    fake = providers.ACPAgentConfig("fake", sys.executable, [str(script), json.dumps({"system": True})],
                                    title="Fake")
    providers.save(providers.AgentSettings(model="anthropic:claude-opus-5-5", acp_agents=[fake]), path)
    d.agent = c = AgentController(d, store=agents.ThreadStore(tmp_path / "threads"))
    assert c.settings.model == "acp:fake" and c.ready and c.models() == ["acp:fake"]
    assert c.agent_label() == "Fake" and agent_panel.settings_view(d, t) is not None
    # inline assist asks the ACP agent too, in a session of its own without tools
    d.doc.add("button", 10, 10)
    d.open_default_event("button1")
    c.open_inline()
    c.set_inline("print hi")
    try:
        c.submit_inline()
        _wait(d, lambda: not c.inline.running)
    finally:
        c.shutdown()
    report = json.loads(c.inline.answer)  # the fake agent answers with what it got, not with code
    assert c.inline.error == "The answer had no code."
    assert report["system"] == INLINE_SYSTEM and "print hi" in report["prompt"][0]
    assert "def button1_click" in report["prompt"][0]
