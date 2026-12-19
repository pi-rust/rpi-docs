# Interfaces, Services, and Remote Entry Points

This group of extensions determines how you interact with rpi: terminal interfaces, live statistics, a browser workspace, and server and protocol entry points for other programs.

## rpi-tui

The recommended terminal frontend, used to drive native `rpi --mode rpc` sessions. It handles the editor, input loop, completion, and rendering; the Agent, tools, and conversation records are still owned by the native RPC host.

### Install and Run

```sh
rpi install rpi-tui
rpi
```

- After installation, a normal interactive launch uses `rpi-tui` by default.
- To use the built-in interface for a single run: `rpi --native-tui`.
- To uninstall: `rpi uninstall rpi-tui`.
- You can also run it from source:

```sh
cargo build --locked --manifest-path packages/rpi-tui/Cargo.toml
./target/debug/rpi-tui --rpi /path/to/rpi
```

### Common Options and Interaction

| Option / Key | Effect |
| --- | --- |
| `--resume` | Choose a past session in the current project; Tab switches between the project and all workspaces, and you can filter by title or ID |
| `--session-id ID` | Open the given native session (even if it is not in the TUI index) |
| `--session-dir DIR` | Override the native session directory |
| `--registry PATH` | Override the TUI session index (default `~/.rpi-tui/sessions.json`, single writer) |
| `--tui-mode regular|fullscreen` | Terminal scrollback buffer or fullscreen scrolling viewport |
| `--continue` | Open the most recent session that has content |
| `--fork SOURCE --fork-entry MESSAGE_ID` | Fork before the given message; `--fork-position at` makes the new branch include that message |
| `--no-session` | Do not save the session |
| Esc | Cancel the current run and discard an unsent launch prompt |
| Shift+Enter | New line |

You can pass prompts to send directly at launch: `rpi-tui "first" "second"`, or through the plugin `rpi --tui=true "check the current changes"`. `@FILE` arguments are resolved against the launch directory and attached to the first turn; PNG/JPEG images are sent as-is, and other images are converted before sending.

A single-turn RPC prompt is normally limited to 32 KiB of text and 4 images; local hosts that support batching accept up to 63 small images. The limits are 1 MiB per image, 2 MiB total, 2000 pixels per side, and 16 million total pixels.

### Differences from the Built-in Interface

- rpi-tui shares the session, event, and transcription services of `rpi-extcore` with Web and ACP.
- It supports extension interfaces, input completion, session restore, forking, and native session files.
- As a standalone executable it talks to a local RPC child process over pipes.

## rpi-run-stats

Adds a row of live statistics below the terminal footer. Toggle it with `/stats on`, `/stats off`, `/stats`, or `F8`.

What it shows: turns, LLM calls, tool executions, output tok/s, time to first Token, response time, TPM over the last 60 seconds, input/output/cache Tokens, error count, and USD cost.

Costs are calculated and accumulated from model pricing; measured, estimated, and missing-data markers are displayed separately from actual measurements.

## rpi-web

A browser workspace. You can open projects, manage sessions, watch streaming replies, answer tool approvals, and preview project files and Git diffs in the browser.

### Install and Launch

```sh
rpi install rpi-web
rpi --webserver=init    # create .rpi/web.json in the current project
rpi --webserver         # start from this project, default http://127.0.0.1:3030
```

`--webserver` is the recommended entry point since 0.1.7, with `--web` as a compatibility alias. Both use the same `.rpi/web.json`.

Common launch options:

```sh
rpi --webserver --port 3031
rpi --webserver --port 3031 --bind 0.0.0.0
rpi --webserver=/absolute/path/to/web.json
rpi --webserver=help
```

Example `.rpi/web.json` configuration file:

```json
{
  "project": "..",
  "rpiBin": "rpi",
  "port": 3030
}
```

Read order: built-in defaults → `~/.rpi/agent/web.json` → the launch project's `.rpi/web.json` → command-line arguments. JSON paths are resolved relative to the directory containing the configuration file.

Common fields: `project`, `projects`, `projectsRoot`, `rpiBin`, `assets`, `bind`, `port`, `sessionDir`, `registry`, `allowedHosts`, `hostArea`. Unknown fields or invalid JSON cause a startup error.

### Browser Workspace Features

