# `rpi-server` — Native RPC Server

`rpi-server` provides native rpi RPC sessions and live event subscriptions via a JSON-RPC 2.0 listener; the same set of methods can run over TCP (newline-delimited JSON), WebSocket, and WebSocket over TLS (WSS). Both the `rpi --server` flag and the `rpc_server` tool can start the listener.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-server` (Native RPC Server) |
| Category | Terminal, UI & Service Entry Points |
| Official catalog version | `0.3.15` |
| Latest crates.io version | `0.3.15` |
| Source | [packages/rpi-server](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md) · [crates.io](https://crates.io/crates/rpi-server) |
| Installation (recommended) | `rpi install rpi-server` |
| Installation (official repo / specific version) | `rpi install rpi-server --github pi-rust/rpi-extension --version 0.3.15` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 373 |
| crates.io downloads (last 90 days) | 332 |
| GitHub Release platform archive downloads | 14 (`rpi-server-v0.3.15`, 6 platform archives; manifest `rpi-extension.json` downloads 19) |
| Release published | 2026-12-13 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Starting and Parameters

```sh
rpi install rpi-server --github pi-rust/rpi-extension
rpi --server
rpi --server --server-ws --port 9800
rpi --server --server-ws --port 9800 \
  --server-tls-cert cert.pem --server-tls-key key.pem
```

- The default TCP address is `127.0.0.1:9800`.
- WSS can add `--server-tls-cert` and `--server-tls-key`; using `--server-tls-client-ca` requires a client certificate on every handshake.
- WSS clients verify the server against system trust roots; the listener can use a replaced certificate for new connections and retains the last valid configuration if reloading fails.
- Within an rpi session, call the `rpc_server` tool to start a listener, for example `{"action":"start","transport":"ws","port":9800}`; save the returned `id` for use with `rpc_client` and `rpc_server` status/stop.
- The listener token controls sessions; do not expose the token or status output. TCP and plaintext WebSocket do not encrypt traffic.

## JSON-RPC Methods

| Method | Parameters | Behavior |
| --- | --- | --- |
| `start_session` | Launch settings (or an empty object) | Start a native child session and return a live `sessionId` |
| `send` | `sessionId`, `command` | Write a native RPC command to the child session |
| `subscribe` | `sessionId` | Subscribe to future events |
| `unsubscribe` | `subscriptionId` | Release the subscription |
| `list_sessions` | — | Return the listener's current child session handles |
| `stop_session` | `sessionId` | Stop and reap the child session |
| `server_status` | — | Return listener status (including the token) |
| `ping` | — | Check the current connection's JSON-RPC handler |

- A `send` acknowledgement only means the command was forwarded; progress and completion arrive through the event stream. To receive a live stream, `subscribe` before sending the command.
- Even when the `rpc_client` tool call itself succeeds, inspect nested JSON-RPC errors.
- When done, stop the sessions and listeners you own; the listener supports reconnection behavior and compact native deltas (`compact-deltas` is the default message update mode, and `snapshot` can temporarily fall back).
- For full protocol details, see the [remote mode documentation](/en/rpi/remote).

## Tools: rpc_server and rpc_client

The extension provides two model tools for sessions:

- `rpc_server`: actions such as `start`, `status`, and `stop`; starts and manages listeners by transport (`tcp`, `ws`, `wss`).
- `rpc_client`: connects to a listener, creates or controls child sessions, sends prompts, subscribes to events, and reads results.

Tool registration uses the session identity and invocation context injected by the host; the listener token is sensitive information and should not be written to public logs or shared session records. For details on tool parameters and security boundaries, see the Chinese-language official README.

## Security and Limitations

- Token authentication protects session control; `server_status` returns the token, so limit its output.
- Plaintext TCP/WS is suitable only for loopback or trusted networks; use WSS, TLS client certificates, or additional network access controls across machines or on public networks.
- Sessions and child processes run on the server; clients do not load local providers, tools, or session files.
- This extension serves rpi's own JSON-RPC clients; it differs in purpose from `rpi-http` (HTTP/SSE API) and `rpi-mcp-server` (MCP protocol).
- Test entry point: `cargo test --locked -p rpi-server registered_schemas`.

## Related Links

- [rpi remote mode](/en/rpi/remote)
- [UI and services guide](/en/extensions/guides/frontends#rpi-server)
- [rpi-tui (can connect to rpi-server)](/en/extensions/packages/rpi-tui)
- [rpi-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md)
- [rpi-server source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server)
- [crates.io: rpi-server](https://crates.io/crates/rpi-server)
- [GitHub Release: rpi-server-v0.3.15](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)
- [Extension Catalog](/en/extensions/catalog)

