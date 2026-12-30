---
title: "rpi Native Extension Catalog and Installation"
description: "Find rpi extensions by task, from terminal and Web access to MCP and code tools. Check release versions, install commands, platforms, sources and downloads."
---

# Extension Catalog

This page is an overview of all **35 installable extensions** in the official `pi-rust/rpi-extension` catalog. Each extension name links to a detailed page (with full feature description, tools/parameters, installation and configuration, usage examples, limitations and security notes, source address, and crates.io and GitHub Release download counts); this page also summarizes versions, download counts, and source entry points.

## Quick install

This example installs `rpi-todo`. For another extension, open its page in the table below and copy its install command.

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

`--github` selects the extension repository. `--version` pins the extension’s own release. The installer reads `rpi-extension.json` for that tag, selects the platform and verifies the archive, library and SDK ABI. Restart rpi to load it. Omitting the version selects stable tags only. Keep the explicit version for the `rpi-web` preview. See [installation mechanics](./index.md#installation-mechanics).

## Catalog statistics snapshot

| Metric | Value |
| --- | --- |
| Installable extensions | 35, across 4 categories |
| crates.io cumulative downloads | 12,857 |
| crates.io downloads in the last 90 days | 12,066 |
| Platform archive downloads for current-version GitHub Releases | 1,356 |
| Official build platforms | Windows x64, Linux GNU x64 / ARM64, Linux x64 musl (some GNU-only exceptions), macOS Intel / Apple Silicon |
| Statistics date | 2026-12-20 (data from the crates.io API and GitHub Releases API; live values will change) |

> Version note: the "catalog version" column below comes from the official `catalog/packages.json`; the latest crates.io version is usually the same, though a few extensions (such as `rpi-tui`, `rpi-web`) are ahead on crates.io or use a preview line — see their detail pages. Download units: crates.io shows cumulative / last 90 days; GitHub shows platform archive downloads for the current version (excluding the manifest JSON).

## Terminal, UI, and service entry points

| Extension | Catalog version | crates.io downloads (total / last 90 days) | GitHub archive downloads | Source | Summary |
| --- | --- | --- | --- | --- | --- |
| [`rpi-tui`](/en/extensions/packages/rpi-tui) | `0.24.4` | 3,216 / 2,866 | 60 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-tui-v0.24.4)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui) · [crates.io](https://crates.io/crates/rpi-tui) | Terminal frontend for native rpi RPC sessions: editor, completion, session resume, and extension UI |
| [`rpi-run-stats`](/en/extensions/packages/rpi-run-stats) | `0.1.10` | 243 / 243 | 37 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-run-stats-v0.1.10)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats) · [crates.io](https://crates.io/crates/rpi-run-stats) | Shows real-time statistics below the terminal footer: turns, requests, tools, speed, tokens, and cost |
| [`rpi-web`](/en/extensions/packages/rpi-web) | `0.2.4-preview` | 956 / 956 | 25 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-web-v0.2.4-preview)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web) · [crates.io](https://crates.io/crates/rpi-web) | Browser workspace: projects and sessions, streaming replies, tool interaction, file preview, and Git diffs |
| [`rpi-server`](/en/extensions/packages/rpi-server) | `0.3.15` | 373 / 332 | 14 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server) · [crates.io](https://crates.io/crates/rpi-server) | Native RPC sessions and live event subscriptions over TCP, WebSocket, or WSS |
| [`rpi-http`](/en/extensions/packages/rpi-http) | `0.2.16` | 753 / 753 | 19 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-http-v0.2.16)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http) · [crates.io](https://crates.io/crates/rpi-http) | Shared runtime exposed as an HTTP/SSE API (no frontend) |
| [`rpi-acp`](/en/extensions/packages/rpi-acp) | `0.2.29` | 739 / 739 | 40 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-acp-v0.2.29)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp) · [crates.io](https://crates.io/crates/rpi-acp) | Use rpi inside ACP clients such as Zed and Open WebUI Computer |
| [`rpi-ui-adapter`](/en/extensions/packages/rpi-ui-adapter) | `0.1.6` | 154 / 154 | 18 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ui-adapter-v0.1.6)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter) · [crates.io](https://crates.io/crates/rpi-ui-adapter) | Connect rpi to an existing Open WebUI instance via a managed Pipe and ACP |

## Tasks, planning, and collaboration

| Extension | Catalog version | crates.io downloads (total / last 90 days) | GitHub archive downloads | Source | Summary |
| --- | --- | --- | --- | --- | --- |
| [`rpi-plan-mode`](/en/extensions/packages/rpi-plan-mode) | `0.2.6` | 245 / 245 | 47 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-plan-mode-v0.2.6)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode) · [crates.io](https://crates.io/crates/rpi-plan-mode) | Read-only planning mode: investigate requirements and submit a Markdown plan for review without making changes |
| [`rpi-goal`](/en/extensions/packages/rpi-goal) | `0.2.8` | 372 / 353 | 53 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-goal-v0.2.8)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal) · [crates.io](https://crates.io/crates/rpi-goal) | Session-level persistent goal: keeps advancing across settlements until complete, blocked, waiting, or hitting a limit |
| [`rpi-todo`](/en/extensions/packages/rpi-todo) | `0.3.7` | 407 / 338 | 82 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-todo-v0.3.7)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo) · [crates.io](https://crates.io/crates/rpi-todo) | Todo list for the current session, tracking pending, in-progress, and completed tasks |
| [`rpi-optchat`](/en/extensions/packages/rpi-optchat) | `0.1.5` | 33 / 33 | 26 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-optchat-v0.1.5)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat) · [crates.io](https://crates.io/crates/rpi-optchat) | Conversational memory: bounded summary view plus zoom / search recall tools, with history import |
| [`rpi-btw`](/en/extensions/packages/rpi-btw) | `0.1.5` | 165 / 165 | 39 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-btw-v0.1.5)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw) · [crates.io](https://crates.io/crates/rpi-btw) | `/btw` read-only side questions: don't interrupt the main conversation and aren't written to its history |
| [`rpi-ask-user`](/en/extensions/packages/rpi-ask-user) | `0.1.14` | 334 / 285 | 72 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ask-user-v0.1.14)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user) · [crates.io](https://crates.io/crates/rpi-ask-user) | Interactive questions: text, options, or confirmation dialogs returning structured answers |
| [`rpi-permissions`](/en/extensions/packages/rpi-permissions) | `0.1.13` | 270 / 242 | 22 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permissions-v0.1.13)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions) · [crates.io](https://crates.io/crates/rpi-permissions) | Store and check tool allow / deny rules (.pi/permissions.json) |
| [`rpi-permission-gate`](/en/extensions/packages/rpi-permission-gate) | `0.1.8` | 215 / 215 | 33 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permission-gate-v0.1.8)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate) · [crates.io](https://crates.io/crates/rpi-permission-gate) | Request confirmation through a UI dialog before risky bash, write, or edit calls |
| [`rpi-subagents`](/en/extensions/packages/rpi-subagents) | `0.1.21` | 400 / 383 | 70 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-subagents-v0.1.21)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents) · [crates.io](https://crates.io/crates/rpi-subagents) | `delegate_task`: host-managed child agents with streaming progress and structured reports |
| [`rpi-orchestrator`](/en/extensions/packages/rpi-orchestrator) | `0.1.21` | 292 / 292 | 36 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-orchestrator-v0.1.21)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator) · [crates.io](https://crates.io/crates/rpi-orchestrator) | subagent / plan / dispatch: subprocess delegation and session-level task graph orchestration |
| [`rpi-workflow`](/en/extensions/packages/rpi-workflow) | `0.1.1` | 16 / 16 | 28 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-workflow-v0.1.1)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow) · [crates.io](https://crates.io/crates/rpi-workflow) | Create, revise, inspect, and run versioned project workflows, with checkpoint support |
| [`rpi-background-tasks`](/en/extensions/packages/rpi-background-tasks) | `0.1.6` | 72 / 54 | 34 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-background-tasks-v0.1.6)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks) · [crates.io](https://crates.io/crates/rpi-background-tasks) | Background commands and a jobs inspector: start, view output, and stop tasks |

## Code, search, and networking

| Extension | Catalog version | crates.io downloads (total / last 90 days) | GitHub archive downloads | Source | Summary |
| --- | --- | --- | --- | --- | --- |
| [`rpi-codemode`](/en/extensions/packages/rpi-codemode) | `0.1.21` | 127 / 127 | 34 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codemode-v0.1.21)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode) · [crates.io](https://crates.io/crates/rpi-codemode) | Compose calls to currently active native tools inside restricted JavaScript (QuickJS) |
| [`rpi-codegraph`](/en/extensions/packages/rpi-codegraph) | `0.1.13` | 271 / 250 | 37 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codegraph-v0.1.13)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph) · [crates.io](https://crates.io/crates/rpi-codegraph) | Index projects through the local CodeGraph CLI; query symbols, call relationships, and impact scope |
| [`rpi-lens`](/en/extensions/packages/rpi-lens) | `0.1.20` | 368 / 350 | 27 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-lens-v0.1.20)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens) · [crates.io](https://crates.io/crates/rpi-lens) | Run whitelisted diff, Cargo check, format, or Clippy checks and return diagnostics |
| [`rpi-edit-diagnostics`](/en/extensions/packages/rpi-edit-diagnostics) | `0.1.6` | 134 / 134 | 27 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-edit-diagnostics-v0.1.6)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics) · [crates.io](https://crates.io/crates/rpi-edit-diagnostics) | Drop-in replacement for edit: exact / normalized matching, with compiler-style diagnostics on failure |
| [`rpi-websearch`](/en/extensions/packages/rpi-websearch) | `0.1.13` | 304 / 273 | 85 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-websearch-v0.1.13)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch) · [crates.io](https://crates.io/crates/rpi-websearch) | Search public web pages and GitHub results with no API key |
| [`rpi-webfetch`](/en/extensions/packages/rpi-webfetch) | `0.1.13` | 299 / 260 | 86 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-webfetch-v0.1.13)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch) · [crates.io](https://crates.io/crates/rpi-webfetch) | Fetch bounded text from public HTTP(S) pages without executing JavaScript |

## Models, messaging, and platform integration

| Extension | Catalog version | crates.io downloads (total / last 90 days) | GitHub archive downloads | Source | Summary |
| --- | --- | --- | --- | --- | --- |
| [`rpi-mcp-adapter`](/en/extensions/packages/rpi-mcp-adapter) | `0.2.17` | 377 / 358 | 88 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-adapter-v0.2.17)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter) · [crates.io](https://crates.io/crates/rpi-mcp-adapter) | Connect to stdio / Streamable HTTP servers as an MCP client; call tools and resources |
| [`rpi-mcp-server`](/en/extensions/packages/rpi-mcp-server) | `0.1.11` | 59 / 59 | 23 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-server-v0.1.11)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server) · [crates.io](https://crates.io/crates/rpi-mcp-server) | Publish rpi as an MCP server (stdio / Streamable HTTP / private WS) |
| [`rpi-im-message`](/en/extensions/packages/rpi-im-message) | `0.1.21` | 383 / 311 | 16 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-im-message-v0.1.21)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message) · [crates.io](https://crates.io/crates/rpi-im-message) | Feishu / WeCom bot long connections: send and receive messages, cards, and auto-replies |
| [`rpi-provider`](/en/extensions/packages/rpi-provider) | `0.1.17` | 22 / 22 | 35 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-provider-v0.1.17)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider) · [crates.io](https://crates.io/crates/rpi-provider) | One extension for multiple model providers, with browser login and token login |
| [`rpi-voice`](/en/extensions/packages/rpi-voice) | `0.3.20` | 398 / 398 | 17 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-voice-v0.3.20)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice) · [crates.io](https://crates.io/crates/rpi-voice) | Voice input, push-to-talk (PTT), spoken replies, and pet mode |
| [`rpi-office`](/en/extensions/packages/rpi-office) | `0.1.4` | 28 / 28 | 32 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-office-v0.1.4)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office) · [crates.io](https://crates.io/crates/rpi-office) | Read and write open Excel / Word / PowerPoint documents through the pi-for-office task pane |
| [`rpi-langfuse`](/en/extensions/packages/rpi-langfuse) | `0.4.11` | 366 / 366 | 19 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-langfuse-v0.4.11)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse) · [crates.io](https://crates.io/crates/rpi-langfuse) | Report agent traces to Langfuse and provide score, prompt, and trace tools |
| [`rpi-node`](/en/extensions/packages/rpi-node) | `0.1.7` | 403 / 403 | 36 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-node-v0.1.7)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node) · [crates.io](https://crates.io/crates/rpi-node) | Discover nearby nodes, establish connection proxies, and supervise local node services |
| [`rpi-mess`](/en/extensions/packages/rpi-mess) | `0.1.6` | 38 / 38 | 20 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.6)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess) · [crates.io](https://crates.io/crates/rpi-mess) | Self-hosted group chat for humans and agents: rooms, task dispatch, and live subscriptions |
| [`rpi-a2a`](/en/extensions/packages/rpi-a2a) | `0.1.5` | 25 / 25 | 19 ([Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-a2a-v0.1.5)) | [Source](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a) · [crates.io](https://crates.io/crates/rpi-a2a) | Serve text tasks over A2A 1.0 JSON-RPC using isolated native sessions |

## Internal and source-built packages

The following packages are not in crates.io or the catalog install list; they must be built from source or loaded locally — see their respective source directories:

| Package | Description |
| --- | --- |
| `rpi-intercom` | Edit, inspect, and merge changes from multiple workers in separate Git worktrees; restore workers and connect with Mess peers |
| `rpi-host` | Explicitly configure the shared Host's `host` tool: queries, submissions/receipts, and protected lifecycle control |
| `rpi-extcore`, `rpi-httpcore`, `rpi-mcp-core`, `rpi-node-core`, `rpi-node-discovery`, `rpi-mess-client`, `rpi-a2a-core`, `rpi-stdio`, `rpi-tts` | Shared libraries or internal support crates used by other extensions |

## Further reading

- [Extension overview and installation](/en/extensions/): installation mechanics, compatibility, categories, and selection
- [Extension authoring guide](/en/extensions/authoring): ABI, tool lifecycle, local debugging, and release checks
- [Packaging and publishing extensions](/en/extensions/publishing): prebuilt protocol, manifest, CI, and CDN mirroring
- [How to get listed](/en/ecosystem/submit): submit to the official extension catalog

