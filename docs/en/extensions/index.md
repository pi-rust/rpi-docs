---
description: "Learn how rpi loads native Rust extensions through a C ABI. Compare installation sources, platform support, permissions and extension capabilities."
---

# rpi Extensions

An rpi extension is a native Rust dynamic library (`cdylib`). The rpi host loads it through the C ABI defined by `rpi-plugin-sdk`. It can register tools, slash commands, model providers, UI components, event handlers or services. Session resource settings and tool policy determine what the model can use. For WorkrPi panels and toolbar entries, see [desktop plugins](/en/plugins/).

[Extension catalog (35 entries, with downloads and source)](./catalog.md) · [Writing extensions](./authoring.md) · [Packaging and publishing](./publishing.md) · [How to get listed](/en/ecosystem/submit)

## Ecosystem scale (statistics snapshot)

| Metric | Value |
| --- | --- |
| Installable extensions in the official catalog | 35, across 4 categories |
| crates.io cumulative downloads | 12,857 |
| crates.io downloads in the last 90 days | 12,066 |
| Platform archive downloads for current-version GitHub Releases | 1,356 |
| Official build platforms | Windows x64, Linux GNU x64 / ARM64, Linux x64 musl (some GNU-only exceptions), macOS Intel / Apple Silicon |
| Statistics date | 2026-12-20 (see the [extension catalog](./catalog.md) for details; real-time values are authoritative on crates.io and GitHub) |

## What extensions can do

rpi extensions are capability-based: they call only the optional capabilities the host explicitly provides, and return an error or degrade gracefully when a capability is missing. Common capabilities include:

