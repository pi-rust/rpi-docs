# `rpi-mcp-server` — MCP Server

`rpi-mcp-server` exposes the native rpi Agent as an MCP server: the recommended entry point is the `rpi-mcp-bridge` executable (stdio or Streamable HTTP), or the `rpi --mcp` extension entry point. It accepts tool calls from MCP clients and reads session resources, delegating session lifecycle, settlement, and cleanup to `rpi-extcore`.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-mcp-server` (MCP server) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.1.11` |
| Latest crates.io version | `0.1.11` |
| Source | [packages/rpi-mcp-server](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-server/README.md) · [crates.io](https://crates.io/crates/rpi-mcp-server) |
| Install (recommended) | `rpi install rpi-mcp-server` |
| Install (official repo / specific version) | `rpi install rpi-mcp-server --github pi-rust/rpi-extension --version 0.1.11` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 59 |
| crates.io downloads in the last 90 days | 59 |
| GitHub Release platform archive downloads | 23 (`rpi-mcp-server-v0.1.11`, 6 platform archives; manifest `rpi-extension.json` downloads: 23) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Transport and Launch

| Transport | How to start | Specification | Use case |
| --- | --- | --- | --- |
| stdio | `rpi-mcp-bridge` (recommended) or `rpi --mcp` | MCP | Local clients that can spawn commands |
| Streamable HTTP | `rpi-mcp-bridge --http 127.0.0.1:8080` → `POST /mcp` | MCP | Containers, remote clients, or one service shared by multiple clients |
| WebSocket | `GET /mcp/ws` on the `--http` listener | Private, not an MCP transport | Custom bidirectional clients |

```sh
rpi install rpi-mcp-server
rpi --mcp                                         # Native extension entry point (stdio)
rpi-mcp-bridge --cwd /path/to/workspace           # Recommended stdio entry point
rpi-mcp-bridge --http 127.0.0.1:8080 --cwd /path/to/workspace
```

- `rpi-mcp-bridge` owns its own stdin/stdout, works with standard `rpi`, and does not conflict with `--acp`, `--http`, or `--webserver`.
- `rpi --mcp` must run on its own; combining it with `--acp`, `--http`, `--server`, `--web`, `--webserver`, or `--webui` is rejected.
- Bridge options: `--cwd`, `--model`, `--provider`, `--session-dir`, `--resume`, `--bypass`, plus HTTP options `--http`, `--token`, `--allow-origin`, and `--max-sessions`. The native host resolves the `rpi` binary from `RPI_BIN`, the same directory, or `PATH`.
- Release archives are named `rpi-mcp-<platform>.tar.gz` and contain `rpi-mcp-bridge` and the README at the root; you can also run `task pack-mcp` to build one locally.

## Client Configuration and Interfaces

```json
{
  "mcpServers": {
    "rpi": {
      "command": "/absolute/path/to/rpi-mcp-bridge",
      "args": ["--cwd", "/absolute/path/to/workspace"]
    }
  }
}
```

**Tools (8)**: `rpi_prompt`, `rpi_state`, `rpi_available_models`, `rpi_thinking_levels`, `rpi_set_model`, `rpi_set_thinking_level`, `rpi_compact`, `rpi_abort`.

**Resources (read-only)**: `rpi://session/transcript` (Markdown) and `rpi://session/state` (JSON), supporting `resources/subscribe` and sending `notifications/resources/updated` when a run settles.

**Streamable HTTP endpoints**:

| Endpoint | Behavior |
| --- | --- |
| `POST /mcp` | JSON-RPC frames. A request gets one JSON response; when the client sends `Accept: text/event-stream` and the body calls `rpi_prompt`, an SSE stream is returned. Notifications/responses alone return `202`. Stream events use `id: <stream>:<seq>` and can be resumed with `Last-Event-ID` |
| `GET /mcp` | Single-session standalone SSE stream; requires `Mcp-Session-Id` (400 if missing, 404 if unknown); without a cursor it carries session resource updates, and with `Last-Event-ID` it resumes the original stream |
| `DELETE /mcp` | Terminates the session (204), after which requests return 404; pending JSON requests return 503, and streams with unanswered requests receive a termination error |
| `OPTIONS /mcp` | Browser preflight: allowed origins get 204 with CORS headers, otherwise 403 |
| `GET /mcp/ws` | Private WebSocket upgrade; the first frame is `{"jsonrpc":"2.0","method":"rpi/session","params":{"sessionId":"<session ID>"}}`, and `?session=<id>` can be used to reconnect |

- `initialize` without `Mcp-Session-Id` creates a session and returns the id in a response header; every subsequent request must include it; unknown/deleted sessions return 404; initializing an already open session again returns 400.
- The session limit is controlled by `--max-sessions` (default 8; `initialize` returns 429 when exceeded), and sessions retire after 15 minutes of inactivity; `Ctrl+C`/`SIGTERM` stops the listener, closes all session child processes, and exits 0.
- Each SSE stream retains at most 512 events and 8 MiB of encoded JSON, and each session retains at most 16 POST streams; exceeding a limit creates a gap, and expired cursors return 404.

## Security, Limits, and Troubleshooting

- **Prompts run with workspace privileges**: tools can edit files, execute commands, and access the network; the MCP client's approval UI will not automatically protect you—the Agent runs inside rpi. Use `--bypass` only when you accept unattended execution.
- Native permission dialogs are converted to MCP `elicitation/create` when the client declares the `elicitation` capability; otherwise (or if the client ignores or cannot answer them), they count as denials recorded in `deniedApprovals` in the result, and the run still settles.
- **Authentication**: stdio requires no authentication (being able to spawn the bridge is trusted). HTTP binds to loopback by default; **non-loopback bindings must provide `--token`**, after which every request needs `Authorization: Bearer <token>`; `Origin`/`Host` checks cover loopback and the `--allow-origin` list. There is no TLS or OAuth, so put it behind a trusted proxy or keep it on loopback.
- **Limits**: 16 MiB per frame/request body/WebSocket message; 16 concurrent `tools/call`; 8 HTTP sessions by default; 16 retained streams per session; 512 retained SSE events per stream; 256 KiB of model-visible text per result; 600 seconds per request; HTTP sessions can retire after 15 minutes of inactivity (swept every minute).
- Unimplemented features are as documented in the package README's "Not implemented" section; this extension is the opposite direction of `rpi-mcp-adapter` and is unrelated to `rpi-server` (rpi's own JSON-RPC).

