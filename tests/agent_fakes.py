"""A scripted agent for the Agent panel's tests: Pyzed's agent loop over a fake ``stream_turn`` stands in for
an ACP agent (the panel only talks to ACP agents), so the tests see the same tools, confirmations and events."""

from __future__ import annotations

from typing import Any, Callable, Optional

from pyzed import agents
from pyzed.agents import providers
from pyzed.designer import agent_tools
from pyzed.designer.agent_panel import AgentController

#: The name of the scripted agent in the settings.
NAME = "scripted"


def factory(stream: Callable[..., Any]) -> Callable[[AgentController, str], Any]:
    """Makes the agent of a thread: the designer's tools and the enabled skills, answered by ``stream``."""

    def make(c: AgentController, name: str) -> Any:
        from pyzed.agents import skills as _skills

        found = _skills.enabled(c.skills(), c.settings)
        # an ACP agent connects to the user's MCP servers itself
        servers = c.mcp.tools(lambda n, why: None) if c.settings.mcp_servers else []
        return agents.Agent(f"acp:{name}", tools=[*agent_tools.designer_tools(c.d), *_skills.tools(found), *servers],
                            system=c.system_text(), settings=c.settings, confirm=c._confirm, executor=c._execute,
                            messages=c.thread.messages, max_turns=150, stream=stream)

    return make


def add_agent(settings: providers.AgentSettings, name: str = NAME) -> None:
    """Adds an ACP agent called ``name`` to ``settings`` and makes it the default."""
    if settings.acp_agent(name) is None:
        settings.acp_agents.append(providers.ACPAgentConfig(name=name, command="scripted-agent"))
    settings.model = f"acp:{name}"


def panel(d: Any, store: agents.ThreadStore, stream: Optional[Callable[..., Any]] = None) -> AgentController:
    """An Agent panel for ``d`` whose agent answers with ``stream``."""
    c = AgentController(d, store=store, agent_factory=factory(stream) if stream is not None else None)
    add_agent(c.settings)
    c.thread.model = c.settings.model
    return c
