# `rpi-acp` — ACP Client Integration

`rpi-acp` lets rpi run as an external Agent in Zed, Open WebUI Computer, or other clients that support the Agent Client Protocol (ACP), providing streaming replies, tool-call interaction, permission requests, session persistence, resume, and cancellation.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-acp` (ACP Client Integration) |
| Category | Terminal, UI & Service Entry Points |
| Official catalog version | `0.2.29` |
| Latest version on crates.io | `0.2.29` |
| Source | [packages/rpi-acp](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-acp/README.md) · [crates.io](https://crates.io/crates/rpi-acp) |
| Install (recommended) | `rpi install rpi-acp` |
| Install (official repo / specific version) | `rpi install rpi-acp --github pi-rust/rpi-extension --version 0.2.29` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 739 |
| crates.io downloads (last 90 days) | 739 |
| GitHub Release platform archive downloads | 40 (`rpi-acp-v0.2.29`, 6 platform archives; manifest `rpi-extension.json` downloads 42) |
| Release date | 2026-12-13 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Main Capabilities

- **Standard ACP v1 stdio service**: In `--acp` mode it takes over process stdio and handles `initialize`, `session/new`, `session/prompt`, `session/cancel`, `session/load`, `session/resume`, `session/list`, and `session/set_config_option`.
- **Native session backend**: Each ACP session is backed by an `rpi --mode rpc` child process running in the `cwd` specified by the client; the host process itself makes no model calls, and tools, models, authentication, skills, and extension behavior match interactive rpi.
- **Session persistence**: New sessions use a stable UUID, and native JSONL history is stored in `~/.rpi/agent/acp/sessions` (can be overridden with `RPI_ACP_SESSION_DIR` as an absolute directory). `session/load` restores context and replays the current branch; `session/resume` restores context only; `session/list` discovers saved sessions.
- **Configuration options**: Model and Provider are selected as `provider/model` via the `model` configuration option; thinking level uses `thinking` (category `thought_level`). Live config observation is supported, sending `config_option_update` on change.
- **Client MCP tools**: Supports stdio and Streamable HTTP MCP tools provided by the client.
- **Permissions and questions**: Permission requests map to `session/request_permission`; clients supporting ACP Elicitation can answer `ask_user` questions, otherwise a private question extension or cancellation is used.
- **Standalone bridge**: The `rpi-acp-bridge` standalone executable shares the same service implementation as the extension; `RPI_BIN` can specify the native host.
- **Tool-name fidelity**: Native programmatic tool names are preserved verbatim in `ToolCall.name` and updates without inventing aliases; missing, null, or non-string names are omitted.

## Installation and Integration

```sh
rpi install rpi-acp
# or from repository source
task install
```

**Zed**: Add a custom external Agent in Zed's `settings.json` (`agent: open settings` → External Agents → Add Agent → Custom):

```json
{
  "agent_servers": {
    "rpi": {
      "type": "custom",
      "command": "rpi",
      "args": ["--acp"]
    }
  }
}
```

- Regular rpi arguments can be passed in `args`, for example `["--acp", "--model", "gateway/model"]`.
- On Windows, if `rpi.exe` is not on PATH, enter the full path.
- `rpi-acp` enables `rpi-permission-gate` for child sessions by default, so permission approvals appear in Zed; add `--bypass` to skip these approvals. After saving the configuration, restart Zed and create a new rpi thread from the Agent panel.

**Open WebUI Computer**: Make Computer's native ACP agent launch `rpi --acp` (an absolute path is recommended). The host must load `rpi-acp` and have a Provider/model configured. The connection is stdin/stdout JSON-RPC; in container deployments, mount the runtime, extension libraries, model configuration, and project into the container that starts rpi, and the path corresponding to `session/new.cwd` must exist.

## Configuration and Environment Variables

| Variable | Purpose |
| --- | --- |
| `RPI_ACP_NO_AUTO_REGISTER_ZED=1` | Disable automatic Zed settings registration |
| `RPI_ACP_SESSION_DIR` | Absolute directory for persisted ACP session history |
| `RPI_CODING_AGENT_DIR` | rpi configuration directory |
| `RPI_BIN` | Override the child rpi executable path |
| `RPI_ACP_NO_PERMISSION_GATE=1` | Prevent ACP from automatically adding permission-gate arguments (does not override an explicit `RPI_PERMISSION_GATE=1`) |

When backing up or restoring sessions, preserve each session's entire directory; native records declaring `assistant-progress-v1` also require a same-named `<transcript>.progress.jsonl` file placed alongside them.

## Session Persistence and Resume Details

- Sessions created by ACP 0.1.1 and earlier are ephemeral (`--no-session`) and cannot be resumed after the backend exits.
- `session/close` stops a connected session while retaining its transcript for later `load`/`resume`; unknown session IDs return `-32602`.
- A new `load/resume` locates the saved record before starting the native host; session discovery considers at most 256 workspace directories and 32768 other entries, with a 2-second cooperative scan budget; exceeding the budget returns a session error.
- Replay is prepared and validated by the core layer before sending ACP updates: native pagination returns at most 128 messages / 8 MiB serialized reply per page; the temporary page spool is at most 512 MiB (Unix permissions 0600), and the preparation phase is limited to 30 seconds.
- Oversized, incomplete, or changing history returns a session error rather than succeeding with truncation; an attached backend remains alive when replay errors, and a failed replay write ends the ACP connection.
- When an older host does not provide `get_messages`, it falls back to bounded native file reading (64 MiB total, 8 MiB per line).
- Initialization declares `sessionCapabilities.list`, and `session/list` supports `cwd` filtering and cursor pagination (fixed at 50 entries per page on the wire protocol).

## Limitations and Known Behavior

- **Not a security sandbox**: An ACP Agent is a local CLI running with the current user's permissions; permission interaction depends on the client and the Agent's own policy.
- **Client capabilities determine the experience**: Questions, replay, cancellation, MCP tools, and configuration updates all depend on client declarations and host version.
- **Early-version limitations**: Codex / OpenCode in 0.2.x did not complete a full reply within the 60-second smoke deadline; Claude completed a real handshake and prompt, as detailed in the acceptance records in the upstream README. Do not judge model availability from a successful handshake alone.
- `Usage` updates report only native context estimates and window, without inventing dollar costs; some adapters (such as Web) rebuild cumulative messages, which is not a guarantee of the original RPC frames.
- Non-empty MCP configuration requires a compatible version of the native external-tool host; upgrading only the bridge program does not automatically upgrade the host.
- ACP sessions do not yet support the same Fork/Clone, resource installation, queues, compaction, or multimodal capabilities as RPI.

## Related Links

- [UI and Services guide](/en/extensions/guides/frontends#rpi-acp)
- [WorkrPi agents and ACP backend](/en/workrpi/desktop/agents)
- [rpi-ui-adapter (Open WebUI)](/en/extensions/packages/rpi-ui-adapter)
- [rpi-permission-gate](/en/extensions/packages/rpi-permission-gate)
- [rpi-acp README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-acp/README.md)
- [rpi-acp source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp)
- [crates.io: rpi-acp](https://crates.io/crates/rpi-acp)
- [GitHub Release: rpi-acp-v0.2.29](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-acp-v0.2.29)
- [Extension catalog](/en/extensions/catalog)

