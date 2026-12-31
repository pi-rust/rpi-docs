---
title: "rpi Runtime and Terminal Coding Agent"
description: "Use rpi as a terminal coding agent, embed its Rust libraries in your application or extend the runtime. Compare entry points and find setup guides."
---

# rpi

**rpi** is a coding-agent runtime written in Rust and an out-of-the-box terminal coding Agent. It splits model-provider adaptation, an Agent loop that can be interrupted and resumed, tool execution, session persistence, context compaction, the terminal UI, and a stable plugin ABI into independently replaceable Rust layers—usable directly as a CLI, embeddable in your own application, or extensible with a `cdylib`.

[GitHub Repository](https://github.com/bigfish1913/pi-rust) · [Official Site](https://rpi.bigfisharc.cn/) · [Extension Catalog](/en/extensions/catalog) · [Agent Packages](/en/packages/)

## Why rpi

| Feature | Description |
| --- | --- |
| **Rust native, single binary** | Download a standalone binary and run it with no Node/runtime dependency; low startup and tool-loop overhead. |
| **Resumable sessions** | Sessions are persisted as JSONL and recover from the last committed frame after a crash mid-run instead of replaying the whole turn. |
| **[Complete Agent loop](/en/rpi/lifecycle)** | Streaming model responses, tool execution lifecycle, cancellation and settlement, retries, context compaction, token budgets, and error handling. |
| **Stable plugin ABI** | `rpi-plugin-sdk` exposes tools, events, Providers, resource discovery, commands, completion, and UI components; 35 official extensions are already published. |
| **Multiple providers and protocols** | Anthropic, OpenAI-compatible, DeepSeek, OpenRouter, GitHub Copilot, OpenAI Codex, llama.cpp, and more; extensions provide MCP, ACP, remote RPC, HTTP/SSE, and A2A. |
| **Embeddable SDK** | `rpi-agent`, `rpi-ai`, `rpi-tools`, and `rpi-harness` can be depended on individually; the built-in faux provider enables deterministic offline testing. |
| **Open ecosystem** | Extension catalog, Agent Packages, skills library, WorkrPi desktop/mobile, desktop plugins, and the official submission workflow. |

## Three Ways to Use It

| Goal | Dependencies | Entry point |
| --- | --- | --- |
| Use the terminal Agent directly | None (install `rpi`) | `rpi` |
| Embed an Agent in your own process | `rpi-agent` + `rpi-ai` | `AgentBuilder` + event subscription |
| Write extensions reused across sessions | `rpi-plugin-sdk` | `cdylib` + `rpi install` / `rpi dev` |

All three share the same implementation: debug tools in an embedded Agent first, then package the same code as a `cdylib` for the global `rpi` to load.

## Core Features

### Terminal Interaction

- **Recommended frontend `rpi-tui`**: editor, completion, session selection and resume, forking, message queue, draft recovery, conversation search, external editor, and extension UI.
- **Rich modes**: `rpi` (default TUI), `rpi --console` (line-by-line chat), `rpi -p` (one-shot), `rpi --mode json` (event stream), `rpi --mode rpc` (program-driven), `rpi --mini` (don't save sessions).
- **Startup resource list**: `/context` shows the system prompt, project instructions, skills, and resources actually loaded; `/reload` reloads them; `/hotkeys` shows keyboard shortcuts.
- **Math formulas and history**: LaTeX renders as readable Unicode text; `/history older|newer|latest` pages through history; `/changelog` shows the changelog.
- See [Terminal Usage Guide](/en/rpi/guide) for details.

### Models and Providers

- Configuration files: `~/.rpi/agent/models.json` (Providers and models), `auth.json` (login credentials), `settings.json` (global settings); project `.rpi/` can override them.
- Credential precedence: `--api-key` → `auth.json` → `models.json` → environment variables.
- Supports Anthropic, OpenAI-compatible, OpenAI Responses, custom gateways, and local services; the `rpi-provider` extension adds DeepSeek, OpenRouter, OpenCode Go, GitHub Copilot, Antigravity, OpenAI Codex, and more.
- Model entries support context window, max output, reasoning capability, input types, `cost` pricing and tiered pricing, and `compat` compatibility options (`thinkingFormat`, `requiresReasoningContent`, etc.).
- See [Configuration & Models](/en/rpi/configuration) for details.

### Sessions and Context

- Sessions are saved to `<cwd>/.rpi/sessions` (JSONL) by default, supporting `--continue`, `--resume`, `--session`, `--fork`, `--name`, `--session-dir`, and `--export`.
- Crash recovery: resumes from the last committed frame.
- Context compaction: the `compaction` section of `settings.json` configures reserve, retain-tail budget, and per-model overrides, with automatic or manual compaction; raw history remains in the session tree.
- Prompt and context files: `SYSTEM.md`, `APPEND_SYSTEM.md`, `AGENTS.md`, `CLAUDE.md`; project files take precedence over global ones.
- See [Configuration & Models](/en/rpi/configuration#context-compaction) for details.

### Built-in Tools and Permissions

- Built-in tools: `read`, `bash`, `edit`, `write`, `docs`; Windows also includes `powershell` by default.
- `defaultTools` in global/project `settings.json` sets the default tool set; the `--tools`, `--exclude-tools`, `--no-tools`, and `--no-builtin-tools` flags can override it.
- Extensions can add confirmation gates (`rpi-permission-gate`), persistent policies (`rpi-permissions`), background tasks, interactive questions, and more.
- See [Terminal Usage Guide](/en/rpi/guide#built-in-tools) and [Extension Catalog](/en/extensions/catalog) for details.

### Resource Management

- Resource types: extensions, Agent Packages, skills, prompt templates, and themes.
- Locations: project `.rpi/` and global `~/.rpi/agent/`; project resources win on name conflicts.
- Use `rpi install` for releases and `rpi import` for local snapshots. Prebuilt extensions and published packages install globally. Skills support `--scope project`. Local imports require an explicit scope.
- Snapshots and transactions: `rpi package list|inspect|update|reinstall|remove|recover`, with resource leases and rollback logs.
- Exact resource mode: `--resource-config FILE`, `main_package`, instruction allowlist, and exact tool sets.
- See [Resource Management](/en/rpi/resources) for details.

### Extension Ecosystem

The official catalog provides 35 installable extensions (statistics snapshot as of 2026-12-20: 12,857 total downloads on crates.io), grouped into:

- **Terminal, UI, and service entry points**: `rpi-tui`, `rpi-run-stats`, `rpi-web`, `rpi-server`, `rpi-http`, `rpi-acp`, `rpi-ui-adapter`
- **Tasks, planning, and collaboration**: `rpi-plan-mode`, `rpi-goal`, `rpi-todo`, `rpi-optchat`, `rpi-btw`, `rpi-ask-user`, `rpi-permissions`, `rpi-permission-gate`, `rpi-subagents`, `rpi-orchestrator`, `rpi-workflow`, `rpi-background-tasks`
- **Code, search, and web**: `rpi-codemode`, `rpi-codegraph`, `rpi-lens`, `rpi-edit-diagnostics`, `rpi-websearch`, `rpi-webfetch`
- **Models, messaging, and platform integrations**: `rpi-mcp-adapter`, `rpi-mcp-server`, `rpi-im-message`, `rpi-provider`, `rpi-voice`, `rpi-office`, `rpi-langfuse`, `rpi-node`, `rpi-mess`, `rpi-a2a`

Each extension has its own detail page (features, tools/parameters, installation and configuration, examples, limitations and security, source, download counts); see [Extension Catalog](/en/extensions/catalog). Start writing new extensions from the [Extension Authoring Guide](/en/extensions/authoring).

### Remote access and protocols through extensions

| Capability | Entry point | Docs |
| --- | --- | --- |
| Remote terminal and TCP/WS/WSS RPC | `rpi-server` extension | [Remote session guide](/en/extensions/guides/remote) · [rpi-server](/en/extensions/packages/rpi-server) |
| HTTP/SSE API | Extension `rpi-http`, `rpi --http`, `rpi-http-service` | [rpi-http](/en/extensions/packages/rpi-http) |
| Browser workspace | Extension `rpi-web`, `rpi --webserver` | [rpi-web](/en/extensions/packages/rpi-web) |
| ACP client | Extension `rpi-acp`, `rpi --acp` | [rpi-acp](/en/extensions/packages/rpi-acp) |
| MCP client / server | `rpi-mcp-adapter` / `rpi-mcp-server` | [MCP Integration](/en/extensions/guides/integrations) |
| A2A task service | Extension `rpi-a2a` | [rpi-a2a](/en/extensions/packages/rpi-a2a) |

### SDK

<!-- #region crates -->
Choose among [the 11 product crates in rpi v1.6.0](/en/rpi/sdk#crate-map) by task. See the [SDK dependency table](/en/rpi/sdk#dependencies) for the exact relationships.

| Area | Crates | Roles |
| --- | --- | --- |
| Models | `rpi-ai`, `rpi-runtime` | The AI layer defines messages, providers and streams. The runtime resolves model catalogs and credentials. |
| Execution | `rpi-agent`, `rpi-tools` | Agent loop and tool interface, then built-in tools and `ExecutionEnv` |
| Sessions | `rpi-harness`, `rpi-durable` | The harness manages sessions, compaction and recovery. The durable layer handles checkpoints and journal storage. |
| Native extensions | `rpi-plugin-sdk`, `rpi-extensions` | Extension ABI and registration interfaces, plus the host loader and call bridge |
| Terminal | `rpi-tui`, `rpi-cli` | Terminal component library and `rpi` command-line host. The [terminal extension with the same name](/en/extensions/packages/rpi-tui) ships separately. |
| Telemetry | `rpi-telemetry` | Standalone span and event contracts with a no-op default |
<!-- #endregion crates -->

## Installation Overview

**Choose one way to install rpi.** Use Homebrew on Apple silicon Macs or Linux, or Scoop on Windows x64. If you have Node.js 20+ or Rust 1.88+, you can use npm or Cargo respectively. On Intel Macs, select the macOS / Linux script.

<!-- @include: @/.vitepress/includes/install.md -->

Homebrew and Scoop use the versions in their repositories. The other examples pin rpi 1.5.0. Check `rpi --version` after installation. See [Installation and First Run](/en/rpi/getting-started) for script-specific `PATH` setup.

## Documentation Map

| Topic | Page |
| --- | --- |
| Installation and first run | [getting-started](/en/rpi/getting-started) |
| Terminal usage (commands, modes, slash commands, tools, themes, history) | [guide](/en/rpi/guide) |
| Sessions, runs, turns, messages, and tool events | [Runtime lifecycle](/en/rpi/lifecycle) · [Extension lifecycle and hooks](/en/extensions/lifecycle) |
| Models, credentials, settings.json, compaction, timeouts, diagnostics | [configuration](/en/rpi/configuration) |
| Resource installation, updates, local import, snapshots, and exact resources | [resources](/en/rpi/resources) |
| SDK integration and crate map | [sdk](/en/rpi/sdk) |
| Troubleshooting and diagnostic switches | [troubleshooting](/en/rpi/troubleshooting) |
| Extension details, authoring, and publishing | [Extensions](/en/extensions/) · [Authoring](/en/extensions/authoring) · [Publishing](/en/extensions/publishing) |
| Official Agent Packages | [Packages](/en/packages/) |
| Official skills library | [Skills](/en/skills/) |
| WorkrPi desktop and mobile | [WorkrPi](/en/workrpi/) |

## Related Projects

- [WorkrPi](/en/workrpi/): Desktop workbench, mobile clients, and node service that use rpi as the default execution host.
- [Extension Catalog](/en/extensions/catalog): Detailed docs and download counts for 35 installable extensions.
- [Agent Packages](/en/packages/): `rpi-help`, `rpi-devflow`, `blogs`, and the blog-writing assistant.
- [Skills](/en/skills/): 54 official skills across 4 domains.
- [Desktop Plugins](/en/plugins/): 20 WorkrPi plugins.
- [Ecosystem & Submission](/en/ecosystem/): Official site and extension marketplace, submission review workflow, and docs site maintenance.
