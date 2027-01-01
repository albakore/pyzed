---
title: Pyzed for AI agents
description: "Pyzed is an AI-native Python GUI framework: an MCP server, llms.txt, editor rules, an agent inside Pyzed Design and pyzed.agents let AI agents build, check and see desktop apps."
section:
  eyebrow: "AI"
  icon: "comment-alt"
sidebar:
  order: 0
  label: Overview
---

:::tip[Works with any model]
Everything in this section works with Claude, GPT, Gemini, local models through Ollama and any MCP client. Nothing here is required to use Pyzed.
:::

:::caution[Provisional]
`pyzed.agents` and the MCP server (`pyzed.mcp`) are provisional in Pyzed 1.x: a minor release may still adjust
details, and every change is listed under *Breaking Changes* in the [release notes](/pyzed/changelog/).
:::

Pyzed is built to be written **with** AI agents, and to put AI **inside** your apps. An agent connected to Pyzed
does not guess an API from memory: it looks up the exact signature of every component, follows Pyzed's rules,
checks the code it writes and renders a screenshot of the window to see the result, all without opening a window.

```mermaid
flowchart LR
    subgraph You["Your editor or agent"]
        A["AI agent<br/>(Cursor, VS Code, Zed,<br/>Claude Desktop...)"]
    end
    subgraph Pyzed["Pyzed"]
        M["MCP server<br/><code>pyzed mcp</code>"]
        K["Knowledge<br/>components · icons · themes · docs"]
        G["Generators<br/>new_app · new_component · new_form"]
        V["Checks<br/>validate_code · validate_form · review_design"]
        S["Off-screen renderer<br/>screenshot"]
    end
    D["Docs as text<br/>llms.txt · page.md"]
    A -- "tools over stdio" --> M
    M --> K & G & V & S
    A -. "reads" .-> D
    S -- "PNG" --> A
    A -- "writes" --> P["Your Pyzed app"]
```

## Three ways to work with AI

| | What it is | Start here |
| --- | --- | --- |
| **Agents that write Pyzed** | Connect any agent that speaks [MCP](https://modelcontextprotocol.io) and it gets Pyzed's components, docs, generators, checks and screenshots. Agents without MCP can read the docs as plain text. | [MCP server](/pyzed/ai/mcp/), [llms.txt and editor rules](/pyzed/ai/llms-txt/) |
| **The agent in Pyzed Design** | The visual designer has an agent panel where Claude Code, Codex, Gemini CLI or any ACP agent places controls, wires events, writes handlers and creates forms, components and whole apps with your own account; it sees images and uses MCP servers, with every change undoable. | [Agent in Pyzed Design](/pyzed/ai/agent-composer/), [API keys](/pyzed/ai/api-keys/) |
| **AI inside your app** | `pyzed.agents` talks to many model providers with tools and streaming, and Pyzed's async model streams answers into the UI without freezing it. | [Building AI apps](/pyzed/ai/ai-apps/) |

## Why agents write good Pyzed code

- **One way to build a UI.** State on the app, `view()` returns widgets, events call methods. There is no
  widget tree to mutate, no layout manager to pick and no `mainloop` threading rules to remember, so there are
  fewer ways for generated code to go wrong.
- **Everything is looked up, not guessed.** `describe_component("ui.table")` returns the real signature and
  parameter docs of the installed version, and `validate_code` rejects parameters that don't exist
  (`heigth=8`), side effects in `view()` and lambdas in loops before the code ever runs.
- **The agent can see.** The `screenshot` tool renders the app off-screen (no display, no GPU) and returns a PNG,
  so the agent can check the layout and fix it, like a person would.
- **Docs made for machines too.** Every page of this site exists as Markdown (`/pyzed/<page>.md`), the whole site
  as [`llms.txt`](/pyzed/llms.txt) and [`llms-full.txt`](/pyzed/llms-full.txt), and the package ships typed stubs
  (`.pyi`) that editors and agents read.
- **Blocks to start from.** The [Blocks](/pyzed/blocks/) are complete, tested screens an agent can read with
  `read_example("blocks/dashboard")` and adapt, instead of starting from a blank file.
- **Rules of a professional designer and engineer.** The [design rules](/pyzed/ai/design/) (hierarchy, spacing,
  typography, theme tokens, states, feedback, accessibility) and the [architecture rules](/pyzed/ai/app-architecture/)
  (layers, state, effects, security, testing) come with the MCP server, and `review_design` checks code against them.

## What an agent can do with Pyzed

| Ask | What happens |
| --- | --- |
| *"Build a Pomodoro timer with a progress bar"* | Reads the best practices, looks up `ui.progress`, writes the app, validates it and looks at a screenshot. See the [worked example](/pyzed/ai/prompting/#a-worked-example). |
| *"Make a reusable rating component"* | Generates a `pz.Component` with props, state and events that also shows up in Pyzed Design's Insert panel. |
| *"Create a customer form with validation"* | Generates a `.pzform` and its handlers module, checks both with `validate_form` and anchors what does not fit in a narrow window. |
| *"Start from the kanban block and load the cards from SQLite"* | Reads the block, keeps the UI and swaps the sample data for a query. |
| *"Why is my list not scrolling?"* | Reads the layout guide and the component docs, then fixes the code. |
| *"Add a chat with a local model"* | Uses `pyzed.agents` or an OpenAI-compatible HTTP call, streaming into the UI. |

## Quick start

1. Install Pyzed with the MCP extra: `pip install "pyzed-ui[mcp]"` (or let the agent run it with `uvx`).
2. Add the server to your agent, for example in `.cursor/mcp.json` or `.vscode/mcp.json`, as shown in
   [MCP server](/pyzed/ai/mcp/#connect-your-agent).
3. Drop the [`AGENTS.md` template](/pyzed/ai/llms-txt/#agentsmd-for-a-pyzed-project) in your project, then ask
   for what you want. The [prompting guide](/pyzed/ai/prompting/) has prompts that work well.
