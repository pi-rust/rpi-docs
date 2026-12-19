# Glossary and Legend

This page explains names, abbreviations, status terms, and markers that appear repeatedly in the documentation, so readers new to the rpi ecosystem can look them up.

## Core Concepts

| Term | Meaning |
| --- | --- |
| **rpi** | A coding-agent runtime and terminal program written in Rust (project `pi-rust`); it can be used as a CLI, embedded as an SDK, or extended via `cdylib`. |
| **WorkrPi** | The desktop workbench and mobile client for rpi (project `rpi-work`), connecting through nodes to run Agent tasks with rpi. |
| **Host** | The `rpi` process that loads extensions and runs the Agent loop, or the WorkrPi node process running a workspace. |
| **Node** | The WorkrPi data owner that stores projects, sessions, history, and running tasks; the local desktop app, `rpi-work serve` headless mode, and remote computers are all nodes. |
| **Session** | A continuous conversation and its tool calls, thinking, usage, and settlement records; rpi saves sessions as JSONL by default. |
| **Workspace** | The current directory or project folder when starting a session; Agent tools work inside this directory by default. |
| **Resource** | The collective term for content that rpi can install and manage: extensions, Agent Packages, skills, prompt templates, and themes. |
| **Extension** | A Rust `cdylib` dynamic library built with `rpi-plugin-sdk` that adds tools, commands, event handlers, Providers, resources, or service entry points to the host. |
| **Agent Package** | A complete Agent distributed as a bundle of persistent instructions, skills, prompt commands, and optional extensions (`rpi-package.json` + ZIP). |
| **Skill** | An instruction-based capability containing `SKILL.md` and optional reference materials, which can be discovered automatically by the model or invoked explicitly via `/skill:name`. |
| **Desktop Plugin** | A TAR archive extension for WorkrPi (`plugin.json`) that can combine desktop UI contributions and bundled Packages, skills, and extensions. |
| **Main package** | The core Agent Package selected in a session's resource configuration; skills, extensions, and tool policies are layered on top. |
| **Exact resource config** | A startup mode that explicitly declares the main package, instructions, and tool allowlist via `--resource-config` and similar options, without falling back to other resources. |
| **Official / Community** | Official repositories are included in the catalog's trusted list and display an official badge; community repositories enter the review queue after submission. |

## Protocols and Interfaces

| Term | Meaning |
| --- | --- |
| **ABI** | Application Binary Interface: the stable calling convention between the host and extension dynamic libraries, defined and checked by `rpi-plugin-sdk`. |
| **cdylib** | A C-style dynamic library produced by Rust (`.dylib` on macOS, `.so` on Linux, `.dll` on Windows), used as the carrier for rpi extensions. |
| **SDK** | Software Development Kit; the rpi SDK includes crates such as `rpi-agent`, `rpi-ai`, `rpi-tools`, and `rpi-harness`. |
| **CLI / TUI / GUI** | Command-line interface / terminal user interface / graphical user interface; rpi provides `rpi` (default TUI), `rpi --console`, and WorkrPi (GUI). |
| **RPC** | Remote Procedure Call; rpi's `--mode rpc` uses a JSONL protocol with one JSON object per line, and `rpi-server` adds a JSON-RPC 2.0 transport on top. |
| **JSONL** | A text format with one JSON object per line, used for session records, event streams, and RPC input/output. |
| **JSON-RPC 2.0** | A JSON-based remote procedure call protocol; rpi-server (TCP/WS/WSS), MCP, and A2A all use its request/response/notification structures. |
| **SSE** | Server-Sent Events, a unidirectional event stream pushed from server to browser; rpi-web and rpi-http use it for real-time replies and notifications. |
| **WebSocket / WSS** | Full-duplex long-lived connection / WebSocket encrypted with TLS; used for WorkrPi real-time sync, rpi-server, and some MCP/A2A scenarios. |
| **TLS / HTTPS** | Transport-layer encryption / HTTP over TLS; public deployments, QR-code authorization, and strict security mode use certificate and fingerprint verification. |
| **OAuth** | Third-party authorization login flow; `rpi-provider` and WorkrPi subscription login use it to obtain or exchange tokens. |
| **MCP** | Model Context Protocol: a protocol for interaction between models/Agents and external tools or resource servers; `rpi-mcp-adapter` consumes MCP, and `rpi-mcp-server` exposes MCP. |
| **ACP** | Agent Client Protocol: a protocol for interaction between editors/clients and Agents; `rpi-acp` lets rpi run as an ACP Agent in clients such as Zed and Open WebUI Computer. |
| **A2A** | Agent-to-Agent protocol 1.0; `rpi-a2a` provides text tasks over A2A JSON-RPC. |
| **API** | Application Programming Interface; rpi-http provides `/api/v1` HTTP/SSE endpoints, and the official website catalog provides `/api/packages`. |
| **stdio** | Standard input/output; extensions, MCP clients/servers, and ACP commonly use stdio to transport data. |

## Models, Usage, and Voice

| Term | Meaning |
| --- | --- |
| **Provider** | A model service provider or compatible gateway, such as Anthropic, OpenAI-compatible, DeepSeek, or OpenRouter. |
| **Token** | The unit for model billing and context measurement; input, output, cache reads, and cache writes are counted separately. |
| **Context window** | The maximum number of Tokens a model can hold in a single request; approaching the limit triggers context compaction. |
| **Context compaction** | Summarizing earlier parts of a conversation while keeping recent messages verbatim so the session can continue; the original history remains stored in the session tree. |
| **Thinking level** | The model's reasoning effort tier; the standard tiers are `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max`, and model-declared native tiers may also be used. |
| **TPM** | Tokens Per Minute, the total Tokens of requests completed in the last 60 seconds (shown by `rpi-run-stats`). |
| **TTFT** | Time To First Token, the time from sending a request to the first non-empty output delta. |
| **tok/s** | Output Token speed: output Tokens of the latest response ÷ total request time. |
| **STT / TTS / PTT** | Speech-to-text / text-to-speech / Push-To-Talk (hold to talk). |
| **SenseVoice** | An offline multilingual speech recognition model used by default by `rpi-voice` (about 240 MB download on first use). |
| **Compact deltas / Snapshot** | Message update modes for `--mode rpc`: the former sends only deltas, while the latter carries cumulative snapshots; older clients interpret updates as `snapshot`. |

