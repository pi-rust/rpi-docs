# `rpi-mcp-adapter` — MCP Client Adapter

`rpi-mcp-adapter` lets rpi consume MCP (Model Context Protocol) servers: over persistent stdio or Streamable HTTP connections, it turns remote tools, resources, and updates into model-callable tools. The shared connection runtime is provided by `rpi-mcp-core`, which handles connections, resource subscriptions, bounded queues, cancellation, and process-tree cleanup.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-mcp-adapter` (MCP client adapter) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.2.17` |
| Latest crates.io version | `0.2.17` |
| Source | [packages/rpi-mcp-adapter](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-adapter/README.md) · [crates.io](https://crates.io/crates/rpi-mcp-adapter) |
| Install (recommended) | `rpi install rpi-mcp-adapter` |
| Install (official repo / specific version) | `rpi install rpi-mcp-adapter --github pi-rust/rpi-extension --version 0.2.17` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 377 |
| crates.io downloads in the last 90 days | 358 |
| GitHub Release platform archive downloads | 88 (`rpi-mcp-adapter-v0.2.17`, 6 platform archives; manifest `rpi-extension.json` downloads: 151) |
| Release published | 2026-12-07 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Five Tools

| Tool | Purpose | Main parameters |
| --- | --- | --- |
| `mcp_list` | List configured servers, probe status, discover tools, or get tool signatures | `{}` probes configured servers; `server`/`url` discovers tools; `probe:false` reads only configuration; `tools:["tool name"]` and `detail:"full"` get signatures; `action:"close"` closes connections |
| `mcp_call` | Call a known tool, preserving text, image, and structured results | `server` or `url`, `tool`, `arguments` (default `{}`), `timeoutSeconds` |
| `mcp_forget` | Expire catalog cache by server, URL, or tool name | `server`, `url`, or `tool`; a tool name alone matches all targets |
| `mcp_resource` | List, read, subscribe to, or unsubscribe from server resources | `server` or `url` (required), `action` (default `list`), `uri` (read/subscribe/unsubscribe) |
| `mcp_request` | Send a raw HTTP JSON-RPC request for compatibility/diagnostics | `url`, `method`, `params` (default `{}`), `id` (default 1), `timeoutSeconds` (default 60); does not manage initialization |

- For target parameters, `url` is mutually exclusive with `configPath` and `server`; configured targets may include an optional `configPath`.
- `timeoutSeconds` is an integer from 1–300; target operations default to the server's `timeout` (60 seconds by default) or 60 seconds for direct URLs. Each server can configure `startupTimeout` (15 seconds by default, capped by the effective request timeout).
- Full-page probing has a separate 15-second budget by default (including best-effort HTTP session cleanup).
- `tool` and raw `method` must be non-empty and at most 200 UTF-8 bytes; `arguments` must be a JSON object. Tool catalogs are cached for at most 30 seconds and refreshed on a cache miss or catalog change notification.
- Resource reads are flattened to text, blobs are replaced with a base64 size note, and output is truncated to **20,000 UTF-8 bytes** plus `\n[truncated]` (not a binary download).

## Configuration Files and Lookup Order

```json
{
  "mcpServers": {
    "playwright": {
      "command": "node",
      "args": ["server.js", "--extension"],
      "timeout": 60
    },
    "remote": {
      "url": "http://localhost:8931/mcp",
      "headers": {}
    }
  }
}
```

When `configPath` is not specified, resolution follows this order:

1. `RPI_MCP_CONFIG` (relative paths resolve against the host workspace).
2. `mcp.configPath` in the agent `settings.json` (relative paths resolve against that file's directory).
3. `<workspace>/.rpi/mcp.json` when the host has authorized project resources, otherwise fall back to `RPI_CODING_AGENT_DIR/mcp.json` or `~/.rpi/agent/mcp.json`.

- An explicit `configPath` takes precedence, with relative paths resolving against the host workspace.
- stdio servers start in that workspace by default unless `cwd` is configured; a relative `cwd` resolves against the config file's directory.
- Server configuration supports `toolPolicy` read/write restrictions:

```json
{
  "mcpServers": {
    "dbx": {
      "command": "dbx-mcp",
      "toolPolicy": {
        "readOnly": ["dbx_list_*", "dbx_describe_*"],
        "deny": ["dbx_execute_*"],
        "preset": "database"
      }
    }
  }
}
```

`readOnly` is an optional allowlist (names or globs), and `deny` takes precedence; the `database` preset also denies `*_execute_*`, `*_open_table`, and `*_rollback_*`; `"preset":"off"` turns off the preset for trusted configurations. The policy is checked before connecting and applies only to the selected server configuration; direct URLs and raw requests are not subject to the policy. WorkrPi's "Settings → Integrations → Tools & MCP → MCP Servers" writes the configuration to `~/.rpi/agent/mcp.json`.

## Resource Subscriptions, Lifecycle, and Security

- When a subscribed server pushes `notifications/resources/updated`, the adapter reads the resource and displays it as a message at the next turn boundary (`TurnEnd`), never inserting it in the middle of a tool batch, so assistant tool calls stay adjacent to toolResults.
- Updates are queued per **session scope** and injected only into the session served by the current host; switching sessions discards remaining updates. Closing a connection or unsubscribing discards updates already queued in that subscription's lifetime, preventing stale reads from arriving late; resubscribing starts a new lifetime.
- Unsubscribing always stops local delivery; if the server refuses to unsubscribe, the adapter closes that transport so a later resubscription can start cleanly.
- If the host rejects an update message, the adapter retries at subsequent turn boundaries until the same session and subscription lifetime are no longer valid.
- **Trust and side effects**: use only trusted configurations and endpoints. stdio commands run with the local environment/cwd; HTTP targets can receive secrets from configured headers. Loopback/private-network hosts are allowed but are not sandboxed; URLs must be HTTP(S) with a host and must not contain embedded credentials; direct URLs and raw requests cannot supply configured authentication headers.
- Discovery and resource operations may start processes and initialize connections; remote tools and raw methods may modify state. Timeout/cancellation is not proof that side effects did not occur; calls are not automatically replayed, so do not blindly retry writes with uncertain outcomes.
- Verification: `cargo test -p rpi-mcp-adapter` and `cargo test --locked -p rpi-mcp-adapter registered_schemas`.

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-mcp-adapter)
- [WorkrPi MCP server settings](/en/workrpi/desktop/resources#installing-companion-extensions-from-feature-pages)
- [rpi-mcp-server (reverse direction: expose rpi as an MCP server)](/en/extensions/packages/rpi-mcp-server)
- [rpi-mcp-adapter README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-adapter/README.md)
- [rpi-mcp-adapter source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter)
- [crates.io: rpi-mcp-adapter](https://crates.io/crates/rpi-mcp-adapter)
- [GitHub Release: rpi-mcp-adapter-v0.2.17](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-adapter-v0.2.17)
- [Extension catalog](/en/extensions/catalog)

