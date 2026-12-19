# `rpi-a2a` — A2A 1.0 Task Service

`rpi-a2a` serves text tasks over A2A 1.0 JSON-RPC: the standalone `rpi-a2a` executable and the native `rpi --a2a` extension share a loopback listener and an in-memory task backend. Each task starts a native RPC child session with an isolated temporary directory and a precise resource selection (no tools, no skills, no extensions).

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-a2a` (A2A 1.0 Task Service) |
| Category | Models, Messaging & Platform Integrations |
| Official catalog version | `0.1.5` |
| Latest version on crates.io | `0.1.5` |
| Source | [packages/rpi-a2a](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-a2a/README.md) · [crates.io](https://crates.io/crates/rpi-a2a) |
| Install (recommended) | `rpi install rpi-a2a` |
| Install (official repo / specific version) | `rpi install rpi-a2a --github pi-rust/rpi-extension --version 0.1.5` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 25 |
| crates.io downloads (last 90 days) | 25 |
| GitHub Release platform archive downloads | 19 (`rpi-a2a-v0.1.5`, 6 platform archives; manifest `rpi-extension.json` downloads 17) |
| Release date | 2026-12-13 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Startup and Configuration

```sh
rpi install rpi-a2a --github pi-rust/rpi-extension
export RPI_A2A_TOKEN=<private-bearer-token>
export RPI_A2A_PROVIDER=anthropic
export RPI_A2A_MODEL=claude-sonnet-4-5
rpi --a2a
```

Building from source and loading locally (macOS example):

```sh
cargo build --locked -p rpi-a2a
rpi --extension "$PWD/target/debug/librpi_a2a.dylib" --a2a
```

On Linux the library is `librpi_a2a.so`, and on Windows it is `rpi_a2a.dll`; the standalone executable is `target/debug/rpi-a2a` and reads the same environment variables. `--help` lists overrides, including the path to the native rpi executable.

| Environment variable | Default / Description |
| --- | --- |
| `RPI_A2A_TOKEN` | Private bearer token; holders share the same task scope of the service |
| `RPI_A2A_PROVIDER`, `RPI_A2A_MODEL` | Exact Provider and model ID |
| `RPI_A2A_LISTEN` | Defaults to `127.0.0.1:17841` |
| `RPI_A2A_ORIGIN` | Public HTTPS origin (set when placed behind a reverse proxy) |
| `RPI_A2A_NAME` | Name on the public Agent Card |

`--a2a` must run on its own and cannot be combined with `--acp`, `--http`, `--mcp`, `--node`, `--server`, `--web`, `--webserver`, or `--webui`. The plugin claims the host lifecycle via `StdioLifecycle` and launches the same rpi executable that loaded it.

## Sending Tasks and Protocol

The Agent Card lives at `/.well-known/agent-card.json`, and the JSON-RPC endpoint is `/a2a`. Example of an asynchronous submission:

```sh
curl -fsS http://127.0.0.1:17841/a2a \
  -H "Authorization: Bearer $RPI_A2A_TOKEN" \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"Explain what a task lease does."}]},"configuration":{"returnImmediately":true}}}'
```

- `GetTask` uses the task `id` to return the current state and text artifacts. When `returnImmediately` is omitted, submission waits up to 120 seconds for the task to settle; after the wait times out, resubmit with the same `messageId` and text in `returnImmediately` mode to recover the task ID.
- `CancelTask` returns the canceled state after native cleanup.
- The backend admits at most **4 workers**, returning a busy error when all are occupied; each worker has **90 seconds** of native runtime after startup. Shutting down the service stops admission, cancels active workers, and waits for cleanup; an HTTP disconnect does not stop admitted tasks.
- At most **256 task records** are retained; when full, the oldest settled records and their message-ID associations expire. Retrying a retained `messageId` with identical text returns the original task; different text returns a conflict. A restart clears all records.
- The shared router supports one text message per task; see the `rpi-a2a-core` README for supported JSON-RPC operations.
- **Security**: By default it listens only on loopback; for remote calls, place it behind an HTTPS reverse proxy and set `RPI_A2A_ORIGIN`. All callers holding the same bearer share the task scope; do not expose the token. Each task runs under a precise resource selection with no tools, skills, or extensions, but it is still a process with the service account's permissions.
- Verification: `cargo test --locked -p rpi-a2a-core -p rpi-a2a -p rpi-mess`, and the native harness `packages/rpi-a2a/tests/native.py --plugin target/debug/librpi_a2a.dylib`.

## Related Links

- [Models, Messaging, and Platform Integrations guide](/en/extensions/guides/integrations#rpi-a2a)
- [rpi-mess (expose room agents via A2A)](/en/extensions/packages/rpi-mess)
- [rpi-a2a README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-a2a/README.md)
- [rpi-a2a source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a)
- [crates.io: rpi-a2a](https://crates.io/crates/rpi-a2a)
- [GitHub Release: rpi-a2a-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-a2a-v0.1.5)
- [Extension catalog](/en/extensions/catalog)