## Workflows and Tasks

| Term | Meaning |
| --- | --- |
| **Plan mode / read-only planning** | A planning mode that only allows investigation and submitting a plan, without modifying code (`rpi-plan-mode`). |
| **Goal mode** | Sets a persistent goal for a session branch and automatically continues advancing after settlement (`rpi-goal`). |
| **Subagent** | An Agent delegated by a parent Agent with its own turns and budget; `rpi-subagents` uses host in-memory child sessions, while `rpi-orchestrator` uses `rpi -p` subprocesses. |
| **DAG** | Directed Acyclic Graph; `rpi-orchestrator`'s `plan` expresses task dependencies as a DAG and then `dispatch`es in ready waves. |
| **Workflow** | Versioned multi-step definitions in `rpi-workflow`, stored in `.rpi/workflows/`, calling ordinary tools in order. |
| **Checkpoint** | A persisted progress record for a workflow, goal, or queue; `outcome_unconfirmed` means a step may already have side effects and requires user verification. |
| **Worktree** | A Git worktree; multiple workers can each check out an independent worktree to avoid interfering with one another (`rpi-intercom`). |
| **Sidecar** | A side file/component in which the host stores state or processes for child sessions, such as ACP session binding files and WorkrPi's `rpi-node` service. |
| **Hook** | Event handling triggered by the host at lifecycle points such as before a tool call; `rpi-permissions` relies on the `before_tool_call` hook to enforce policy. |
| **Veto** | An event handler returning `EVENT_HANDLER_ABORT` to block the current operation; `rpi-permission-gate` uses it to intercept denied tools. |

## Catalog, Publishing, and Statistics

| Term | Meaning |
| --- | --- |
| **Extension catalog** | Catalog records corresponding to the official website's `/packages`; the public API returns only listed entries. |
| **topic** | GitHub repository topic tags used for catalog discovery (`rpi-extension`, `rpi-package`, `rpi-skills`, `rpi-plugins`). |
| **manifest** | A JSON file describing version, platform, file paths, and hashes, such as `rpi-extension.json`, `release.json`, `rpi-package.json`, or `plugin.json`. |
| **prebuilt** | A dynamic library archive built in advance by the publisher for each target platform; the installer verifies it and installs it directly. |
| **Source-only / `build: source`** | Only source code is published; the installer checks out the commit and builds it with `rpi install --path .`. |
| **target triple** | A Rust platform identifier, such as `aarch64-apple-darwin`, `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, or `x86_64-unknown-linux-musl`. |
| **musl / GNU** | Two C runtime library ABIs on Linux; the host and extension must match, and a GNU archive cannot substitute for musl. |
| **SHA-256** | A file integrity hash; manifests record a 64-character lowercase hexadecimal digest, verified during installation and before and after mirror sync. |
| **CDN / RustFS** | Content Delivery Network / S3-compatible object storage; the domestic mirror is stored under the corresponding tag path on `assets.bigfisharc.cn`, while GitHub remains the authoritative source. |
| **Catalog MCP** | The login-free Streamable HTTP MCP provided by the official website: `/api/agent/mcp`, used for duplicate checks, prechecks, and submission for review. |
| **preview** | Before submission, the catalog validates repository metadata, Release assets, and installation information, returning a `previewId` and suggested fixes. |
| **crates.io** | The Rust package registry; displays the extension's latest version and download counts (total / last 90 days). |
| **GitHub Release downloads** | Cumulative downloads of per-platform archive assets in the Release for the current version `<name>-v<version>` (documentation statistics exclude the manifest JSON). |
| **PWA** | Progressive Web App; the documentation site and WorkrPi Web support installation to the home screen/desktop and use Service Worker caching. |

## Status Terms

| Status | Context | Meaning |
| --- | --- | --- |
| **Installed / Not signed in / Available** | WorkrPi Agent (ACP) | Launch program found / must sign in or configure a model first / connection test passed |
| **Installed / Not listed / Pending review / Rejected / Unlisted** | Catalog admin | The package's review status in the catalog; the public API only reads `published` |
| **active / waiting / paused / blocked / usage_limited / budget_limited / complete** | Goal mode | In progress / waiting for an external event / paused / blocked / usage-limited / out of budget / complete |
| **completed / error / cancelled / timed_out / terminated** | Code Mode result summary | Script execution result status |
| **pending / in_progress / completed** | Todo list | Pending / in progress / completed |
| **outcome_unconfirmed / between_steps / failed / stopped / completed** | Workflow checkpoint | Step outcome unconfirmed / between steps / failed / stopped / completed |
| **Local: pending send / Queued on node / Sent · awaiting processing / Local · needs verification** | WorkrPi follow-up messages | Staged locally / Queued on node / Handed off to node / Verify after restart |

## Related Reading

- [Ecosystem and Submission](./index.md)
- [How to Get Listed](./submit.md)
- [rpi Documentation](/en/rpi/) · [Extension Catalog](/en/extensions/catalog) · [WorkrPi](/en/workrpi/)
