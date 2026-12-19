# `rpi-office` — Office Document Operations

`rpi-office` uses the pi-for-office task pane add-in and a local loopback WebSocket bridge (protocol v3) to let rpi read and edit currently open Excel, Word, and PowerPoint documents. The extension includes an Office.js operations capability catalog; the add-in must be installed or sideloaded separately.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-office` (Office document operations) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.1.4` |
| Latest crates.io version | `0.1.4` |
| Source | [packages/rpi-office](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-office/README.md) · [crates.io](https://crates.io/crates/rpi-office) |
| Install (recommended) | `rpi install rpi-office` |
| Install (official repo / specific version) | `rpi install rpi-office --github pi-rust/rpi-extension --version 0.1.4` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 28 |
| crates.io downloads in the last 90 days | 28 |
| GitHub Release platform archive downloads | 32 (`rpi-office-v0.1.4`, 6 platform archives; manifest `rpi-extension.json` downloads: 42) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Installation and Connection

```sh
rpi install rpi-office
```

1. Install or sideload the [pi-for-office](https://github.com/dieuluucanh/pi-for-office) add-in separately.
2. Restart rpi and run `/office connect` in an interactive session (default port 38617).
3. In the Office task pane, open **Settings → Connections → Local Pi agent** and enter that port.
4. Use `curl http://127.0.0.1:38617/health` to check the listener and connected panes.

| Command | Purpose |
| --- | --- |
| `/office`, `/office status` | View status, port, and connected documents |
| `/office connect [port]` | Start the bridge |
| `/office close` | Stop the bridge and disconnect the add-in |
| `/office restart [port]` | Restart, possibly on a different port |
| `/office help` | List commands |
| `/office-tools` | View registered tools and whether they are enabled |

| Option | CLI | Environment variable | Default |
| --- | --- | --- | --- |
| Port | `--office-bridge-port <port>` | `RPI_OFFICE_BRIDGE_PORT` | 38617 |
| Autostart | `--office-bridge-autostart` | `RPI_OFFICE_BRIDGE_AUTOSTART` | Off |
| Additional `/health` origins | — | `RPI_OFFICE_BRIDGE_ALLOWED_ORIGINS` | Upstream development and hosted add-in origins |

CLI values take precedence over environment values; the environment also accepts the upstream `PI_OFFICE_BRIDGE_*` spellings, with `RPI_*` taking precedence; additional origins can be separated by commas or whitespace. Both `SessionStart` and `AgentStart` can trigger the same initialization.

## Tools and Document Routing

The catalog registers **32 operations + `office_list_documents`**; the discovery tool returns the document ID, name, Office app, focus, and window count. The bridge enables operation tools based on the connected pane's capabilities; panes using legacy capability paths are limited to the v1 operation set.

| App | Operations |
| --- | --- |
| Excel | `get_overview`, `read_range`, `write_cells`, `fill_formula`, `search_workbook`, `modify_structure`, `format_cells`, `conditional_format`, `charts`, `trace_dependencies`, `explain_formula`, `view_settings`, `comments`, `workbook_history`, `get_capabilities` |
| Word | `get_overview`, `get_capabilities`, `read_document`, `insert_text`, `replace_text`, `format_range`, `insert_blocks`, `insert_table`, `insert_page_break`, `insert_image`, `insert_hyperlink` |
| PowerPoint | `get_overview`, `read_slide`, `add_slide`, `add_text_box`, `format_slide`, `get_capabilities` |

- Pass `document` to select the target: document ID, unique name, or `"active"`; when not explicitly specified, the focused or only matching document is used, and ambiguity returns a candidate list.
- Hosts with editor completion support can mention documents with `#` (a unique name inserts `#<name>`, while duplicate names use `#<id>`), and command completion provides `/office` subcommands.
- Example:

```json
{"document":"Book1.xlsx","range":"A1:B2"}
```

- The bridge streams assistant text and tool activity initiated by the pane back to the original pane; hosts supporting the Abort action can stop the associated run from the pane's Stop button and clear pending replies.

## Bridge Boundaries and Security

- The listener binds to `127.0.0.1` and accepts unauthenticated local WebSocket connections; the CORS allowlist applies to browsers reading `/health`.
- Panes can narrow supported operations via `hello.ops`; tool schemas come from the server-side catalog; the bridge only accepts results returned by the same pane connection that received the call.
- Call timeout is **120 seconds**; disconnecting the target pane fails pending calls; tool result text is truncated after **50,000 characters**, and `details` over **1,000,000 bytes** are replaced.
- The workspace pins `rpi-plugin-sdk` 0.31.0; prompt guidance, completion, and reload cleanup use optional host slots; in lifecycle-aware hosts, each registration owns its own bridge and worker thread, and closing a session stops the bridge and joins the worker thread after it finishes.
- The unauthenticated local WebSocket is suitable only for trusted local environments; do not open additional origins on untrusted machines.
- Verification: `cargo test -p rpi-office`, `cargo clippy -p rpi-office --all-targets --no-deps -- -D warnings`, `cargo fmt --check -p rpi-office`.

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-office)
- [pi-for-office add-in](https://github.com/dieuluucanh/pi-for-office)
- [rpi-office README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-office/README.md)
- [rpi-office source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office)
- [crates.io: rpi-office](https://crates.io/crates/rpi-office)
- [GitHub Release: rpi-office-v0.1.4](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-office-v0.1.4)
- [Extension catalog](/en/extensions/catalog)

