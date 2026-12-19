# Remote Mode

rpi can run an agent on a **headless server** and drive it remotely from a TUI in another process. The client handles only input and display and does not load local providers, tools, extensions, or session files.

## Quick Start

```sh
# server: no TUI, prints the token at startup
rpi --server --port 9899

# client: remote TUI
rpi --connect 127.0.0.1:9899 --token <token>

# or supply the token through an environment variable
export RPI_SERVER_TOKEN=<token>
rpi --connect 127.0.0.1:9899
```

The server only listens on TCP. Each `start_session` spawns an `rpi --mode rpc` child process that actually runs the agent loop.

### Server Options

| Option | Description |
| --- | --- |
| `--server` | Enter headless server mode |
| `--port <n>` | Listening port, default `9800` |
| `--bind <ip>` | Listening address, default `127.0.0.1` |
| `--token <t>` | Specify the authentication token; by default a random 32-character hexadecimal token is generated |
| `--no-token` | Disable authentication; only for trusted local environments |

Example startup log:

```text
rpi-server listening on 127.0.0.1:9899
token: <generated-token>
```

### Client Options

| Option | Description |
| --- | --- |
| `--connect <host:port>` | Connect to the server and enter the remote TUI |
| `--token <t>` | Authentication token; defaults to the `RPI_SERVER_TOKEN` environment variable |

`--token` takes precedence over the environment variable; an empty or whitespace-only environment variable is ignored. `--connect` is intercepted early in startup, skipping all local construction of providers, harness, sessions, and extensions.

## Authentication

When the server has a token enabled (the default), the client must authenticate before any other request:

1. Send `{"jsonrpc":"2.0","id":1,"method":"authenticate","params":{"token":"<token printed by the server at startup>"}}`
2. On a match it returns `{"result":{"authenticated":true}}`, after which other methods can be called normally.
3. On a mismatch it returns `{"error":{"code":-32001,"message":"invalid token"}}` and disconnects.
4. Calling other methods (including `subscribe`) without authenticating returns `authentication required`.

A server started with `--no-token` does not verify tokens.

## Outer Protocol: JSON-RPC (TCP)

One JSON object per line.

| Method | Params | Result |
| --- | --- | --- |
| `authenticate` | `{token}` | `{authenticated:true}`; `-32001` on failure |
| `start_session` | `{}` | `{sessionId, session}`; spawns an `rpi --mode rpc` child process |
| `subscribe` | `{sessionId}` | `{subscriptionId, sessionId, status:"subscribed"}` |
| `send` | `{sessionId, command}` | `{sessionId, status:"sent"}`; writes the command to the child process's stdin |
| `stop_session` | `{sessionId}` | `{sessionId, status:"stopped"}` |
| `list_sessions` / `server_status` / `ping` | — | Session list / server information / `{type:"pong"}` |

After subscribing, the server pushes events:

```json
{"jsonrpc":"2.0","method":"event","params":{"subscriptionId":7,"event":{ }}}
```

## Inner Protocol: JSONL for `--mode rpc`

Each line of the child process's stdout is one of the following:

- `{"type":"ready"}`: readiness marker
- Lifecycle events: `agent_start`, `agent_end`, `retry_scheduled`, `turn_start`, `turn_end`, `message_start`, `message_update` (with convenience fields `eventType`, `delta`, `contentIndex`), `message_end`, `tool_execution_start`, `tool_execution_update`, `tool_execution_end`
- Command responses: `{"type":"response","id":<request id>,"status":"ok"|"error","result":<result>|"error":<error>}`

Commands the client can send (`RemoteCommand`): `prompt`, `abort`, `get_state`, `set_model`, `set_thinking_level`, `set_active_tools`, `ping`, `stop`.

### Message Update Modes

Newer `--mode rpc` versions use `compact-deltas` by default:

```sh
rpi --mode rpc                                      # default compact-deltas
rpi --mode rpc --rpc-message-updates=compact-deltas # explicit selection
rpi --mode rpc --rpc-message-updates=snapshot       # temporary fallback during migration
```

The mode is fixed when the process starts and cannot be switched inside a running session. `ready` declares:

```json
{"type":"ready","semantics":{"messageUpdates":"compact-deltas"}}
```

Older versions that lack `semantics.messageUpdates` are treated as `snapshot`.

In compact mode, `message_update` events of type `text_delta`, `thinking_delta`, and `toolcall_delta` no longer repeat the top-level `message` and `assistantMessageEvent.partial`:

```json
{"type":"message_update","assistantMessageEvent":{"type":"text_delta","contentIndex":0,"delta":"Hello"},"eventType":"text_delta","contentIndex":0,"delta":"Hello"}
```

Clients should accumulate content by `contentIndex` and must not append again when an update already carries a cumulative snapshot. Structural start/end updates still keep snapshots; the final tool payload and `message_end` are authoritative data.

Recommended upgrade order: first upgrade clients and `rpi-extension` adapters that support both formats, then upgrade the CLI to a version that defaults to compact.

## Remote TUI Commands

| Command | Action |
| --- | --- |
| Plain text + `Enter` | Send a prompt and stream the reply, thinking, and tools |
| `/abort` | Abort the current run |
| `/state` | Refresh `get_state` (model, thinking level, tools) |
| `/model <id>` | Switch the model |
| `/thinking <level>` | Set the thinking level (`off`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, or a native level declared by the model) |
| `/tools` | Show currently enabled tools |
| `/help` | Command help |
| `/exit`, `/quit`, `/q` | Exit |
| `Ctrl+C` | Interrupt while running; exit when idle |

The following commands depend on local harness state, are unavailable in remote mode, and report "unsupported":

`/tree`, `/fork`, `/switch`, `/export`, `/name`, `/reload`.

## Limitations

- `start_session` uses the **default options of the server process** (provider, model, and tools come from the server's startup configuration); the client can adjust them within the session with `/model`, `/thinking`, and `/tools`.
- The client does not persist sessions locally; session files are stored on the server.
- The TUI requires a real terminal (alt-screen); in a non-TTY environment `--connect` returns an error during authentication or the handshake.
- Remote mode only provides the terminal protocol. Programmatic session management and event subscription can also use the `rpi-server` extension or the HTTP API; see [rpi-server in detail](/en/extensions/packages/rpi-server).

## Testing and Troubleshooting

- Whether the server started: the process output should include the listening address and token.
- Client authentication: make sure `--token` or `RPI_SERVER_TOKEN` matches the server.
- Network and address: by default it only listens on `127.0.0.1`; cross-machine access requires an explicit `--bind`, and you should mind the firewall and token protection.
- Protocol upgrades: if an older client cannot understand `compact-deltas`, explicitly pass `snapshot` when the server child process starts, or upgrade the client.