| Symptom | Cause and resolution |
| --- | --- |
| `404 unknown or expired MCP session` | The session was deleted, retired for inactivity, or the service restarted; run `initialize` again |
| SSE stream ends after reconnect | Resume with `Last-Event-ID`; a stream with expired events returns 404—read resources again and open a new GET |
| `429 too many MCP sessions` | Reached `--max-sessions`; use `DELETE /mcp` or raise the limit |
| `-32603 another tool call is already driving the agent` | Only one prompt can run per session at a time; wait or use `rpi_abort` |
| `deniedApprovals` | The client did not declare elicitation, denied, did not answer, or the dialog could not be answered |
| Prompt never settles | In that environment the native child process may stall after `message_start`; first check directly with `rpi --mode rpc` |

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-mcp-server)
- [rpi-mcp-adapter (use MCP servers)](/en/extensions/packages/rpi-mcp-adapter)
- [MCP server integration guide](https://github.com/pi-rust/rpi-extension/blob/main/docs/mcp-server.md)
- [rpi-mcp-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-server/README.md)
- [rpi-mcp-server source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server)
- [crates.io: rpi-mcp-server](https://crates.io/crates/rpi-mcp-server)
- [GitHub Release: rpi-mcp-server-v0.1.11](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-server-v0.1.11)
- [Extension catalog](/en/extensions/catalog)

