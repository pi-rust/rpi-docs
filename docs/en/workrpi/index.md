---
title: "WorkrPi Desktop Workspace and Mobile Clients"
description: "Use WorkrPi on macOS, Windows or Linux to manage projects and agent sessions, review Git changes and reconnect from a phone or another computer."
---

# WorkrPi

WorkrPi is the desktop workspace and mobile client for rpi. It brings projects, agent sessions, file and Git changes, an embedded browser, resource installation, and collaboration together in one interface; agents and task execution are always handled by the rpi node.

[Download latest](https://github.com/pi-rust/rpi-work/releases/latest) · [All releases](https://github.com/pi-rust/rpi-work/releases) · [Source repository](https://github.com/pi-rust/rpi-work)

<script setup>
import WorkrPiShowcase from '../../.vitepress/theme/WorkrPiShowcase.vue'
</script>

<WorkrPiShowcase />

Images from the [WorkrPi demo](https://rpi.bigfisharc.cn/workrpi.html) and the [desktop plugin acceptance tests](https://github.com/pi-rust/rpi-work/tree/v0.1.89/docs/reviews/desktop-plugin-platform) ([MIT license](/images/workrpi/LICENSE.txt)).

## Product Components

| Component | Role | Runs on |
| --- | --- | --- |
| **Desktop workspace** (`apps/work-desktop`) | Native desktop window: projects and sessions, models, agents, files/Git, embedded browser, resources and plugins, collaboration and background operation | macOS / Windows / Linux |
| **Mobile** (`apps/work-mobile`) | Flutter client: sessions, drafts, attachments, queue, Goal, offline cache, tablet multi-pane layouts | Android / iOS |
| **Node (node)** | Sole owner of projects, sessions, tasks, and history; runs agents | Local desktop, headless `rpi-work serve` node, or a remote computer |
| **`rpi-work` CLI** (`apps/work-cli`) | Connects to an existing node for scripted operations, starts a headless node in the foreground, and manages desktop plugins | Any terminal |
| **Cross-network pairing bridge** (`work-pair-bridge`) | Relay service for first-time QR pairing and automatic reconnection across networks | Self-hosted or default service |

```text
Desktop / Mobile / CLI / Browser (rpi-web)
        │  HTTPS + WebSocket (login, QR ticket, live events)
        ▼
WorkrPi node (workspace, projects, sessions, resources, tasks)
        │  rpi --mode rpc / ACP subprocess
        ▼
rpi host + model providers + tools + extensions
```

**Core rule**: A data directory has only one owner. The node stores projects and sessions; clients only present and operate on them. Two clients connected to the same node see the same sessions and history.

## What You Can Do with WorkrPi

| Capability | Description | Documentation |
| --- | --- | --- |
| Projects and sessions | Multi-node project tree, session tabs, pin/archive/hide, search (⌘K), Needs Attention group, usage and context, draft recovery, follow-up message queue | [Desktop Workspace](./desktop/workspace.md) |
| Files and Git | Project file tree, editor, Markdown/HTML preview, file search (⌘P / ⌘⇧F), staged/unstaged diffs, annotations, AI commit messages, commit and push, worktree review | [Files, Git, and Review](./desktop/files-git.md) |
| Models and providers | Node-level providers and global default model, API Key / subscription login (OAuth), custom endpoints, model testing, thinking levels, batch editing, credential cleanup | [Models and Providers](./desktop/models.md) |
| Agent switching | RPI, Claude, Codex, OpenCode, Pi (ACP); one-click and manual installation, login and connection testing, Pi model source reuse | [Agents and ACP Backends](./desktop/agents.md) |
| Resource Center | Discover/install/update Packages, skills, extensions, and desktop plugins; node-global and project scopes; project default and session configuration; online catalog and download tasks | [Resources, Extensions, and Plugins](./desktop/resources.md) |
| Embedded browser | Multiple account containers, 2–9 containers side by side, web element annotations, web automation observe/interact/upload/download/screenshot, console errors, Playwright plugins | [Embedded Browser](./desktop/browser.md) |
| Collaboration | Local collaboration, LAN discovery, one-time QR authorization, shared password, two-step verification, strict security mode, cross-network pairing and routing, device isolation, browser access | [Collaboration and Remote Nodes](./desktop/collaboration.md) |
| Mobile | QR or password connection, models and thinking levels, drafts and attachments, follow-up message queue, offline and reconnect, Goal bar, tablet layout, app updates | [Mobile Guide](./mobile.md) |
| Headless node and CLI | `rpi-work serve`, readiness JSON, graceful shutdown, authentication environment variables, CLI command set, plugin commands | [Headless Node and CLI](./headless.md) |
| Updates and troubleshooting | App and host updates, download sources/mirrors/proxies, common issues, platform notes | [Updates, Download Sources, and FAQ](./updates.md) |
| Building from source | Desktop and mobile builds, platform dependencies, tests and packaging, storage directories, extension and plugin entry points | [Building from Source](./development.md) |

## Platforms and Downloads

| Platform | Release package | Notes |
| --- | --- | --- |
| macOS (Apple Silicon) | `WorkrPi-macos-arm64` / `WorkrPi.app` | Must be extracted before launching; supports menu bar background mode and automatic updates |
| macOS (Intel) | `WorkrPi-macos-x64` | Same as above |
| Windows (x64) | `WorkrPi-windows-x64` / `WorkrPi.exe` | Closing the window minimizes to the tray by default; requires the WebView2 runtime |
| Linux | `WorkrPi-linux-*` | The Chinese interface requires system CJK fonts; under Wayland, the embedded browser uses the system default browser |
| Android (ARM64) | `WorkrPi-android-arm64.apk` | The production build with a fixed signature can coexist with older Android clients |
| iOS | Exported as an Ad Hoc IPA by the repository's **WorkrPi iOS signed IPA** workflow | Requires registered devices and signing |

## Quick Start

1. Download and open WorkrPi. On first launch, it detects the local `rpi`. Follow the prompts to download it or select an existing `rpi`, or connect directly to an existing node.
2. Click "＋" next to "Projects" on the left to add a project folder (for a remote node, choose a directory on the remote machine).
3. Select a model and thinking level in the input bar, enter a task, and send it. If no model is available, configure one under "Settings → Models → Add Provider".
4. To access WorkrPi from a phone or another computer, enable local collaboration under "Settings → Collaboration", prepare `rpi-node`, and restart; then turn on "Allow WorkrPi Connections".

For complete steps, see [Installation and Your First Conversation](./getting-started.md).

## Key Concepts

### Node and Session Ownership

- The node stores projects, sessions, history, resource copies, and running tasks; sessions belong to a node, project, and working directory.
- The local desktop workspace, a headless `rpi-work serve` node, and a remote computer are all nodes; the CLI connects to `http://127.0.0.1:13031/` by default.
- After a phone connects to a node, it shares projects, sessions, and history; when offline, it can view cached data but cannot advance tasks.

### Models, Agents, and Resources

- Each node independently stores providers, credentials, and the global default model; a session can remember its own model and thinking level.
- The default agent is RPI; Claude, Codex, OpenCode, and Pi run via ACP on the **node host**, not on the client.
- Resources include Packages, skills, extensions, and desktop plugins; after installation, you must select them in the project default configuration or session configuration before they are actually loaded.

### Security and Privacy

- By default, WorkrPi is only suitable for trusted networks; for public network access, use a same-origin HTTPS entry point, strict security mode, a shared password, and two-step verification, and restrict source networks.
- Remote project file writes are disabled by default; set `RPI_WORK_REMOTE_PROJECT_FILE_WRITES=1` explicitly to enable them.
- One-time QR codes are short-lived credentials; cross-network devices can be revoked independently; roaming tunnels enable device isolation by default.
- Desktop plugin panels require the user to authorize host capabilities in the installation preview, and panel authorization can be revoked at any time.

## Relationship to Other Projects

- [rpi](/en/rpi/): The execution host for WorkrPi, providing the agent loop, tools, sessions, models, and extensions.
- [Extensions](/en/extensions/): `rpi-node`, `rpi-web`, `rpi-mcp-adapter`, `rpi-goal`, `rpi-im-message`, `rpi-provider`, and other extensions are installed on demand in WorkrPi.
- [Desktop Plugins](/en/plugins/): 20 plugin panels and tools that can be installed in WorkrPi.
- [Agent Packages](/en/packages/): `rpi-help`, `rpi-devflow`, `blogs`, and the blog writing assistant.
- [Skills](/en/skills/): Install and select them under "Resource Catalog → Installed → Skills".

## Documentation Map

| Topic | Page |
| --- | --- |
| Installation and your first conversation | [getting-started](./getting-started.md) |
| Projects, sessions, drafts, queue, approvals, notifications, background operation, shortcuts, storage | [desktop/workspace](./desktop/workspace.md) |
| Files, editor, Git, and review | [desktop/files-git](./desktop/files-git.md) |
| Embedded browser, multiple accounts, and web automation | [desktop/browser](./desktop/browser.md) |
| Models, thinking levels, and providers | [desktop/models](./desktop/models.md) |
| Agents and ACP backends | [desktop/agents](./desktop/agents.md) |
| Resources, extensions, and plugins | [desktop/resources](./desktop/resources.md) |
| Collaboration and remote nodes | [desktop/collaboration](./desktop/collaboration.md) |
| Mobile | [mobile](./mobile.md) |
| Headless node and CLI | [headless](./headless.md) |
| Updates, download sources, and FAQ | [updates](./updates.md) |
| Building from source and development | [development](./development.md) |
