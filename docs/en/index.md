---
title: "rpi Docs – Rust Coding Agent, SDK and WorkrPi"
description: "Install rpi, configure a model, embed a coding agent with the Rust SDK, build native extensions and connect WorkrPi across desktop and mobile devices."
titleTemplate: false
layout: home
hero:
  name: '<img src="/logo.png" alt="" class="hero-logo">rpi Docs'
  text: Build coding agents in Rust
  tagline: "rpi is a library-first Rust agent runtime. Use it in a terminal, embed it with the SDK, or continue a WorkrPi desktop session on your phone."
  actions:
    - theme: brand
      text: Read rpi
      link: /en/rpi/
    - theme: alt
      text: Start with WorkrPi
      link: /en/workrpi/
    - theme: alt
      text: How to Submit
      link: /en/ecosystem/submit
features:
  - icon: ⌨️
    title: rpi
    details: "Library-first Rust Agent core: terminal UI, sessions, model configuration, resources, SDK, and troubleshooting."
    link: /en/rpi/
    linkText: Open rpi Docs
  - icon: 🧩
    title: Extensions
    details: 35 installable extensions covering terminal UI, remote sessions, service entry points, workflows, code tools, and model/platform integrations, each with detailed docs, source, and download counts.
    link: /en/extensions/
    linkText: Browse Extension Catalog
  - icon: 📦
    title: Agent Packages
    details: "Complete Agent packages: rpi-help, rpi-devflow, blogs, and the commercial product blog-writing assistant."
    link: /en/packages/
    linkText: View Packages
  - icon: 🛠️
    title: Skills
    details: 54 official skills across rpi, rust, writing, and blogs domains, with on-demand discovery and explicit invocation via /skill:name.
    link: /en/skills/
    linkText: View Skills
  - icon: 🖥️
    title: WorkrPi
    details: Desktop workbench, mobile apps, embedded browser, model providers, collaboration, headless node, and CLI.
    link: /en/workrpi/
    linkText: Open WorkrPi Docs
  - icon: 🔌
    title: Desktop Plugins
    details: "20 WorkrPi desktop plugins: project testing, Git review, Token usage, Agent Flow, browser, and more."
    link: /en/plugins/
    linkText: View Plugins
  - icon: 🌐
    title: Ecosystem & Submission
    details: Official site and extension marketplace, plus how to submit extensions, skill packages, plugins, or collection packages to the official catalog.
    link: /en/ecosystem/submit
    linkText: Learn How to Submit
  - icon: 🗓️
    title: Recent Updates
    details: Browse release notes, compatibility changes and migration guidance for six product repositories and the docs.
    link: /en/updates/
    linkText: Browse the changelog
  - icon: ✍️
    title: Blog
    details: Development notes, practical tips and reproducible experiments with rpi and WorkrPi.
    link: /en/blog/
    linkText: Read the blog
---

## Library-first: What Is the Core?

