---
title: AI agents
description: "The Agent panel of Pyzed Design: an AI agent that builds forms and components and writes their Python code, with inline assist and several model providers."
sidebar:
  order: 10.5
---

The **Agent** panel (right dock, next to Properties and Events) is an AI agent. Describe
what you want and it reads the open form, adds and arranges controls, wires events, writes the handlers, creates
new forms and components, and checks its own code. Every change it makes is an ordinary undo step, and you can
reject the whole run at once.

The agent can be **any agent that speaks the [Agent Client Protocol](https://agentclientprotocol.com)** (ACP):
Claude Code, Codex (ChatGPT), Gemini CLI, GitHub Copilot or any of the [ACP registry](#external-agents), with your
own account and plan. Pyzed hands it the whole editor and all of Pyzed's knowledge. **Pyzed Agent**, the built-in
one, works with an API key of any provider instead.

![The agent added a switch and wired its event](../../../../screenshots/designer-agent.png)

## Getting started

1. Open the panel: the **Agent** tab in the right dock, **View → Panels → Agent**, or <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>A</kbd>.
2. The first time, the panel asks you to **pick an AI agent**. **Claude Code**, **Codex**, **Gemini CLI** and
   **GitHub Copilot** are one click away: Pyzed adds the agent and starts a thread with it, and the agent asks you to
   sign in with your account the first time ([how](#external-agents)). They need [Node.js](https://nodejs.org) 22
   or later. **Any other ACP agent…** opens the registry. Below, **Or Pyzed Agent with an API key** lists the main
   providers: click one to [sign in with the browser](#signing-in), or **All providers…** for the rest.
3. Type what you want and press <kbd>Enter</kbd>.

![The first time: Claude Code, Codex, Gemini CLI or GitHub Copilot in one click, or Pyzed Agent with an API key](../../../../screenshots/designer-agent-pick.png)

Claude needs the optional dependencies (`anthropic` and `keyring`); the compiled Pyzed Design already has them:

```bash
pip install "pyzed-ui[agents]"     # or: uv add "pyzed-ui[agents]"
```

![An empty thread: the whole panel is the message editor](../../../../screenshots/designer-agent-empty.png)

### Signing in

Signing in happens inside Pyzed Design; no other program is needed.

- **Anthropic (Claude), OpenAI, Gemini, xAI, Mistral, DeepSeek, Groq**: these providers don't let other apps
  sign in with OAuth (Anthropic's subscription sign-in is only for its own apps), so Pyzed signs in through a
  page of its own. Your browser opens a **Connect … to Pyzed Design** page served by Pyzed on this computer
  (`127.0.0.1`, a one-time address); it links to the provider's API keys page. Create a key there and paste it
  on Pyzed's page, or just click the key's **Copy** button: Pyzed notices the copied key too. Pyzed checks the key
  with the provider, saves it in the system keychain, loads the provider's models and comes back to the front,
  so you can close the tab and keep working. While it waits, a **Signing in** card offers **Paste key** (read the
  clipboard now), **Open the key page** and **Cancel**. The clipboard is read only while that card is showing (at
  most five minutes), and only a text that looks like that provider's key is used. The local page only accepts a
  key sent from itself: other sites and other host names can't reach it. To use your Claude Pro or Max plan
  instead of a key, see [Your Claude subscription](#your-claude-subscription).
- **OpenRouter**: real OAuth with PKCE. You approve Pyzed on OpenRouter's page and the key it issues comes back to
  Pyzed directly; nothing to copy.
- **GitHub Copilot**: **Sign in with GitHub** uses GitHub's device flow. Pyzed opens
  `github.com/login/device` and shows a short code; type it there, approve Pyzed, and the token comes back on its
  own (the card has a button to copy the code, and **Cancel**). It reaches the models of your GitHub account and Copilot
  plan through GitHub Models. Signing in needs a GitHub App client ID in the provider's settings; without one,
  **Sign in with a token** takes a fine-grained personal access token with the **Models** permission.
- **Google Vertex AI**: **Sign in with Google** opens Google's consent page (OAuth with PKCE) and the token comes
  back to Pyzed; it is refreshed on its own. If you already ran `gcloud auth application-default login`, those
  credentials are used and nothing else is needed. Pick the **Google Cloud project** (with Vertex AI enabled)
  in the provider's settings, or click **List my projects**.
- **Anthropic without a key**: [workload identity federation](#claude-without-an-api-key) exchanges a token from
  your identity provider for a short-lived Claude token.
- **Ollama, LM Studio**: nothing to sign in to. Clicking them asks the local server for its models.

You can always paste a key by hand in the [settings](#settings) or set the provider's environment variable.

![Signing in to Anthropic: the key page is open and Pyzed waits for the copied key](../../../../screenshots/designer-agent-connect.png)

## The panel

The panel looks and works like Zed's Agent Panel. The same thread view is used for Pyzed Agent and for
[external agents](#external-agents) such as Claude Code, Codex or Gemini CLI.

| Part | What it does |
| --- | --- |
| **Toolbar** | The agent's icon and the thread's title (**New Pyzed Agent Thread** while it is empty). Click the title to rename it. On the right: **+** (a new thread with Pyzed Agent or any [external agent](#external-agents), and **Add more agents**), **full screen** (the panel fills the window; click again to put it back in its dock) and **⋯**. |
| **⋯ menu** | **Current Thread** (**Rename Thread**, **Copy Thread as Markdown**, **Open Thread as Markdown**), **MCP Servers** (**Add Server…**), **Context** (**Skills** and **Open Project Rules** / **Create Project Rules**, the project's `AGENTS.md`), **Settings**, **Thread History** and **Show Thinking**. With an external agent, also **Reauthenticate** and **Reload Agent** (its program starts again). |
| **Your messages** | Cards in the editor's color. Click one to edit it: <kbd>Enter</kbd> (or the ↵ button) sends it again from that point and replaces what followed; <kbd>Esc</kbd> or ✕ cancels. See [Editing a message and checkpoints](#editing-a-message-and-checkpoints). External agents keep their own history, so their messages can't be edited yet, as in Zed. |
| **The agent's answer** | Markdown. Its reasoning is folded under **Thinking** (click it to read it). Drag over any text of the thread to select it (double-click a word, triple-click a paragraph) and press <kbd>Ctrl</kbd>+<kbd>C</kbd>. Right-click the thread for **Copy**, **Select all**, **Copy This Agent Response**, **Copy Thread as Markdown** and **Scroll to Top**. |
| **Tool calls** | One line per step, as it happens: the icon of the kind of step, what the agent does (**Adding controls**, **Read file**…) and what it works on. Click a line to see its input and output. Edits and commands are cards: the diff, or the command's output while it runs. A long diff shows its first lines and **… N more lines** unfolds it; long lines scroll sideways and a tall diff scrolls inside its card. A command too long for its header is cut there; unfold the card to read it whole (and copy it) above its output. A call that waits for your OK asks on its card: **Always allow**, **Allow** or **Reject**. A failed call shows a red ✕. |
| **End of a turn** | How long the agent took and how many tokens it wrote (`42s • 3.8k tokens`), **Copy This Agent Response** and, on the last turn, **Scroll to Top**. While it works, a spinner with the time and the tokens so far. |
| **Activity bar** | Attached to the top of the message editor, what needs your attention: a call **Awaiting Confirmation**, the **Plan** (`Current: …  2 left`; click it to see every step), the **Edits** (`2 files • +12 -3`, with **Review Changes**, **Reject All** and **Keep All**; unfold it for **Keep** or **Reject** on each file) and the [queued messages](#queued-messages). |
| **Message editor** | Grows with the text. <kbd>Enter</kbd> sends and <kbd>Shift</kbd>+<kbd>Enter</kbd> starts a new line. Type <kbd>@</kbd> to [add context](#adding-context-with-) and <kbd>/</kbd> for [commands](#commands-with-); in their list <kbd>↑</kbd> <kbd>↓</kbd> move, <kbd>Enter</kbd> picks and <kbd>Esc</kbd> closes. The arrows at its top right make it taller. An empty thread is all message editor, like in Zed. |
| **Left of the bottom row** | **+** (**Add context**: files, the form, its code, controls, **Attach images…**, **Paste image** and **Screenshot of the form**; see [Images](#images)), **Follow the Agent** (the crosshair: see [Watching the agent work](#watching-the-agent-work)), **Fast mode** (on Claude Opus 5.5 and Opus 5 through the Claude API: faster answers at a higher price), **Thinking** (the brain: lets Claude think before answering) and its **effort** (**Low**, **Medium**, **High**, **Extra high**, **Max**). The last three show for the models that have them. |
| **Right of the bottom row** | A small ring with how full the model's context window is (`48k / 1M`; yellow past 80% and red past 95%), the **profile**, the **model** (every provider with its models; one that is not set up offers **Connect…**) and **Send**. While the agent works, **Send** becomes **Stop**, or **Queue and Send** when there is text. |
| **Agent options** | With an external agent, the options it offers take the place of the profile and the model, as in Zed: its modes (Claude Code's **Default**, **Accept edits**, **Plan mode**…), its models (**Fable 5.1**, **Opus 5.5**, **Sonnet 5.5**, **Haiku 5.5**), its effort or reasoning level and anything else it lists. Claude Code and Codex run the latest version of their adapter, so new models show up on their own. Pyzed remembers what you pick for the next threads with that agent. |

The profile says what Pyzed Agent may do, like Zed's profiles:

| Profile | What the agent may do |
| --- | --- |
| **Write** | Edits forms, code and files and runs the app. Edits to the open form never ask (every change can be undone); with **Ask before writing files** on (the default, in the same menu) it asks before creating documents or writing files. |
| **Ask** | Reads only: answers questions and suggests code without changing anything, not even the open form. Looking at a form runs its code, so it asks first. |
| **Minimal** | No tools: a plain conversation with the model. |

### Editing a message and checkpoints

Click one of your messages to change it and send it again: the thread goes back to that point (what came after it
is replaced by the new answer), and so do the forms and code the agent changed after it. Everything after the
message you are editing is dimmed until you send it or cancel.

When the agent changed documents after a message, **Restore Checkpoint** shows above it. It puts those forms and
their code back as they were when you sent that message, without touching the thread. The checkpoints last while
Pyzed Design is open.

### Queued messages

You can keep writing while the agent works: <kbd>Enter</kbd> puts the message in a queue, shown in the activity
bar (**1 Queued Message**), and it is sent when the agent finishes. Unfold it to edit (it goes back to the message
editor) or remove a message. **Send Now** stops the agent so the next message goes right away; **Clear All**
empties the queue. A run that stops with an error or waits for a sign-in leaves the queue waiting.

![The model picker: the external agents first, then every provider](../../../../screenshots/designer-agent-models.png)

Each message carries a short note of where you are (the project and its environment, the open document with its
controls and code, the selected controls, the handler in the code editor), so "align these" or "validate this
field" refer to what you are looking at. Pyzed Agent also starts out knowing the controls (every type with its
props and events), the themes, the `pz.ui` components and Pyzed's best practices, so it builds right away instead
of looking them up first.

### Adding context with @

Type <kbd>@</kbd> (or click **+**) and pick what to attach: the **selection**, the open **form**, its **code**,
one of its **controls**, a **file** of the project (an image file goes as an image), or a **screenshot** of the
open form. Keep typing to filter the list; <kbd>Enter</kbd> picks the
highlighted row. What you pick shows as a chip above the message and its content goes with the message, so the
agent doesn't have to look for it. Files that may hold secrets (`.env`, keys…) are never offered.

![Adding context with @](../../../../screenshots/designer-agent-mention.png)

### Commands with /

Type <kbd>/</kbd> at the start of the message:

| Command | Does |
| --- | --- |
| `/new` | Starts a new thread. |
| `/app` | Starts a request to [build a whole application](#building-an-application). |
| `/history` | Shows the past threads. |
| `/settings` | Opens the AI agents settings. |
| `/form`, `/component` | Starts a request to generate a form or a component. |
| `/explain` | Explains the open form and its handlers. |
| `/fix` | Checks the form's code with `validate_code` and fixes what it finds. |
| `/tidy` | Aligns the controls and evens out the margins. |
| `/look` | Takes a screenshot of the form, looks at it and improves its layout and design. |

An [external agent](#external-agents) adds its own commands to the list (Claude Code's `/compact` or `/review`,
for example): picking one sends it to the agent, or waits for its text when it takes some.

### What the agent can do

| Tool | Does |
| --- | --- |
| `get_document` | Reads the open form or component: settings, every control with its rect, anchor, props, events and style, what does not fit in [other sizes](/pyzed/editor/several-sizes/), the selection and the code. |
| `add_controls`, `add_control`, `update_control`, `remove_controls` | Place a whole layout in one step, or one control; change, [anchor](/pyzed/editor/layouts/#anchors-responsive-free-layouts), move into a container, rename and delete controls. Types and props are checked against the real ones. |
| `set_form`, `select_controls` | Change the form's title, size, theme or style, and the other sizes you see it in; select controls so you see them. |
| `wire_event`, `set_handler`, `set_code` | Connect events and write one handler or the whole module (it must parse). |
| `new_document`, `save_document` | Create a new form or component next to the open one and open it in a tab; save. |
| `list_components`, `describe_component`, `search_icons`, `list_themes`, `read_docs`… | The same knowledge as the [MCP server](/pyzed/guides/mcp/): components, icons, themes and this documentation. |
| `validate_code`, `validate_form` | Check code and forms before handing them back. |
| `list_files`, `read_file`, `search_text`, `write_file` | Work with files of the project, never outside its folder. |
| `screenshot_form` | Renders the open form to a picture and looks at it, to check the layout as you see it, in its size or in a narrower or larger window. |
| `run_app` | Runs the app (the project's main form, or another form) in the project's own environment without showing a window, and returns what it printed (errors and tracebacks included) and a picture of its window. |
| `update_plan` | Shows the agent's plan as a checklist above the message box and keeps it current. |
| `list_commands`, `run_command` | Run any command of the menus and the command palette that works on the design: undo and redo, group the selection in a row, column or grid, bring to front, add auto layout, zoom, [Several sizes](/pyzed/editor/several-sizes/), show or hide docks, the grid or the quick bar. Saving, running and dialogs keep their own tools or stay yours. |
| `list_tabs`, `switch_tab`, `close_tab` | See the open tabs, bring one to the front, close one (never one with unsaved changes). |
| `try_form` | [Tries the form on the canvas](/pyzed/editor/try-on-the-canvas/) with its code, or goes back to its design. It runs code, so it asks first. |
| `update_control` with `animations` | Gives a control its [animations](/pyzed/editor/animations-and-effects/): a preset and a trigger (appearing, hover, a click, a new value, another control's event...). |
| `set_component_property`, `set_component_event`, `bind_property` | In a [component](/pyzed/editor/component-designer/): add, change or remove its properties and events, and bind a control's prop to them. |
| `get_project`, `create_project`, `add_dependency`, `check_project`, `open_document` | Read the open project (forms, components, dependencies, entry point), create a new one and open it, add a package with uv, run the project's checks and open any of its files in a tab. |
| `list_examples`, `read_example`, `new_form` | Pyzed's examples to learn from, and a starting form written for a description. |
| `mcp_<server>_<tool>` | The tools of the [MCP servers](#mcp-servers) you added. |

Tools that **create or write files** ask first while **Ask before writing files** is on: their card shows
**Always allow**, **Allow** and **Reject**. **Always allow** is remembered: **Settings → Permissions** lists those
tools, and **Ask again** undoes it. Turning **Ask before writing files** off skips the question. Changes to the open document never ask, since
they can be undone.

Code the agent wrote runs only with your OK. `screenshot_form` runs the form to look at it, so it asks while the
form has code of the agent that has not run yet; once you allow it, run the form or keep the changes, it stops
asking. A form or a component [being tried on the canvas](/pyzed/editor/try-on-the-canvas/) goes back to **Design**
when the agent changes its code. In a project in [restricted mode](/pyzed/editor/projects/#restricted-mode) the
agent runs nothing, and the project's own rules and skills are left out.

## Images

The agent can look at pictures: a mock-up to rebuild, a screenshot of a bug, the form as it looks now. Add them
with **+**:

- **Attach images…** opens the system's file dialog (PNG, JPEG, GIF or WebP, up to 5 MB each).
- **Paste image** takes the picture you copied (a screenshot, an image from the browser). **Ctrl+V** (**Cmd+V** on
  macOS) in the message box does the same when the clipboard holds a picture and no text.
- **Screenshot of the form** renders the open form and attaches it.

The form is drawn off-screen in a process of its own, with the project's packages. If the graphics driver cannot
draw without a window, the form opens in a window for a moment instead and that window is captured, on Windows,
macOS and Linux alike. A form whose code fails sends its error to the agent, which can then fix it.

They show as thumbnails above the message and in the thread. Tools can answer with images too: `screenshot_form`
and the tools of MCP servers that return pictures. The model must take images (Claude, GPT-4.1 and later, Gemini,
most vision models of Ollama…).

## Building an application

`/app` or a plain request ("Create an app to track my expenses") start a
whole application, not only a form. The agent knows the editor (projects, forms, components, styles, data
binding, the [MCP server](/pyzed/guides/mcp/) and these docs) and, in each message, what is open: the project
and its files, the form, the selection and the other tabs. It then:

1. Makes a plan with `update_plan`: a **Plan** card above the message box shows each step, ticks it off as it
   goes and folds away when everything is done (click its header to fold it yourself).
2. Creates a [project](/pyzed/editor/projects/) with `create_project` (or uses the open one) and adds the
   packages it needs with `add_dependency`.
3. Writes the forms and components, places their controls, wires the events and writes the code, reading
   Pyzed's examples and docs when it needs them, and saves them.
4. Looks at each form with `screenshot_form`, and runs `check_project` and `validate_code` until they pass.
5. Runs the app with `run_app`, reads its errors and the picture of its window, fixes what is wrong and runs it
   again until it starts cleanly. Then it tells you what it built and how to run it (<kbd>F5</kbd>).

It works on its own from start to end, for up to 150 model answers per message. For no interruptions, turn off
**Ask before writing files** in the profile menu; while it is on, the agent asks before writing files and before
running the app.

## Generating forms and components

**☰ → Generate with AI** has a form and a component (also in the command palette): both open the
panel with the start of the request written for you: finish the sentence and press <kbd>Enter</kbd>. For example:

> Create a new form for a customer: name, email, a country drop-down and Save / Cancel buttons; Save validates
> the email and shows a toast.

The agent creates `customer.pzform` and `customer.py`, opens them, places and aligns the controls, wires the
buttons and writes the handlers. With a component it creates the `.pzcomp` and its class, which then shows up
in the Insert panel like any [component](/pyzed/editor/component-designer/).

## Inline assist

In the code editor, <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>I</kbd> (or the ✦ button in its header) opens a bar over
the code. Describe the change and press <kbd>Enter</kbd>: the model rewrites the handler (or the whole file, in
whole-file mode) and the editor shows the result. **Undo** puts the previous code back, **Keep** closes the bar.
Nothing is applied to the form until you click **Apply**, as with your own edits.

![Inline assist over a handler](../../../../screenshots/designer-agent-inline.png)

## Settings

The settings open inside the panel, as in Zed: **⋯ → Agent settings**, **Settings → AI agents → AI agents
settings…** or **AI agents settings…** in the command palette. The arrow in the header goes back to the thread.
First come the everyday ones: the default model (with Claude's **Effort**, **Thinking** and **Fast mode** when
Pyzed Agent answers with Claude; an external agent's own options are in the message box), the model providers
and the permissions. **Advanced** unfolds the external agents, the MCP servers, the skills, the rules, Pyzed's MCP
in your agents and more options.

![Providers, keys and the agent's options](../../../assets/editor/agent-settings.png)

### Providers

| Provider | How to connect | Notes |
| --- | --- | --- |
| **Anthropic** | **Sign in with the browser**, API key, `ANTHROPIC_API_KEY` or [identity federation](#claude-without-an-api-key) | Claude models stream their reasoning summaries, use adaptive thinking and take effort and fast mode. An existing Anthropic CLI profile (`ant auth login`) is also used, but the CLI is not needed. |
| **OpenAI** | **Sign in with the browser**, API key or `OPENAI_API_KEY` | |
| **Google Gemini** | **Sign in with the browser**, AI Studio key or `GEMINI_API_KEY` | Through Gemini's OpenAI-compatible endpoint. |
| **OpenRouter** | **Sign in with the browser** (OAuth), API key or `OPENROUTER_API_KEY` | OAuth with PKCE: the key OpenRouter issues for Pyzed goes to the keychain. |
| **xAI**, **Mistral**, **DeepSeek**, **Groq** | **Sign in with the browser**, API key or `XAI_API_KEY`, `MISTRAL_API_KEY`, `DEEPSEEK_API_KEY`, `GROQ_API_KEY` | Their models are listed after signing in. |
| **GitHub Copilot** | **Sign in with GitHub** (device flow), a fine-grained token with the **Models** permission or `GITHUB_TOKEN` | The models of GitHub Models (`openai/gpt-4.1`, …) with your account's limits. Signing in needs a **GitHub App client ID** (or `PYZED_GITHUB_CLIENT_ID`). |
| **Google Vertex AI** | **Sign in with Google**, or the Google Cloud credentials of this computer (`gcloud auth application-default login`) | Gemini through Vertex AI's OpenAI-compatible endpoint, with no key. Needs a **Google Cloud project** and a **Location** (`global` by default); signing in with Google needs an **OAuth client** (Desktop app) whose secret goes to the keychain. |
| **Ollama**, **LM Studio** | Nothing: they run on your computer | Change the **Server URL** if they run elsewhere. |
| **OpenAI-compatible** | Server URL, and a key if the server needs one | vLLM, llama.cpp, a company gateway… |

Click a provider to open it: **Sign in with the browser** (see [Signing in](#signing-in)), paste a key and
**Save**, **Get a key** (opens the provider's key page), **Remove key**, and **Refresh models**, which asks the
provider for its list of models so they show up in the model picker.

![The Anthropic provider open in the AI agents settings: an API key field, Sign in with the browser, Get a key and the workload identity federation fields](../../../assets/editor/agent-settings-anthropic.png)

**Test the connection** checks the provider with what is set up and shows where the credentials come from.

### Claude without an API key

Open **Anthropic** and fill in **Workload identity federation**. A token from your identity provider (GitHub
Actions, Google Cloud, Azure, Okta, Kubernetes…) is exchanged for a short-lived Claude token, so no API key is
stored anywhere. First create the issuer and the federation rule in the Claude Console, then fill in:

| Field | What goes there |
| --- | --- |
| **Federation rule** | The rule's ID, `fdrl_…`. |
| **Organization ID** | Your organization's UUID. |
| **Service account** | `svac_…`, when the rule doesn't name one. Optional. |
| **Workspace** | `wrkspc_…` or `default`. Optional. |
| **Identity token** | Where the token comes from: a **File** (the path of the JWT, or `ANTHROPIC_IDENTITY_TOKEN_FILE`), a **Command** that prints a fresh one (for example `gcloud auth print-identity-token`) or a **Variable** (`ANTHROPIC_IDENTITY_TOKEN`). |

A saved API key wins over federation; remove it to use federation. The `ANTHROPIC_FEDERATION_RULE_ID`,
`ANTHROPIC_ORGANIZATION_ID` and `ANTHROPIC_IDENTITY_TOKEN_FILE` variables work too.

### MCP servers

**MCP servers** adds the tools of any [Model Context Protocol](https://modelcontextprotocol.io) server to the
agent's. **Add an MCP server** asks for:

- a **Name**;
- the **Command**, as you would type it in a terminal (`npx -y @modelcontextprotocol/server-github`,
  `uvx mcp-server-fetch`…), **or the URL** of a remote server (Streamable HTTP);
- **Secrets**: `NAME=value` pairs separated by `;`, passed as environment variables (or as headers for a URL).
  They go to the system keychain, never to `agents.json`.

**Test** starts the server and lists its tools; the switch turns it off without removing it. Their tools show
up as `mcp_<server>_<tool>`. Tools the server doesn't mark as read-only ask first while **Ask before writing files** is
on, like file writes; with the **Ask** profile they are left out.

### External agents

**External agents** run Claude Code, Gemini CLI, Codex or any agent that speaks the
[Agent Client Protocol](https://agentclientprotocol.com) inside the panel, as in Zed:

- **Install from registry** lists the agents of the [ACP registry](https://agentclientprotocol.com/registry)
  with a search box. **Install** downloads the agent for your system (a program, or a package run with `npx` or
  `uvx`) into Pyzed's settings folder and adds it. When the registry has a newer version, its row offers
  **Update**; **Uninstall** removes it and its files.
- **Add custom agent** takes any command, its arguments and its secrets.

Start a thread with an agent from the **+** menu, or pick it in the model picker under **External agents**. The
switch on each row hides it without removing it.

The agent runs as its own program in the project folder and signs in its own way. When it needs a sign-in, the
thread shows **Sign in to …** with one button per way the agent offers, as in Zed:

- **In the browser** (a globe): the agent opens its sign-in page and the panel waits; once you approve, Pyzed
  comes back to the front and sends your message.
- **In a terminal**: the agent's login (for example `claude /login` or `gemini` with its login option) opens in a
  terminal; the panel checks every few seconds and goes on by itself when you are signed in.
- **With a key**: the agent reads a key from a variable; Pyzed opens the page to get one and the agent's
  **Secrets**, where it is kept in the keychain.

Under WSL the browser and the terminal are the ones of Windows. Pyzed answers its requests: it reads and writes files only inside the project and never
the ones that may hold secrets, and asks before acting according to the profile (**Ask** allows
only reads, **Minimal** refuses every tool).

The **+** menu and the model picker list **Claude Code**, **Codex**, **Gemini CLI** and **GitHub Copilot** even
before you add them: one click adds the agent and starts a thread with it. Codex signs in with your ChatGPT
account, Gemini CLI with your Google account and Copilot with your GitHub account, on their first message.

What the agent reports shows in the panel as with the built-in agent: its own `/` commands in the
[command list](#commands-with-), how full its context is in the meter under the message box, the title it gives
the thread and its notices. A thread keeps the agent's session: when you come back to it (after closing Pyzed
Design too), the agent goes on with its own memory of the conversation if it can (ACP `session/resume` or
`session/load`); if it can't, the new session gets what was said so far as context.

With **Let external agents control the editor** on (the default), the agent gets the built-in agent's tools over
MCP: it reads and changes the open form and its code, creates forms and components, runs any command of the
editor, tries the form on the canvas, runs the app with `run_app`, keeps a plan and knows Pyzed's components and
docs. Everything the built-in agent knows (how the editor works, the Insert panel's types, the themes, the
components and Pyzed's best practices) goes in the agent's instructions when it takes them (ACP `systemPrompt`),
and with the MCP server otherwise; your [rules](#settings) go with it. Its changes show up live in the editor, and **Keep** and
**Reject** work as with the built-in agent. Pyzed serves these tools on `127.0.0.1` at a one-time address with a
token only that agent receives (agents that only start local servers get a small bridge program). Its own file
and shell tools stay its own. The plan the agent follows shows in the **Plan** card.

### Agents outside Pyzed Design

An agent you use somewhere else (Claude Code or Codex in a terminal, Zed, Cursor, VS Code...) can control the open
designer too, through [Pyzed's MCP server](/pyzed/ai/mcp/#control-the-open-designer). With **Let agents outside
Pyzed control the editor** on (the default), Pyzed Design serves its tools on `127.0.0.1` with a one-time token
and writes where in a file of its settings folder that only your user can read. The MCP server's
`designer_status` and `designer` tools find it and use the same tools as the agents of the panel: what they change
shows live, and **Keep** and **Reject** work the same. Writing files and running code ask here first, in the
Agent panel; their steps are in **Logs**. Turn the switch off and no agent outside reaches the editor.

### Pyzed's MCP in your agents

When Pyzed Design starts, it looks for the AI agents installed on this computer (Claude Code, Claude Desktop,
Cursor, Windsurf, Gemini CLI, Codex, VS Code and Zed) and adds [Pyzed's MCP server](/pyzed/guides/mcp/) to the
ones that do not have it yet, so they know Pyzed's components, docs and checks wherever you use them. A message
then asks you to restart them: an agent reads its MCP servers when it starts. **Restart agents** restarts the
external agents running in Pyzed; close and open the others.

**Settings → Pyzed's MCP in your agents** lists each agent with **Add** or **Remove**. Pyzed adds the server once
to each agent: if you take it out, Pyzed leaves it out. Only the `pyzed` entry of each agent's settings changes, a
copy of the file is kept next to it (`.pyzed-backup`), and comments in settings files (Zed's and VS Code's have
them) are kept. Turn **Add it to new agents on start** off to stop it. The agents start the server with
[uv](https://docs.astral.sh/uv/) (`uvx --from "pyzed-ui[mcp]" pyzed mcp`; Pyzed Design brings its own `uv`).

### Watching the agent work

With **Follow the agent** on (the crosshair at the bottom of the message editor, on by default), the files the agent writes open as it
works: forms and components in their tab, code and other text files in the code editor, and for an external
agent, the file it is editing. A file that is already open shows the new text right away, unless it has
changes of yours that are not saved. The message box keeps the keyboard, so you can keep typing.

When the agent finishes, stops with an error, asks for your OK or waits for a sign-in while Pyzed Design is in
the background, a desktop notification tells you. Turn it off with **Notify when the agent finishes** in the
settings.

### Your Claude subscription

**Use my Claude subscription** (first in an empty panel, and in the model picker under **External agents**) uses
your Claude Pro or Max plan through Claude Code, Anthropic's own agent, since Anthropic only lets its own apps
sign in with a subscription:

1. It needs [Node.js](https://nodejs.org/en/download) 22 or later; without it, Pyzed opens the download page.
   Pyzed finds Node also when it was installed with nvm, volta, fnm or in `~/.local/bin`, even if Pyzed Design was
   opened from the desktop's menu. If an answer fails because Node.js is missing, **Install Node.js** opens the
   download page and **Use Pyzed Agent** sends the message to Pyzed's own agent instead.
2. It adds Claude Code as an external agent, picks it and lets it control the editor.
3. If Claude Code is not signed in yet, it opens in a terminal: choose to sign in with your Claude account and
   finish in the browser. Pyzed notices the sign-in, comes back to the front and is ready.

Claude Code keeps its own sign-in; Pyzed never sees it. Usage counts toward your plan. When an answer fails
because Claude Code is signed out, **Sign in to Claude** opens the terminal again.

### Skills

A skill is a folder with a `SKILL.md` file (a `name` and a `description` in its header, then instructions) and any
files it needs, the same format Claude Code and other agents use. The agent sees the name and the description of
each skill and reads the rest when a task needs it.

Pyzed finds skills in the project (`.claude/skills/` and `.agents/skills/`), in your home folder
(`~/.claude/skills/` and `~/.agents/skills/`) and in its own settings folder. **Skills** lists them with a switch to
turn each one off. Paste the address of a Git repository and click **Install**, or **From a folder…**, to add
skills; skills installed from Git offer **Update**. **Show in folder** opens the skill's folder.

Claude Code reads its own skills; the switches apply to Pyzed Agent.

### Where keys are stored

Keys and tokens go to the **operating system's keychain**: Keychain on macOS, Credential Manager on Windows,
Secret Service (GNOME Keyring, KWallet) on Linux, under the service `pyzed`. They are never written to Pyzed's
settings files, to threads, or to the project. If no keychain is available, a key you paste is kept in memory until
the designer closes, and the settings say so; use an environment variable instead in that case.

Environment variables, apps opened from the Finder or the Start menu, MCP secrets and good practices are covered in
[API keys and credentials](/pyzed/ai/api-keys/).

The rest stays on your computer too: the settings in `agents.json` and the threads in `agents/threads/`, both in
[Pyzed's settings folder](/pyzed/editor/settings/#where-they-are-saved). Nothing is sent anywhere except the
requests to the provider you picked.

### Agent options

| Setting | What it does |
| --- | --- |
| **Default model** | The model new threads start with. |
| **Effort** | How much the model thinks before answering (`low` … `max`). Claude only; `high` by default. |
| **Thinking** | Lets Claude think before answering. Off, it answers sooner. Also in the message box. |
| **Fast mode** | Faster answers at a higher price (Claude Opus 5.5 and Opus 5). Also in the message box. |
| **Ask before writing files** | Creating forms and components and saving files wait for your OK. On by default; also in the profile menu. |
| **Show thinking** | Shows the model's reasoning summaries in the thread. |
| **Follow the agent** | Opens the files the agent writes as it works. |
| **Notify when the agent finishes** | A desktop notification while the window is in the background. |
| **Rules** | Instructions added to every thread: "Answer in Spanish", "Name buttons with a `_button` suffix"… |
| **Project rules** | The project's own rules file, as in Zed: the first of `.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, `CLAUDE.md` or `GEMINI.md` at its root. Pyzed Agent reads it in every thread of that project; **Open** edits it, **Create AGENTS.md** starts one. External agents read their own (Claude Code reads `CLAUDE.md`). |

## Getting good results

- **Start from the screen, not the widgets.** *"A customer form: name, email, a country drop-down and Save / Cancel;
  Save validates the email and shows a toast"* gives the agent the goal and the rules at once.
- **Select, then ask.** Select a group of controls and say *"put these in a row with 8 px spacing"*.
- **Use @ for precision.** `@email_input` plus *"only accept company addresses"* leaves no doubt about which control.
- **Show it a picture.** Attach a mock-up or a screenshot of the bug, or ask for `/look` to have it check the form.
- **Let it check itself.** Finish requests with *"then run /fix"*, or ask it to validate before it answers.
- **Keep rules in the settings.** *Rules* are added to every thread: *"Answer in Spanish"*, *"Use the Gruvbox Dark
  theme"*.
- **Review, then keep.** After a run, **Agent changes** offers **Keep** or **Reject** for the whole run.

More prompts that work well are in the [prompting guide](/pyzed/ai/prompting/).

## History

**Thread History** in the **⋯** menu (or `/history`) lists your threads grouped by date (today, yesterday, this week…), with a search box
and the agent of each thread. Click one to continue it (the agent remembers the whole conversation), or delete it.
The last 200 threads are kept.

## Working on the active project

The agents work on the project you have open: its folder is where they read and write files, where external
agents and MCP servers start, and where skills and project rules are looked up. Each message also tells them where
the project lives (this computer, or a WSL distribution such as Ubuntu, where commands run in Linux), its Git
branch and the other projects of the window, so a project in WSL is treated as Linux from the start.

Each project has its own threads, like in Zed: switching to another project (the project picker in the title bar)
opens a new thread there and the history shows that project's threads. The thread you were in stays in its own
project's history. A run that is still going finishes on the project where it started.

## Using agents in your own app

The agent is not tied to the designer: `pyzed.agents` gives any app the same providers, keychain storage and
agent loop. See [AI agents in your app](/pyzed/guides/agents/).
