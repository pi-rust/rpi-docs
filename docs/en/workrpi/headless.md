# Headless Node and CLI

WorkrPi Desktop and `rpi-work serve` share the same local workspace implementation. The headless node runs in the foreground and is suitable for servers, development machines, or remote machines accessed through the desktop app, mobile app, or `rpi-work` CLI.

## Three ways to run

| Mode | Workspace and exit behavior |
| --- | --- |
| `task desktop` | Opens the desktop window and uses the local workspace by default. A normal exit cleans up tasks and child processes owned by that node. |
| `rpi-work serve` | Runs the headless node in the foreground. Stopping it cleans up the tasks and child processes it owns. |
| `rpi-work --connect <origin>` / `task desktop -- --connect <origin>` | Acts as a client connecting to an existing node. Closing the window does not stop the external node. |

::: warning Only one owner per data directory
If a headless node is already running, do not open another local desktop workspace using the same data directory. Use `--connect` to connect and authenticate separately. Different data directories can run independent nodes, but they do not sync automatically.
:::

## Starting a headless node

Download the `rpi-work-cli-*` archive for your platform from [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/releases/tag/v0.1.71). Verify it against the matching `.sha256`, extract it and add the directory containing `rpi-work` to `PATH`. Check with `rpi-work --help`.

Alternatively, build from the `rpi-work` repository root and use `target/debug/rpi-work` (`.exe` on Windows).

```sh
cargo build --locked -p work-cli --bin rpi-work
```

Prepare a sign-in password and the `rpi` host, then start:

```sh
export RPI_WORK_HTTP_PASSWORD='use-a-strong-password'
rpi-work serve

# Or run from source
cargo run --locked -p work-cli --bin rpi-work -- serve
```

- Headless mode requires an explicit non-empty password: `RPI_WORK_HTTP_PASSWORD` takes priority, with `RPI_HTTP_PASSWORD` supported when unset.
- Command-line passwords are not accepted, and no random password invisible to anyone is generated; a missing password causes startup to fail before creating the data directory.
- `RPI_WORK_RPI_BIN` specifies the execution host. When unset, it searches in this order: next to the executable, `PATH`, macOS Homebrew prefixes (`/opt/homebrew/bin`, `/usr/local/bin`), the WorkrPi auto-install directory, and the Cargo user directory. In headless mode, if it is not found, it only reports candidate paths and does not download automatically.
- `RPI_WORK_HOME` sets the root directory; `RPI_WORK_DATA_DIR` overrides the node's data directory. By default it shares `~/.rpi/workrpi/data/node` with the desktop app.
- `RPI_WORK_PROJECTS_ROOT` specifies the root directory (an absolute path) for browsing projects and creating new projects by default; when unset, `<data>/managed-projects` is used. An invalid value causes startup to fail.
- HTTP listens on `0.0.0.0:13031` by default. For local-only use, set `RPI_WORK_HTTP_BIND=127.0.0.1`. For public deployments, configure an HTTPS same-origin entry point.
- Headless mode does not automatically install systemd / launchd / Windows services, nor does it handle log rotation or start-on-boot; use an external process manager for those.

### Startup result

On success, startup prints one line of JSON to stdout:

```json
{"ready":true,"address":"http://127.0.0.1:13031/","nodeId":"persistent-node-id","sharingEnabled":true,"webHosted":false,"webEnabled":false,"webUrl":""}
```

- `address` is the origin actually bound; a wildcard address does not mean remote reachability.
- The output does not contain passwords, cookies, tickets, or user sessions.
- `ready` only indicates the host HTTP server is ready. If a preference disabling sharing was previously saved, `sharingEnabled` may still be `false`.
- Consumers must wait for a complete newline-terminated JSON line before treating the node as ready.

Startup errors (missing host, invalid path, data lock held) are reported as a single line of JSON with `kind` and `message`, optionally including `searched` and `canInstall`.

### Graceful shutdown

- `Ctrl+C` in the console; on Unix, `SIGTERM` is also supported.
- With `rpi-work serve --shutdown-stdin`, closing stdin or sending EOF from a supervising process triggers a graceful shutdown. Input is not treated as commands.
- By default, stdin EOF is ignored to avoid misinterpreting it as a shutdown request in environments such as systemd without interactive stdin.
- There is no remote HTTP shutdown interface.

The shutdown order is fixed: stop accepting HTTP and drain accepted requests → wait for child processes in the same workspace to exit → release the executor → release the data lock. It waits up to 10 seconds; if cleanup cannot be confirmed, it returns an error and keeps the lock until cleanup completes or the process exits. External service managers should allow enough time for shutdown and manage the process tree.

## Connecting to a node with the CLI

The CLI command in the release package is `rpi-work`. It connects to `http://127.0.0.1:13031/` by default.

```sh
export RPI_WORK_PASSWORD='use-a-strong-password'
rpi-work --help
rpi-work auth
rpi-work projects
rpi-work project-create "Demo" "/absolute/project/path"
rpi-work session-create PROJECT_ID
rpi-work session-rename SESSION_ID "New title"
rpi-work prompt SESSION_ID "Hello"
rpi-work state SESSION_ID
rpi-work history SESSION_ID
rpi-work watch SESSION_ID
rpi-work abort SESSION_ID
rpi-work dialog-reply SESSION_ID REQUEST_ID 'true'
```