> Docs repository: [github.com/pi-rust/rpi-docs](https://github.com/pi-rust/rpi-docs)

**The core is not a CLI; it is a set of embeddable Rust libraries.** `rpi-ai`, `rpi-agent`, `rpi-tools`, `rpi-harness`, and `rpi-plugin-sdk` form the Agent kernel. The `rpi` CLI, `rpi-tui`, `rpi-web`, RPC/HTTP services, ACP/MCP adapters, and the WorkrPi desktop/mobile clients are host shells built around that kernel.

| Library-first advantage | What it means |
| --- | --- |
| **Embeddable** | Compose an Agent in your own Rust program with `AgentBuilder`—no CLI process and no fixed UI required. |
| **Write once, run everywhere** | The same extension, skill, or Package is reused in terminals, browsers, WorkrPi, ACP clients, MCP servers, bots, and remote RPC. |
| **Extend without forking** | A stable plugin ABI plus data-only skills and Packages let you upgrade the core without rewriting extensions; capabilities load on demand. |
| **Every layer is replaceable** | Model Providers, execution environments, TUI/Web/desktop hosts, session storage, and deployment are chosen independently. |
| **Offline, deterministic testing** | The built-in faux provider and in-memory execution environment test Agent loops and tool calls without API keys or network access. |
| **Composable delivery** | Start from the core library and assemble in layers—extensions/skills/prompts → Package → plugin → complete Agent—even without writing code. |

## From Building Blocks to a Complete Agent

The diagram shows one way to package resources and add a desktop interface. A terminal session can load native extensions directly. A WorkrPi plugin can also provide a panel on its own.

<CompositionDiagram />

| Composition | Made of | Artifact and entry point |
| --- | --- | --- |
| **Core** | Rust libraries | [SDK integration](/en/rpi/sdk): embed as dependencies, or let the CLI/WorkrPi load them |
| **Extensions** | Rust `cdylib` that adds tools, Providers, commands, events, or services | `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7`, see [Extension Catalog](/en/extensions/catalog) |
| **Skills** | `SKILL.md` + references/scripts | `rpi install rust-borrow-triage --kind skill --version 0.1.7 --scope project`, see [Skill Catalog](/en/skills/catalog) |
| **Prompts** | Persistent instructions (`SYSTEM.md`/`AGENTS.md`) and prompt commands | Project `.rpi/` or shipped inside a Package, see [Resource Management](/en/rpi/resources) |
| **Agent Package** | **Skills + Extensions + Prompts (+ persistent instructions)** | ZIP + `rpi-package.json`; `rpi package install rpi-help --version 0.1.0` or select the main package in WorkrPi, see [Packages](/en/packages/) |
| **WorkrPi desktop plugin** | **Desktop UI** (entries, panels, templates) with optional bundled or referenced packages, skills and native extensions | TAR + `plugin.json`; import the TAR in WorkrPi or `rpi-work install review-workbench`, see [Desktop Plugins](/en/plugins/) |
| **Complete Agent** | Runtime, model and session with tools, skills, extensions, prompts and UI selected for the task | WorkrPi desktop/mobile, `rpi` CLI, Web, IDE, MCP/A2A services, chat bots |

To reuse a set of instructions, skills and tool settings, choose an [Agent Package](/en/packages/). For new runtime capabilities or desktop interactions, [compare the two extension mechanisms](#extension-mechanisms).

## What Is rpi

**rpi** is a coding-agent runtime written in Rust and an out-of-the-box terminal coding Agent. It splits model-provider adaptation, an Agent loop that can be interrupted and resumed, tool execution, session persistence, context compaction, the terminal UI, and a stable plugin ABI into independently usable Rust layers.

- **Use it directly in the terminal**: Run `rpi` in a project directory and have it read code, edit files, run commands, plan tasks, and install extensions.
- **Embed it in your own program**: Depend on `rpi-agent`, `rpi-ai`, and `rpi-tools` to build an Agent in your own Rust application.
- **Write native extensions**: Use `rpi-plugin-sdk` to build a `cdylib` that registers tools, commands, providers or services with the host that loads it.
- **Compose a complete Agent**: Package instructions, skills, commands, and extensions as an Agent Package, or use it daily in the WorkrPi desktop app.
- **Integrate with existing toolchains**: MCP client/server, ACP (Zed, Open WebUI), HTTP/SSE API, RPC service, Feishu/WeCom bots, A2A, Langfuse, and more.

[rpi Repository](https://github.com/bigfish1913/pi-rust) · [Official Site & Extension Catalog](https://rpi.bigfisharc.cn/) · [WorkrPi Repository](https://github.com/pi-rust/rpi-work) · [Docs Repository](https://github.com/pi-rust/rpi-docs)

## Why Choose rpi

| Feature | Description |
| --- | --- |
| **Library-first** | The core is an embeddable Rust library; the CLI, TUI, Web, and WorkrPi are replaceable hosts, composed from SDK → extensions → complete Agent. |
| **Rust native** | A single binary with low startup overhead and memory safety; the core runtime is both a CLI and an embeddable library. |
| **Resumable sessions** | Sessions are persisted as JSONL and recover from the last committed frame after a crash mid-run instead of replaying the whole turn; supports continue, resume, fork, and HTML export. |
| **Reliable Agent loop** | Tool calls have an explicit lifecycle (execute, poll, cancel, destroy), and runs support settlement, retries, context compaction, and token budgets. |
| **Stable plugin ABI** | `rpi-plugin-sdk` exposes tools, events, Providers, resource discovery, commands, and UI components via a C ABI, with 35 official extensions already published. |
| **Multi-model and multi-protocol** | Anthropic, OpenAI-compatible, DeepSeek, OpenRouter, GitHub Copilot, OpenAI Codex, local llama.cpp, and more; supports custom gateways, OAuth login, and model pricing. |
| **More than a terminal** | The same runtime is available through the TUI, a browser workspace, WorkrPi desktop/mobile, ACP, MCP, HTTP, and RPC. |
| **Open source and extensible** | MIT licensed; the skills library, Agent Packages, desktop plugins, extension catalog, and site submission workflow are all open. |

## Core Capabilities at a Glance

| Capability | Description | Docs |
| --- | --- | --- |
| Terminal UI | `rpi-tui` provides editor, completion, session selection, forking, queue, draft recovery, and extension UI; `rpi --console` provides line-by-line chat | [rpi-tui](/en/extensions/packages/rpi-tui) · [Terminal Guide](/en/rpi/guide) |
| Sessions and context | JSONL sessions, resume/fork/export, context compaction, AGENTS.md/CLAUDE.md/SYSTEM.md prompt files | [Configuration & Models](/en/rpi/configuration) |
| Models and providers | `models.json`, `auth.json`, environment-variable credential precedence, custom gateways, model prices, and `compat` compatibility options | [Model Configuration](/en/rpi/configuration#models-and-credentials) |
| Built-in tools | `read`, `bash`, `edit`, `write`, `docs`, plus `powershell` on Windows; tool sets can be restricted or disabled | [Built-in Tools](/en/rpi/guide#built-in-tools) |
| Resource management | Extensions, Agent Packages, skills, prompts, themes; project-level takes precedence over global; install/import/update/recover snapshots | [Resource Management](/en/rpi/resources) |
| Remote and integrations | Remote terminal and TCP/WS/WSS RPC via `rpi-server`, HTTP/SSE, MCP, ACP, A2A | [Remote session guide](/en/extensions/guides/remote) · [Extensions](/en/extensions/) |
| Extension development | `rpi dev` hot reload, `rpi dev-local` isolated debugging, `rpi package link` project linking, `rpi install rpi-todo --build` | [Authoring Extensions](/en/extensions/authoring) |
| Runtime lifecycle | Startup, sessions, model turns, tool approval, retries, cancellation, run outcomes, and extension cleanup | [Runtime lifecycle](/en/rpi/lifecycle) · [Extension lifecycle and hooks](/en/extensions/lifecycle) |
| SDK | `AgentBuilder`, Providers, tools, `rpi-harness` sessions and compaction, offline faux provider examples | [SDK Integration](/en/rpi/sdk) |
| Desktop and mobile | WorkrPi desktop workbench, Android / iOS clients, node sharing, embedded browser, desktop plugins | [WorkrPi](/en/workrpi/) |
| Ecosystem and publishing | Official extension catalog, review backend, Agent Package mirror, skills publishing pipeline, desktop plugin Releases | [Ecosystem & Submission](/en/ecosystem/) |

## Three Ways to Use It

| Goal | Dependencies | Entry point |
| --- | --- | --- |
| Use the terminal Agent directly | Install the `rpi` executable | `rpi` |
| Embed an Agent in your own process | `rpi-agent` + `rpi-ai` + `rpi-tools` (+ `rpi-harness`) | `AgentBuilder` / event subscription |
| Write extensions reused across sessions | `rpi-plugin-sdk` | `cdylib` + `rpi install` / `rpi dev` |

All three share the same implementation: debug tools in an embedded Agent first, then package the same code as a `cdylib` for the global `rpi` to load.

## Quick Start

**Choose one way to install rpi.** Use Homebrew on Apple silicon Macs or Linux, or Scoop on Windows x64. If you have Node.js 20+ or Rust 1.88+, you can use npm or Cargo respectively. On Intel Macs, select the macOS / Linux script.

<!-- @include: @/.vitepress/includes/install.md -->

Homebrew and Scoop use the versions in their repositories. The other examples pin rpi 1.5.0. Check `rpi --version` after installation. See [Installation and First Run](/en/rpi/getting-started) for script-specific `PATH` setup.

Optionally install the official terminal extension.

```sh
rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4
```

Run `rpi auth login` or [configure your provider](/en/rpi/configuration) with `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`. Start a session with `rpi` in your project directory. For a single question, use `-p`.

```sh
rpi -p "Summarize this project's directory structure"
```

Use `rpi --mode json -p "List the project's risks"` for a JSON event stream. For the desktop app, see [Install WorkrPi](/en/workrpi/getting-started).

## Architecture Layers

rpi uses a layered crate architecture with a single dependency direction, keeping the core libraries lightweight:

| Layer | Crate | Responsibility |
| --- | --- | --- |
| Telemetry | `rpi-telemetry` | Tracing and diagnostics foundation |
| Model access | `rpi-ai` | Provider abstraction, model definitions, messages, and streaming events |
| Agent loop | `rpi-agent` | Agent, tool calls, events, cancellation, and settlement |
| Tools and execution | `rpi-tools` | `read`/`write`/`edit`/`bash` and `ExecutionEnv` isolation |
| Runtime orchestration | `rpi-harness` | Sessions, compaction, skills, context files, and resource management |
| Plugin boundary | `rpi-plugin-sdk` / `rpi-extensions` | Stable ABI and dynamic library loading |
| Terminal UI | `rpi-tui` | Terminal frontend (can also be replaced with the built-in UI or console) |
| Entry point | `rpi-cli` | `rpi` command, mode dispatch, and the `--connect` terminal client |

On top of these, the ecosystem projects handle:

| Project | Role |
| --- | --- |
| `rpi-extension` | Official Rust extension packages (35 installable extensions) and prebuilt distribution |
| `rpi-package` | Official Agent Packages (`rpi-help`, `rpi-devflow`, `blogs`) and mirror publishing |
| `rpi-skills` | Official skills library (4 domains, 54 skills) with per-domain ZIP releases |
| `rpi-work` | WorkrPi desktop, mobile, node service, and `rpi-work` CLI |
| `rpi-plugins` | WorkrPi desktop plugin source, builds, and releases |
| `rpi-docs` | This documentation site (VitePress), deployed to NAS RustFS |

## Extension Ecosystem

The official extension catalog contains 35 installable extensions across 4 categories. Statistics snapshot as of 2026-12-20: 12,857 total downloads on crates.io, 12,066 downloads in the last 90 days, and 1,356 downloads of platform archives for the current version's GitHub Release. The most downloaded extensions include `rpi-tui`, `rpi-web`, `rpi-http`, `rpi-acp`, `rpi-todo`, `rpi-node`, `rpi-subagents`, and `rpi-voice`.

- **Every extension has a detailed page**: features, tools and parameters, installation and configuration, usage examples, limitations and security, source links, crates.io and GitHub download counts, and supported platforms, see [Extension Catalog](/en/extensions/catalog).
- **Install an official extension** using the repository and version on its [catalog page](/en/extensions/catalog). Example `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7`.
- **Composable**: Extensions can be distributed with an Agent Package or a WorkrPi desktop plugin.
- **Submittable**: Third-party extensions can be submitted to the official catalog; see [How to Submit](/en/ecosystem/submit).

## WorkrPi Desktop and Mobile

WorkrPi brings rpi into a graphical workbench:

- **Desktop workbench**: Project and session management, models and thinking levels, multiple agents (Claude / Codex / OpenCode / Pi via ACP), file and Git diffs, embedded browser with multi-account containers, resource and plugin center.
- **Collaboration**: LAN discovery, one-time QR-code authorization, shared password, two-step verification, strict security mode, cross-network pairing with auto-reconnect, and device isolation.
- **Mobile**: Android / iOS connect to nodes by QR code or password, with offline cache, disconnect recovery, follow-up message queue, Goal bar, and multi-pane tablet layout.
- **Node and CLI**: `rpi-work serve` headless node, scripted control via the `rpi-work` CLI, and plugin management commands.
- **Desktop plugins**: 20 optional panels and tools covering project testing, Git review, prompts, file diff, database, Docker, SSH, browser, Agent Flow, Token usage, and more.

Start from the [WorkrPi Overview](/en/workrpi/) or [Installation & Your First Conversation](/en/workrpi/getting-started).

## Browse by Project

| Project | Who It's For | Entry points |
| --- | --- | --- |
| rpi | Terminal users, Rust SDK developers, extension authors | [Overview](/en/rpi/) · [Install](/en/rpi/getting-started) · [Terminal Guide](/en/rpi/guide) · [Configuration & Models](/en/rpi/configuration) · [Resource Management](/en/rpi/resources) |
| Extensions | Users and authors who want to add tools or services to rpi | [Overview](/en/extensions/) · [Catalog](/en/extensions/catalog) · [Authoring Guide](/en/extensions/authoring) · [Publishing](/en/extensions/publishing) |
| Agent Packages | People who want to use a complete Agent or package their own | [Overview](/en/packages/) · [rpi-devflow](/en/packages/rpi-devflow) · [rpi-help](/en/packages/rpi-help) · [blog-writer](/en/packages/blog-writer) · [Packaging & Publishing](/en/packages/authoring) |
| Skills | Users and authors who want to reuse or write skills | [Overview & Installation](/en/skills/) · [Skills Catalog](/en/skills/catalog) · [Authoring & Publishing](/en/skills/authoring) |
| WorkrPi | Desktop and mobile users, collaboration and deployment administrators | [Overview](/en/workrpi/) · [Installation & First Conversation](/en/workrpi/getting-started) · [Desktop Workbench](/en/workrpi/desktop/workspace) · [Mobile](/en/workrpi/mobile) · [Headless Node](/en/workrpi/headless) |
| Desktop Plugins | Users and developers who want to extend the WorkrPi desktop app | [Overview & Installation](/en/plugins/) · [Plugin Catalog](/en/plugins/catalog) · [Authoring & Publishing](/en/plugins/authoring) |
| Ecosystem & Submission | Open-source authors, operators, and maintainers | [Ecosystem Map](/en/ecosystem/) · [How to Submit](/en/ecosystem/submit) · [Official Site & Marketplace](/en/ecosystem/portal) · [Docs Site Maintenance](/en/ecosystem/docs-site) |

## Common Entry Points

- **Getting started**: [Install rpi](/en/rpi/getting-started) · [Install WorkrPi](/en/workrpi/getting-started)
- **Common extensions**: [rpi-tui](/en/extensions/packages/rpi-tui) · [rpi-web](/en/extensions/packages/rpi-web) · [rpi-mcp-adapter](/en/extensions/packages/rpi-mcp-adapter) · [rpi-subagents](/en/extensions/packages/rpi-subagents) · [rpi-im-message](/en/extensions/packages/rpi-im-message)
- **Installing resources**: [rpi Resource Management](/en/rpi/resources) · [WorkrPi Resource Center](/en/workrpi/desktop/resources)
- **Publishing and submission**: [Packaging Extensions](/en/extensions/publishing) · [Packaging Packages](/en/packages/authoring) · [Publishing Plugins](/en/plugins/authoring) · [Submit to the Official Catalog](/en/ecosystem/submit)

## Common questions about rpi and WorkrPi {#faq}

### Do I need WorkrPi to use rpi in a terminal? {#terminal-or-desktop}

You can run rpi on its own. [Install rpi](/en/rpi/getting-started), configure a model and run `rpi` in your project directory. [WorkrPi Desktop](/en/workrpi/) gives you a graphical Git review workflow and lets you continue the conversation from a phone.

### Should I build a skill, an extension or a plugin? {#choose-a-resource}

Put instructions and reference material in [SKILL.md](/en/skills/authoring). Build a [native rpi extension](/en/extensions/first-tool) to expose a tool to the model. Use a [WorkrPi desktop plugin](/en/plugins/authoring) for buttons, templates or interactive panels. An [Agent Package](/en/packages/authoring) can distribute instructions, skills and optional extensions together.

### Where do commands run when I connect remotely? {#execution-node}

Commands run on the node hosting the project. For terminal access, run the `rpi-server` extension on the development machine and use [rpi --connect](/en/extensions/guides/remote#quick-start) on the client. WorkrPi uses [Collaboration](/en/workrpi/desktop/collaboration#connect) to connect to a project node. Verify the node and project path before making changes.

### How can I verify a tool call? {#verify-tool-call}

Look for `tool_execution_end` in the JSON event stream. Check the tool name, `isError` and returned `details`. The final `completed` status only confirms that the run finished. See the [offline comparison](/en/blog/posts/tool-events) and [run outcomes](/en/rpi/lifecycle#wire).
