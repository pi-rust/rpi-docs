# `rpi-node` — Node Discovery and Local Service Supervision

`rpi-node` provides node lifecycle and discovery capabilities: start discovery mode via `rpi --node`, browse LAN nodes, establish a local loopback SOCKS5 proxy for a specified remote, and supervise local node service processes. WorkrPi's desktop collaboration and remote access rely on it.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-node` (node discovery and local service supervision) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.1.7` |
| Latest crates.io version | `0.1.7` |
| Source | [packages/rpi-node](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-node/README.md) · [crates.io](https://crates.io/crates/rpi-node) |
| Install (recommended) | `rpi install rpi-node` |
| Install (official repo / specific version) | `rpi install rpi-node --github pi-rust/rpi-extension --version 0.1.7` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 403 |
| crates.io downloads in the last 90 days | 403 |
| GitHub Release platform archive downloads | 36 (`rpi-node-v0.1.7`, 6 platform archives; manifest `rpi-extension.json` downloads: 57) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Command-Line Modes

```sh
rpi --node
rpi --node=discovery
rpi --node=help
```

| Mode | Purpose |
| --- | --- |
| `--node=discovery` (or `--node`) | Outputs one validated `node_ready` JSONL frame over stdio and runs until stdin closes or the host stops it; in a terminal, stop with Ctrl+C, and diagnostics go to stderr. The manifest declares stdio discovery and an empty capability list; each launch generates a new owner epoch and reuses the node ID in `~/.rpi/agent/node/identity.json` (must be a regular JSON file ≤4 KiB; `RPI_CODING_AGENT_DIR` can change the directory) |
| `--node=browse` | One-shot browse of `_rpi-node._tcp.local.`, outputting a `node_browse` JSONL frame containing `protocol`, `version`, and `observations`. Clients verify the advertised identity before sign-in |
| `--node=connect` | Reads the target from `RPI_NODE_CONNECT_HOST` and `RPI_NODE_CONNECT_PORT`; sends a random 64-character hexadecimal password plus newline to stdin and keeps stdin open. Outputs a `node_connect` frame reporting the local IPv4 loopback SOCKS5 port, protocol, and version. Uses remote DNS (username `work` and the supplied password); connects only to the specified host/port, and closing stdin releases the listener and connection |
| `--node=service` | Desktop launchers specify the absolute path of a trusted service executable via `RPI_NODE_SERVICE_EXECUTABLE`; stdin receives a 64-character hexadecimal control token and keeps the pipe open. `rpi-node` launches the executable with `--rpi-node-service` and passes the token over a private stdin pipe; waits up to 5 seconds for the startup token and up to 25 seconds for the ready frame. Forwards identity, bindings, and capabilities; on launcher EOF or host shutdown, closes the service's stdin and waits up to 11 seconds before terminating and reaping the process |

- Other service modes (`--http`, `--mcp`, `--acp`) require a separate process because node mode owns stdio.
- Installation: `rpi install rpi-node --github pi-rust/rpi-extension`; local builds can be loaded with `rpi --extension <library> --node`.
- Failure semantics: startup without a valid ready frame or an unexpected service exit returns a non-zero status; services should write diagnostics to stderr and release listeners, state, and child processes when stdin closes.

## Rust API and Embedding

- To embed a node, implement `NodeExtension` and `NodeInstance` to provide domain behavior; each node starts one `NodeHost` (`start` or `start_with_adapters`), letting protocol adapters share the same instance and owner epoch.
- Startup validates identity and manifest; shutdown cleans up sessions and child processes.
- Related internal crates: `rpi-node-core` (protocol-neutral identity, discovery, and capability contracts), `rpi-node-discovery` (resolves authenticated external endpoints by binding ID).
- WorkrPi uses `--node=service` mode to expose the existing workspace and shared control on a private loopback interface; see [WorkrPi Collaboration](/en/workrpi/desktop/collaboration) for cross-network routing and device isolation.
- Security: discovery only provides candidate addresses and does not transmit passwords or credentials; clients still need to verify node identity, protocol, and health before connecting. Do not write the 64-character control token to logs.

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-node)
- [WorkrPi node connection and QR scanning](/en/workrpi/desktop/collaboration)
- [rpi-node README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-node/README.md)
- [rpi-node source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node)
- [crates.io: rpi-node](https://crates.io/crates/rpi-node)
- [GitHub Release: rpi-node-v0.1.7](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-node-v0.1.7)
- [Extension catalog](/en/extensions/catalog)

