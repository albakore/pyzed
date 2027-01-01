---
title: The agent in Pyzed Design
description: "The AI agents of Pyzed Design at a glance: Claude Code, Codex, Gemini CLI or any ACP agent builds forms, components and whole apps with your own account, sees images and uses MCP servers."
sidebar:
  order: 2
  label: Agent in Pyzed Design
---

Pyzed Design, the visual designer, has an AI agent in its right dock: Claude Code, Codex, Gemini CLI, GitHub Copilot
or any agent of the [Agent Client Protocol](https://agentclientprotocol.com), with your own account and plan. You
describe a screen in words and the agent
places the controls, wires the events, writes the Python handlers, creates new forms, components or a whole project,
looks at the result and checks its own code. Every change it makes to the open form is an ordinary undo step, and
**Reject** puts back everything a run touched.

![The agent added a switch and wired its event](../../../../screenshots/designer-agent.png)

This page is a summary. The complete manual, with every button, command and setting, is
[Pyzed Design → AI agents](/pyzed/editor/ai-agents/).

## At a glance

| Feature | What it does | Details |
| --- | --- | --- |
| **Composer** | A message box: <kbd>@</kbd> attaches the selection, the form, its code, a control or a file; <kbd>/</kbd> runs commands such as `/app`, `/fix`, `/tidy` and `/look`. | [The panel](/pyzed/editor/ai-agents/#the-panel) |
| **Any ACP agent** | Claude Code, Codex, Gemini CLI and GitHub Copilot in one click, or any agent of the ACP registry. Each signs in with your account (Claude Pro or Max, ChatGPT, Google, GitHub); its own options (mode, model, effort) are in the message box. | [External agents](/pyzed/editor/ai-agents/#external-agents) |
| **Permissions** | **Ask before writing** (the default), **Bypass permissions**, **Read only** and **Chat only**. Edits to the open form never ask, since they can be undone. | [Permissions](/pyzed/editor/ai-agents/#the-panel) |
| **Images** | Attach or paste pictures, or a screenshot of the form; the agent also looks at the form itself with `screenshot_form`. | [Images](/pyzed/editor/ai-agents/#images) |
| **Whole apps** | `/app` creates a project, adds packages, writes forms and components, looks at them and runs the checks. | [Building an application](/pyzed/editor/ai-agents/#building-an-application) |
| **MCP servers** | Hand the agent any Model Context Protocol server (local command or URL); their secrets go to the keychain. | [MCP servers](/pyzed/editor/ai-agents/#mcp-servers) |
| **The whole editor** | The agent gets the editor's tools over MCP and Pyzed's knowledge in its instructions; agents outside Pyzed Design reach the open editor through Pyzed's MCP server. | [External agents](/pyzed/editor/ai-agents/#external-agents) |
| **Inline assist** | <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> in the code editor rewrites a handler or the file in place. | [Inline assist](/pyzed/editor/ai-agents/#inline-assist) |
| **Credentials** | No API keys: each agent signs in with your account. Secrets of agents and MCP servers live in the system keychain, never in settings or the project. | [API keys and credentials](/pyzed/ai/api-keys/) |

![Adding context with @](../../../../screenshots/designer-agent-mention.png)

## A first session

1. Open the panel: the **Agent** tab in the right dock, or <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd>.
2. Pick an agent: **Claude Code**, **Codex**, **Gemini CLI** or **GitHub Copilot** (they need
   [Node.js](https://nodejs.org) 22 or later), or any other ACP agent. It asks you to sign in with your account the
   first time.
3. Ask for a screen: *"A customer form: name, email, a country drop-down and Save / Cancel; Save validates the email
   and shows a toast"*. Then refine it: select controls and ask, attach a mock-up, or run `/look` and `/fix`.
4. Review the run with **Keep** or **Reject**, and press <kbd>F5</kbd> to run the form.

Tips for good prompts are in [Getting good results](/pyzed/editor/ai-agents/#getting-good-results) and the
[prompting guide](/pyzed/ai/prompting/).

## The same agent in your own app

The panel runs on `pyzed.agents`, which any Pyzed app can use: ACP agents, an agent loop with the main model
providers, keychain storage, images, MCP servers, tools written as Python functions and streamed events. See
[Building AI apps](/pyzed/ai/ai-apps/) and [AI agents in your app](/pyzed/guides/agents/).