| Capability | Description | Representative extensions |
| --- | --- | --- |
| Tool | Register model tools and manage [execution, cancellation, and cleanup](/en/extensions/lifecycle#tools) | `rpi-todo`, `rpi-mcp-adapter`, `rpi-websearch` |
| Command and completion | Register slash commands and input completions to wire templates or actions into the interactive UI | `rpi-plan-mode`, `rpi-btw`, `rpi-optchat` |
| Event handler | Observe [lifecycle events](/en/extensions/lifecycle) and use startup or tool approval hooks to block specific actions | `rpi-permission-gate`, `rpi-langfuse` |
| Resource discovery | Dynamically supply paths for skills, prompts, themes, and more | `rpi-tui`, theme extensions |
| Model provider | Register new model providers, catalogs, and authentication strategies | `rpi-provider` |
| Renderers and UI components | Add status lines, panels, dialogs, or UI entry points | `rpi-run-stats`, `rpi-voice` |
| Service entry points (stdio / network) | Take over stdio or start local services, exposing rpc/HTTP/ACP/MCP/A2A interfaces to external clients | `rpi-acp`, `rpi-http`, `rpi-mcp-server`, `rpi-a2a` |

## Choosing extensions by need

| I want to… | Recommended extensions | Details |
| --- | --- | --- |
| Get a full modern terminal UI | `rpi-tui` | [rpi-tui](/en/extensions/packages/rpi-tui) |
| See speed, token, and cost statistics in real time | `rpi-run-stats` | [rpi-run-stats](/en/extensions/packages/rpi-run-stats) |
| Use rpi in a browser | `rpi-web` | [rpi-web](/en/extensions/packages/rpi-web) |
| Connect rpi to Zed / ACP clients | `rpi-acp` | [rpi-acp](/en/extensions/packages/rpi-acp) |
| Connect rpi to Open WebUI | `rpi-ui-adapter` | [rpi-ui-adapter](/en/extensions/packages/rpi-ui-adapter) |
| Control a terminal session from another machine | `rpi-server` | [Remote session guide](/en/extensions/guides/remote) |
| Provide a programming interface (RPC / HTTP) | `rpi-server` / `rpi-http` | [rpi-server](/en/extensions/packages/rpi-server) · [rpi-http](/en/extensions/packages/rpi-http) |
| Let the agent plan before acting | `rpi-plan-mode` | [rpi-plan-mode](/en/extensions/packages/rpi-plan-mode) |
| Keep pushing a goal forward over the long term | `rpi-goal` | [rpi-goal](/en/extensions/packages/rpi-goal) |
| Track a session task list | `rpi-todo` | [rpi-todo](/en/extensions/packages/rpi-todo) |
| Delegate subtasks / collaborate in parallel | `rpi-subagents` / `rpi-orchestrator` | [rpi-subagents](/en/extensions/packages/rpi-subagents) · [rpi-orchestrator](/en/extensions/packages/rpi-orchestrator) |
| Reuse versioned workflows | `rpi-workflow` | [rpi-workflow](/en/extensions/packages/rpi-workflow) |
| Ask questions or request confirmation mid-run | `rpi-ask-user` / `rpi-permission-gate` | [rpi-ask-user](/en/extensions/packages/rpi-ask-user) · [rpi-permission-gate](/en/extensions/packages/rpi-permission-gate) |
| Run long commands and dev servers | `rpi-background-tasks` | [rpi-background-tasks](/en/extensions/packages/rpi-background-tasks) |
| Browse conversational memory or ask side questions | `rpi-optchat` / `rpi-btw` | [rpi-optchat](/en/extensions/packages/rpi-optchat) · [rpi-btw](/en/extensions/packages/rpi-btw) |
| Compose multi-step tool calls | `rpi-codemode` | [rpi-codemode](/en/extensions/packages/rpi-codemode) |
| Code indexing, diagnostics, and precise editing | `rpi-codegraph` / `rpi-lens` / `rpi-edit-diagnostics` | [rpi-codegraph](/en/extensions/packages/rpi-codegraph) · [rpi-lens](/en/extensions/packages/rpi-lens) · [rpi-edit-diagnostics](/en/extensions/packages/rpi-edit-diagnostics) |
| Search the web and fetch pages | `rpi-websearch` / `rpi-webfetch` | [rpi-websearch](/en/extensions/packages/rpi-websearch) · [rpi-webfetch](/en/extensions/packages/rpi-webfetch) |
| Connect to MCP servers / serve MCP | `rpi-mcp-adapter` / `rpi-mcp-server` | [rpi-mcp-adapter](/en/extensions/packages/rpi-mcp-adapter) · [rpi-mcp-server](/en/extensions/packages/rpi-mcp-server) |
| Connect Feishu / WeCom bots | `rpi-im-message` | [rpi-im-message](/en/extensions/packages/rpi-im-message) |
| Add more model providers | `rpi-provider` | [rpi-provider](/en/extensions/packages/rpi-provider) |
| Voice input and speech output | `rpi-voice` | [rpi-voice](/en/extensions/packages/rpi-voice) |
| Work with Office documents | `rpi-office` | [rpi-office](/en/extensions/packages/rpi-office) |
| Tracing and evaluation (Langfuse) | `rpi-langfuse` | [rpi-langfuse](/en/extensions/packages/rpi-langfuse) |
| Node discovery / self-hosted group chat / A2A task service | `rpi-node` / `rpi-mess` / `rpi-a2a` | [rpi-node](/en/extensions/packages/rpi-node) · [rpi-mess](/en/extensions/packages/rpi-mess) · [rpi-a2a](/en/extensions/packages/rpi-a2a) |

## Installation mechanics

### Common commands

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

Restart rpi and enter `/todos` to verify the install. Omit `--version` to select the latest stable tag for that extension. On slow connections, append `--cdn https://assets.bigfisharc.cn` to use the archive mirror. Manifests still come from GitHub.

Use `rpi extension update rpi-todo` for one extension or `rpi extension update` for all eligible extensions. To remove the extension, run `rpi uninstall rpi-todo`.

To build and install a trusted local extension, run this in its crate directory.

```sh
rpi install --path .
```

During development use `rpi dev` for hot reloading, `rpi dev-local` for isolated testing or `rpi package link` to link into a project.

After installing, restart `rpi` or run `/reload`; the extension loads in subsequent sessions. See [rpi resource management](/en/rpi/resources) for more on resource management.

### Prebuilt installation pipeline

1. Use the repository selected by `--github`. Otherwise the installer normally reads `repository` from crates.io. Prebuilt `rpi-tui` installs default to the official extension repository.
2. Read `rpi-extension.json` (schema v1) from the `<package>-v<version>` Release.
3. Match the prebuilt archive by exact target triple (GNU and musl are separate, MSVC and GNU are separate, x86_64 and aarch64 are separate).
4. Verify `name`, `version`, `repository`, `tag`, `source_commit`, the SDK version, and `plugin_abi`.
5. Download the archive, verify the archive size and SHA-256, extract the declared library file, then verify the library file's SHA-256.
6. Write transactionally into `~/.rpi/agent/extensions` (or the directory given by `RPI_CODING_AGENT_DIR`) and record the version, repository, platform, source commit, SDK ABI, and checksums.

Publishers must upload all platform archives first and `rpi-extension.json` last. A missing manifest, a missing platform, or a failed verification fails outright — there is no automatic fallback to compiling from source; use `--build` or `--path` explicitly when you need that. See [Packaging and publishing](./publishing.md) for the full protocol.

## Versions, ABI, and platform compatibility

- Extensions are bound to the `rpi-plugin-sdk` ABI: the official workspace currently pins SDK `=0.31.0` and requires Rust 1.88 or newer; host and extension must use compatible SDK/ABI, and prebuilt installation checks this before writing.
- Extensions are versioned and released independently and do not use a repository-wide latest Release; version tags are immutable and archives for the same version keep identical bytes.
- Official builds cover Windows x64, Linux GNU x64 / ARM64, Linux x64 musl, and macOS Intel / Apple Silicon. Extensions with native system dependencies (such as `rpi-voice`, which depends on ALSA, OpenSSL, and sherpa-onnx) ship GNU builds only.
- Extensions may ship verified runtime auxiliary files with the package (`runtime-assets.json` lists paths, sizes, and SHA-256; ≤128 MiB per file, ≤256 MiB total, ≤128 entries).
- Some extensions require newer host capabilities (for example `rpi-btw` needs the SideQuestion protocol from rpi 0.6.0+, and `rpi-codemode` needs the six capabilities of ToolProgram action 30); a host that lacks them fails explicitly or degrades instead of crashing.

## Security model

- Native extensions run with the current user's privileges — they are not an OS sandbox. Install only extensions from trusted sources, and check the repository, version, permissions, and checksums before installing.
- Model-facing tool descriptions and parameter schemas are part of the public contract (see [Tool description guidelines](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)).
- Networking tools reject private/local addresses or require explicit authorization; extensions that write externally, post to bots, touch databases, execute remotely, or upload files list their limits and verification requirements on their own detail pages.
- Reserved context injected by the host (`__rpi`) is not a model parameter; extensions must tolerate extra top-level fields and respect host boundaries.
- Third-party extensions can also be installed with `--github OWNER/REPO`, or submitted to the official catalog via [How to get listed](/en/ecosystem/submit).

## Official repository and releases

`pi-rust/rpi-extension` is the official extensions' crates.io and GitHub Release publishing repository:

- `packages/<name>/`: source, README, and tests for each extension; every name in the [extension catalog](./catalog.md) links to a detail page and source directory.
- `catalog/packages.json`: the catalog index, recording install commands, versions, repositories, and prebuilt manifest URLs.
- `docs/`: the prebuilt distribution protocol, tool description guidelines, GitHub-only release process, MCP and UI adapter notes, and more.
- Release entry points: `Version and publish crates` (`release-cargo.yml`, `dry-run` / `prepare` / `publish`), `Publish GitHub extensions` (GitHub-only re-publish), `release-assets.yml`, `release-web.yml`, and an optional RustFS/CDN mirror.

See [Packaging and publishing](./publishing.md) for the detailed release process and verification commands, and [How to get listed](/en/ecosystem/submit) for third-party listing.

## Category docs

| Category | Document | Extensions |
| --- | --- | --- |
| Terminal, UI, and service entry points | [Usage guide](./guides/frontends.md) | `rpi-tui`, `rpi-run-stats`, `rpi-web`, `rpi-server`, `rpi-http`, `rpi-acp`, `rpi-ui-adapter` |
| Tasks, planning, and collaboration | [Usage guide](./guides/agent-workflow.md) | `rpi-plan-mode`, `rpi-goal`, `rpi-todo`, `rpi-optchat`, `rpi-btw`, `rpi-ask-user`, `rpi-permissions`, `rpi-permission-gate`, `rpi-subagents`, `rpi-orchestrator`, `rpi-workflow`, `rpi-background-tasks` |
| Code, search, and networking | [Usage guide](./guides/code-and-web.md) | `rpi-codemode`, `rpi-codegraph`, `rpi-lens`, `rpi-edit-diagnostics`, `rpi-websearch`, `rpi-webfetch` |
| Models, messaging, and platform integration | [Usage guide](./guides/integrations.md) | `rpi-mcp-adapter`, `rpi-mcp-server`, `rpi-im-message`, `rpi-provider`, `rpi-voice`, `rpi-office`, `rpi-langfuse`, `rpi-node`, `rpi-mess`, `rpi-a2a` |

## Related documentation

- [Your first Rust tool](./first-tool.md) · [Providers and OAuth](./provider-authoring.md) · [Extension lifecycle](./lifecycle.md)

- [WorkrPi resources, extensions, and plugins](/en/workrpi/desktop/resources): install and select extensions in the desktop resource center
- [Extension authoring guide](./authoring.md): ABI, tool lifecycle, best practices, and local debugging
- [Packaging and publishing extensions](./publishing.md): prebuilt distribution protocol, manifest, CI, and CDN
- [Agent Packages](/en/packages/): combine extensions, skills, and instructions into a complete agent
- [How to get listed](/en/ecosystem/submit): add a third-party extension to the official catalog