### Connection parameters and password

- `--url` / `--node` override `RPI_WORK_URL`; only HTTP(S) origins without credentials, paths, queries, or fragments are accepted.
- When running `rpi-http` separately, you can connect to it with `--url http://127.0.0.1:13030/`; it is not merged with the local node.
- The password is provided through `RPI_WORK_PASSWORD` or `--password-stdin`. `--password-stdin` requires a single line of UTF-8, at most 4096 bytes including the newline, and must complete within 15 seconds.
- **Each command authenticates independently**: cookies are valid only in that process's memory and are not saved for the next command. `logout` also only logs out the current credentials.
- `--node https://node.example/ sessions` can connect to other addresses.

### Common commands

| Command | Purpose |
| --- | --- |
| `health`, `capabilities` | Query node health and capabilities |
| `projects`, `project-create` | View and create projects (does not initialize Git by default) |
| `folders [PATH]` | Browse node directories |
| `sessions`, `session-create`, `session-rename` | Manage sessions |
| `models SESSION_ID`, `tools SESSION_ID` | View models and tools available to the session |
| `prompt SESSION_ID "Hello"` | Send a message; returns an acceptance ACK, which does not mean the run has settled |
| `state`, `history`, `watch` | Read state and history, and subscribe to the event stream (JSONL) |
| `abort` | Stop the run |
| `dialog-reply SESSION_ID REQUEST_ID '<json>'` | Answer an approval or question |

Standard output is JSON (`watch` outputs JSONL); errors are written to stderr and return a non-zero status. Help, argument validation, and invalid commands are handled before connecting or starting an agent.

Authentication and single operations have a 15-second deadline. `watch` waits continuously; `Ctrl+C` only disconnects the subscription and does not abort the task. `prompt` only means the node has accepted the request; a write-operation timeout means the result is unknown—check the node state first and do not resend automatically.

## Explicit native diagnostics compatibility

Legacy commands that connect directly to RPC / ACP agents are retained only when a transport is explicitly set:

```sh
RPI_WORK_TRANSPORT=rpc rpi-work agent-info
RPI_WORK_TRANSPORT=rpc rpi-work state
RPI_WORK_TRANSPORT=acp rpi-work load-session SESSION_ID
```

In PowerShell, use `$env:RPI_WORK_TRANSPORT='rpc'`. Remove the variable when you no longer need direct diagnostics. Unknown transports are rejected outright and do not fall back to RPC.

## Plugin management commands

`rpi-work` also provides installation and management for desktop plugins, using the same registry as the desktop app:

Use `rpi-work search review` to confirm the review plugin is in the active index. Install it by short name.

```sh
rpi-work install review-workbench
rpi-work list
```

If the plugin is missing from the index, download its TAR from [plugin releases](https://github.com/pi-rust/rpi-plugins/releases), verify the SHA-256 and run `rpi-work install ./filename.tar` with the actual filename from the download directory. Use `rpi-work update review-workbench` to update it or `rpi-work remove review-workbench` to remove it.

`install`, `update`, and `remove` accept a directory, a TAR, or a unique short name in the local registry. Installing plugins that contain native resources requires an available `rpi` on the local machine; if the desktop app or headless node already occupies the same data directory, exit the local host first before running CLI install or update. See [Desktop Plugin Development](/en/plugins/authoring).

## Environment variable quick reference

| Variable | Purpose |
| --- | --- |
| `RPI_WORK_HTTP_PASSWORD` | Node sign-in password (preferred) |
| `RPI_HTTP_PASSWORD` | Legacy compatible name |
| `RPI_WORK_HTTP_BIND`, `RPI_WORK_HTTP_PORT` | Remote collaboration listen address and port |
| `RPI_WORK_HTTP_PUBLIC_URL`, `RPI_WORK_HTTP_ALLOWED_HOSTS` | Public origin and allowed hosts |
| `RPI_WORK_RPI_BIN` | Specifies the rpi host executable |
| `RPI_WORK_HOME`, `RPI_WORK_DATA_DIR` | Root directory and data directory |
| `RPI_WORK_PROJECTS_ROOT` | Projects root directory |
| `RPI_WORK_PASSWORD` | CLI connection password |
| `RPI_WORK_URL` | Default CLI connection address |
| `RPI_WORK_PLUGIN_INDEX_URL`, `RPI_WORK_PLUGIN_CDN_INDEX_URL` | Plugin index URLs |
| `RPI_WORK_UPDATE_METADATA_URL`, `RPI_WORK_UPDATE_RELEASES_URL` | Update sources |

## Verification

The repository provides an isolated regression script that uses a temporary data/home directory, random loopback ports, and protocol fixtures to verify CLI authentication, data locking, readiness publication, collaboration shutdown, and restart recovery:

```sh
cargo build --locked -p work-cli -p work-node-service \
  --bin rpi-work --bin work-server-rpc-fixture
python3 tests/e2e/verify-headless-node.py
```

Platform signals, native UI, system services, and physical Android devices need separate verification.