- Projects and sessions: create/add projects (directories added from the browser must be inside `projectsRoot`), search sessions by title/project/tag (`Ctrl/Cmd + K`), pin, archive, and tag.
- Conversation: streaming replies, thinking process, tool result cards, follow-up queue (editable, cancelable, send immediately), stop a run, a continue button after failure/interruption, timeline navigation, message search (`Ctrl/Cmd + F`).
- Interaction: question cards and approval cards take the place of the input area, supporting single choice/multiple choice/fill-in, live countdown, cancel, and submit.
- Files: project file tree, changes (staged/unstaged diffs), related files (files touched by this session's `read`/`write`/`edit`), read-only preview and download.
- Display: Todo cards merge consecutive updates, subagent task report cards, Ask question and answer cards, native/mapped tool name toggle, long command folding, `Worked for…` elapsed time.
- Appearance: English / Simplified Chinese, light and dark themes, mobile software keyboard adaptation.

Web can only preview project files read-only; the Agent modifies the project through tools. Model credentials and the Web login password are two different things: the former authorizes model requests, while the latter (`RPI_WEB_PASSWORD`) protects workspace access.

### LAN and Reverse Proxy

```sh
export RPI_WEB_PASSWORD='replace-with-a-long-password'
export RPI_WEB_ALLOWED_HOSTS='192.168.1.10:3030,127.0.0.1:3030,localhost:3030'
rpi-web --project /work/my-project --rpi-bin /path/to/rpi --bind 0.0.0.0 --port 3030
```

- `RPI_WEB_ALLOWED_HOSTS` is a comma-separated list of Host values (a hostname or IP plus the actual port, without scheme or path).
- By default only `127.0.0.1:<port>` and `localhost:<port>` are allowed.
- When placed behind an HTTPS reverse proxy, add the public domain to the allow list, keep the browser Host header, set `X-Forwarded-Proto: https`, and disable SSE buffering.
- Environment variables are read at startup; restart after changing them. The program does not load `.env` automatically.

### Standalone Executable and Container Deployment

Download a `rpi-web-standalone-*` archive from GitHub Releases (Windows x64, Linux GNU x64/ARM64, Linux musl x64, macOS Intel/Apple Silicon), and put `rpi` and `rpi-web` together or point to one with `--rpi-bin`. The archive includes a complete `assets/` directory that can be used for external frontend overrides.

Prebuilt archives need neither Rust nor Node.js; Git features require Git on the service process's PATH. musl extensions require a musl-host rpi; GNU and musl libraries are not interchangeable.

### Persistence

- The session index, titles, pins, and archives are stored in `sessions.json` (default `~/.rpi-web/sessions.json`); the project directory is stored in `projects.json` next to it.
- Native conversation records are saved by the host in the native session directory, or the directory given by `--session-dir`.
- Before upgrading, end active tasks, back up these data directories, and stop Web; replace the executable and the matching `assets/`, keeping the project, index, session directory, and service user unchanged.

### Troubleshooting

| Symptom | Check |
| --- | --- |
| `rpi --webserver` drops into terminal chat | `rpi-web` is not installed or not loaded; restart rpi after installing |
| Blank page or JS/CSS 404 | Whether `--assets` contains `index.html` and the nested `assets/`, and update the complete frontend bundle |
| LAN access denied | Bind address, port connectivity, and the host and port in `RPI_WEB_ALLOWED_HOSTS` |
| Login succeeds but model calls fail | Model authorization and the Web login password are independent; check the service user's credentials and model |
| History missing after restart | Whether the registry, native session directory, project path, and service user stayed the same |
| Cannot add an existing directory | Directories added from the browser must be inside `--projects-root`; use `--add-project` for other directories |

## rpi-server

Provides native rpi RPC sessions through a JSON-RPC 2.0 listener. The same set of methods supports:

- TCP + newline-delimited JSON (default `127.0.0.1:9800`)
- WebSocket (one JSON message per frame)
- WebSocket over TLS (WSS)

### Startup

```sh
rpi install rpi-server
rpi --server
rpi --server --server-ws --port 9800
rpi --server --server-ws --port 9800 \
  --server-tls-cert cert.pem --server-tls-key key.pem
```

- WSS can add `--server-tls-client-ca` to require client certificates.
- Clients verify the server against the system trust roots; the WSS listener can use a replaced certificate on new connections, and a failed reload keeps the previous valid configuration.
- You can also call the `rpc_server` tool inside a session, for example `{"action":"start","transport":"ws","port":9800}`, and keep the returned `id` for `rpc_client` and for `rpc_server` status/stop.
- The token can control sessions, so do not disclose the token or status output. TCP and plain WebSocket do not encrypt traffic.

### Session Methods

| Method | Behavior |
| --- | --- |
| `start_session` | Start a native child session using the listener's launch settings and return `sessionId` |
| `send` | Write one native RPC command to the given session |
| `subscribe` / `unsubscribe` | Subscribe to / unsubscribe from live events |
| `list_sessions` | Return the current child session handles |
| `stop_session` | Stop and reap a child session |
| `server_status` | Return listener status (including the token) |
| `ping` | Check the JSON-RPC handler |

A `send` acknowledgement only means the command was forwarded; progress and completion arrive as events. Subscribe before sending a command when you need a live stream. Stop child sessions and listeners promptly when the task ends.

## rpi-http

An API-only HTTP/SSE service that shares the configuration and routes of `rpi-httpcore` with the `rpi-http-service` standalone executable.

```sh
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
rpi --http=/path/to/http.json --port 3031
rpi --http=help
```

- Exposes `/api/v1` and SSE, with shared Cookie authentication and Host/Origin checks.
- Access authentication: `RPI_HTTP_PASSWORD`; allowed Hosts: `RPI_HTTP_ALLOWED_HOSTS`.
- Standalone: `rpi-http-service --project /path/to/project --rpi-bin /path/to/rpi --port 3030`.
- Each process can choose only one service mode; `--http` cannot be combined with `--webserver`, `--web`, `--server`, `--webui`, `--acp`, or `--mcp`.
- The HTTP service has its own active session registry and native child sessions; Agent sessions with extensions loaded are independent of those child sessions.

## rpi-acp

Connects rpi to Zed, Open WebUI Computer, or other clients that support the Agent Client Protocol, with rpi acting as an ACP Agent.

```sh
rpi install rpi-acp
```

### Configure Zed

Add a custom external Agent in Zed's `settings.json`:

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

- You can append ordinary rpi arguments, for example `["--acp", "--model", "gateway/model"]`.
- On Windows, use the full path if `rpi.exe` is not on PATH.
- Add `--bypass` to the arguments when you need to skip bash/write/edit approvals.
- `rpi-acp` enables `rpi-permission-gate` for child sessions by default, so permission approvals appear in Zed; `--bypass` turns that off.

### Configure Open WebUI Computer

Have Computer launch `rpi --acp` (an absolute path is recommended). The host must load `rpi-acp` and have a model configured. The connection is stdin/stdout JSON-RPC; for container deployment, mount/configure the runtime, extension libraries, credentials, and project in the container that starts rpi. Available environment variables:

| Variable | Purpose |
| --- | --- |
| `RPI_ACP_NO_AUTO_REGISTER_ZED=1` | Disable automatic Zed settings registration |
| `RPI_ACP_SESSION_DIR` | Directory for persisting ACP session history |
| `RPI_CODING_AGENT_DIR` | rpi configuration directory |
| `RPI_BIN` | Override the child rpi executable path |

### Sessions and Capabilities

- Each ACP session starts one `rpi --mode rpc` child process.
- Supports `session/load` and `session/resume`; when backing up, keep `.progress.jsonl` together with the native session records.
- Model and thinking level are selected through ACP `configOptions`, with values in `provider/model` form.
- When the client supports questions, ACP Elicitation is used; otherwise a private question extension is used or the request is cancelled.
- Permission requests map to `session/request_permission`.
- Supports MCP tools provided by the client (stdio and Streamable HTTP).
- What is not supported depends on client capabilities and host version; older hosts may not include features such as live configuration observation.

## rpi-ui-adapter

Connects rpi to an existing Web interface through ACP; currently provides an Open WebUI adapter:

```sh
rpi install rpi-ui-adapter
rpi --webui=openwebui
```

Useful for running rpi as Open WebUI's execution backend instead of using the interface bundled with rpi-web.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Extension does not take effect | Whether rpi was restarted or `/reload` was run after installation; check host and extension ABI versions |
| Web port conflict | Use `--port` to pick another port, or check for an existing service |
| ACP client cannot connect | Confirm `rpi --acp` runs standalone, a model is configured, and the extension is loaded |
| Remote connection is insecure | Listen only on loopback, or put it behind an HTTPS reverse proxy with access control |
| Diagnostics needed | Inspect `rpi-server` status, rpi-web log output, and rpi's `RPI_AGENT_DIAGNOSTICS` separately |
