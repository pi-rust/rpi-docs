# `rpi-http` — HTTP/SSE API Service

`rpi-http` exposes the shared runtime as an HTTP/SSE API (with no frontend). The extension entry point `rpi --http` and the standalone executable `rpi-http-service` share `rpi-httpcore`'s configuration, routing, cookie authentication, and Host/Origin checks.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-http` (HTTP/SSE API service) |
| Category | Terminal, UI, and service entry points |
| Official catalog version | `0.2.16` |
| Latest crates.io version | `0.2.16` |
| Source | [packages/rpi-http](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-http/README.md) · [crates.io](https://crates.io/crates/rpi-http) |
| Install (recommended) | `rpi install rpi-http` |
| Install (official repo / specific version) | `rpi install rpi-http --github pi-rust/rpi-extension --version 0.2.16` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 753 |
| crates.io downloads in the last 90 days | 753 |
| GitHub Release platform archive downloads | 19 (`rpi-http-v0.2.16`, 6 platform archives; manifest `rpi-extension.json` downloads: 16) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Launch and Configuration

```sh
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
rpi --http=/path/to/http.json --port 3031
rpi --http=help

# Standalone executable
rpi-http-service --project /path/to/project --rpi-bin /path/to/rpi --port 3030
```

- The service exposes `/api/v1` and an SSE event stream.
- Access authentication uses `RPI_HTTP_PASSWORD`; allowed hosts use `RPI_HTTP_ALLOWED_HOSTS`. Legacy `RPI_WEB_*` variables act as fallbacks.
- `--http=CONFIG` loads the specified JSON config file: relative paths resolve against that file, and the plugin's `--bind` and `--port` act as listen overrides.
- With `--port 0`, obtain the actual port from the address printed after binding.
- Each process can select only one service mode: `--http` is mutually exclusive with `--webserver`, `--web`, `--server`, `--webui`, `--acp`, and `--mcp`.

## Interfaces and Session Boundaries

- The HTTP service owns its own active session registry and native child sessions; the plugin-loaded Agent session is independent of those child sessions (each has its own runs, conversations, and events).
- Clients that need to share active sessions should point to the same service instance and keep a single writer per registry file.
- Configuration files can control the project, session directory, and listen parameters; see the standalone service documentation for `rpi-httpcore` for detailed options.
- The extension declares `{"ownsStdio":true}`; `SessionStart` starts the service in a dedicated runtime, `SessionShutdown` sends a stop and joins the worker thread, and `StdioLifecycle` reports the exit code; the native child host defaults to the current `rpi` executable.

## Security and Operations

- Authentication uses shared cookies and Host/Origin checks; for public deployments, put the service behind an HTTPS reverse proxy and restrict source networks.
- Do not write passwords or tokens into config file examples or public logs.
- Verification: `cargo test -p rpi-http -p rpi-httpcore --lib`; for a real-host smoke test, set `RPI_NATIVE_BIN` and `RPI_HTTP_EXTENSION`, then run `node packages/rpi-http/tests/native-smoke.cjs` (uses an isolated configuration and makes no model calls).
- No frontend static assets are used; for a browser interface, use [rpi-web](/en/extensions/packages/rpi-web).

## Related Links

- [UI and service guide](/en/extensions/guides/frontends#rpi-http)
- [rpi-web browser workspace](/en/extensions/packages/rpi-web)
- [rpi-server native RPC service](/en/extensions/packages/rpi-server)
- [rpi-http README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-http/README.md)
- [rpi-http source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http)
- [crates.io: rpi-http](https://crates.io/crates/rpi-http)
- [GitHub Release: rpi-http-v0.2.16](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-http-v0.2.16)
- [Extension catalog](/en/extensions/catalog)

