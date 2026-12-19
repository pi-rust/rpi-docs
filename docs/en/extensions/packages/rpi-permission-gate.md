# `rpi-permission-gate` — Tool Call Confirmation Gate

Before potentially dangerous tools (`bash`, `write`, `edit`) execute, `rpi-permission-gate` requests user confirmation through a host extension UI dialog; if the user declines, the call is blocked. It is a generic policy layer that relies only on the host's `on("tool_call")` veto and `UiDialog` capability.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-permission-gate` (Tool Call Confirmation Gate) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.8` |
| Latest crates.io version | `0.1.8` |
| Source | [packages/rpi-permission-gate](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permission-gate/README.md) · [crates.io](https://crates.io/crates/rpi-permission-gate) |
| Installation (recommended) | `rpi install rpi-permission-gate` |
| Installation (official repo / specific version) | `rpi install rpi-permission-gate --github pi-rust/rpi-extension --version 0.1.8` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 215 |
| crates.io downloads (last 90 days) | 215 |
| GitHub Release platform archive downloads | 33 (`rpi-permission-gate-v0.1.8`, 6 platform archives; manifest `rpi-extension.json` downloads 47) |
| Release published | 2026-12-04 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Enabling

The extension is disabled by default to avoid hanging headless clients that cannot answer UI dialogs:

```sh
rpi --permission-gate           # command-line flag
RPI_PERMISSION_GATE=1 rpi       # or environment variable
rpi --permission-gate --bypass  # skip the gate for this run only
```

- `rpi-acp` enables `--permission-gate` for child sessions by default, so permission approvals appear in clients such as Zed; use `rpi --acp --bypass` to skip these approvals.
- `--bypass` takes precedence over `--permission-gate` and `RPI_PERMISSION_GATE=1`, affects only the current process (and ACP child processes), and does not modify saved settings; it disables only this gate, while other extension policies and ordinary questions still apply.
- The legacy variable `RPI_ACP_NO_PERMISSION_GATE=1` is still supported: it prevents ACP from adding the enabling flag, but does not override an explicit `RPI_PERMISSION_GATE=1`.

## Behavior and Limitations

| Tool | Dialog summary | Gated |
| --- | --- | --- |
| `bash` | Command (truncated) | Yes |
| `write` | `write <path> (<n> bytes)` | Yes |
| `edit` | `edit <path> (<n> replacements)` | Yes |
| Other tools | — | No |

- **Allow** → the tool executes as-is.
- **Deny** → the handler returns `EVENT_HANDLER_ABORT`, the host blocks the tool, and the model sees an error result (for example `extension rpi-permission-gate blocked tool bash`).
- **No UI / dialog failure / timeout** → blocked by default (fail closed).
- Before enabling in an RPC integration, confirm that the client can display and answer confirmation dialogs; only an interactive TUI or a `--mode rpc` UI bridge (such as `rpi-acp` mapping to `session/request_permission`) can provide an answer.
- Only `bash`, `write`, and `edit` are gated; the policy is intentionally simple and does not parse command arguments.
- "Remember choice" or project-level allowlists are not yet supported; each tool call requires one confirmation (parallel batches are not merged).
- For persistent rules, use [rpi-permissions](/en/extensions/packages/rpi-permissions) (requires the host to hook into enforcement).

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-permission-gate)
- [rpi-acp (maps confirmations to ACP permission requests)](/en/extensions/packages/rpi-acp)
- [rpi-permissions (rule storage)](/en/extensions/packages/rpi-permissions)
- [rpi-permission-gate README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permission-gate/README.md)
- [rpi-permission-gate source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate)
- [crates.io: rpi-permission-gate](https://crates.io/crates/rpi-permission-gate)
- [GitHub Release: rpi-permission-gate-v0.1.8](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permission-gate-v0.1.8)
- [Extension Catalog](/en/extensions/catalog)

