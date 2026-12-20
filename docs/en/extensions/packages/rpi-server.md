# rpi-server remote sessions and RPC service

The `rpi-server` extension listens for network connections, authenticates clients, manages child processes, and forwards events. **Working on a project from another computer?** Start with the [remote terminal guide](/en/extensions/guides/remote). This reference covers listener configuration, tools, and custom clients.

| Layer | Owner | When it runs |
| --- | --- | --- |
| Listener | `rpi-server` extension | At session startup with `rpi --server`, or when the `rpc_server` tool creates it |
| Remote terminal | Built-in `rpi --connect` client | Connects over TCP, renders remote output, and forwards user input |
| Agent execution | `rpi --mode rpc` child on the server | Each `start_session` creates a separate process using the server's project, model, and tools |

## Start a listener and choose a transport {#transport}

[Configure a model](/en/rpi/configuration) on the server and run `rpi install rpi-server --github pi-rust/rpi-extension`. Choose one option below and leave the server running. Check `address`, `transport`, and `state` in the startup output.

| Use case | Start command | Client framing |
| --- | --- | --- |
| Remote terminal or command-line script | `rpi --server` | TCP on `127.0.0.1:9800` by default. Send one JSON object per line, terminated by a newline |
| Local WebSocket debugging | `rpi --server --server-ws --port 9801` | Connect to `ws://127.0.0.1:9801/` and send one JSON object per text frame |
| Encrypted WebSocket service | `--server-ws` with the certificate chain and private key described below | Connect to a `wss://` address covered by the certificate and use WS framing after the handshake |

All three transports use the same JSON-RPC 2.0 methods. `--bind` selects the listening address and `--port` selects the port. TCP and WS send tokens and content in plaintext. The remote terminal supports TCP only. Use [SSH forwarding](/en/extensions/guides/remote#ssh) across machines. For HTTP requests and server-sent events (SSE), use [rpi-http](/en/extensions/packages/rpi-http).

The listener generates a token by default. `--token` supplies a specific token and `--no-token` disables authentication. Keep the generated token whenever possible. Startup logs, tool results from `start`, `status`, and `list`, and the `server_status` response can all contain plaintext tokens. Redact these before sharing. Token holders can launch processes with host privileges.

### WSS and mutual TLS {#tls}

This example starts WSS on loopback. Replace the paths with your PEM files. Connect using a hostname or IP address that matches the certificate and reaches this listener.

```sh
rpi --server --server-ws --port 9802 \
  --server-tls-cert /etc/rpi/chain.pem \
  --server-tls-key /etc/rpi/key.pem
```

- The files must be readable and the certificate and private key must match. Missing files, invalid formats, or omitting `--server-ws` when supplying TLS options prevent startup. In tool calls, `tlsCert`, `tlsKey`, and `tlsClientCa` require `transport: "wss"`.
- Add `--server-tls-client-ca /etc/rpi/client-ca.pem` to require every client to present a certificate trusted by that CA. Mutual TLS (mTLS) authenticates the connection. Token authentication still applies independently.
- In `0.3.15`, `rpc_client` uses the public roots bundled with `webpki_roots` and has no client certificate option. For private CAs, self-signed certificates, or mTLS, use an external client that supports the required trust configuration and client identity.
- The listener checks file modification times when accepting new connections, at most once every 10 seconds. After replacing the chain, key, or client CA, test with a new connection. Existing connections keep their original handshake. A failed reload retains the last valid configuration.

## Use tools in an existing session {#tools}

### Create a listener with rpc_server

Submit each JSON object as a separate tool input. This example uses `9803` to avoid the default listener. `start` creates the listener only. The example turns off session persistence and automatic approval for future children.

```json
{"action":"start","transport":"tcp","bind":"127.0.0.1","port":9803,"noSession":true,"approve":false}
```

Save the returned `id`. The examples use `rpi-rpc-1` for the listener and `session-1` for a child created later. Substitute the values from your responses.

| `rpc_server` startup fields | Meaning and constraints |
| --- | --- |
| `action`, `bind`, `port`, `transport` | Omitting `action` creates a new listener. Defaults to `tcp` at `127.0.0.1:9800`. Also accepts `ws` and `wss`. Avoid port `0` because the registered address retains `:0` |
| `token`, `noToken` | An empty or omitted token triggers generation. `noToken: true` overrides the token and disables authentication |
| `provider`, `model`, `baseUrl`, `thinking` | Child provider, model, provider endpoint, and thinking level. `baseUrl` points to the model service |
| `name`, `systemPrompt`, `appendSystemPrompt` | Session name, system prompt, and an array of appended prompts. Keep secrets out of arguments that may appear in process listings |
| `tools`, `excludeTools`, `extension`, `extensionsDir`, `skill`, `promptTemplate` | Tool allowlists, exclusions, and resources to load. Each array, including `appendSystemPrompt`, accepts up to 128 nonempty entries |
| `session`, `sessionId`, `sessionDir`, `noSession` | Select persistent session and directory. The first two keys are mutually exclusive and both conflict with `noSession: true`, even when their values are `null` |
| `noTools`, `noBuiltinTools`, `noSkills`, `noPromptTemplates`, `noContextFiles`, `noExtensions` | Set a field to `true` to pass the corresponding disable flag to children |
| `enablePiPackages`, `offline`, `headless`, `approve` | Control package loading, offline startup, headless operation, and approval. Omit `approve` for child defaults, use `true` for automatic approval or `false` to disable it. `offline` does not isolate the network |
| `rpcMessageUpdates` | Set the [message update mode](#events) for future children |

The listener saves launch settings at creation. `start_session` ignores `params`. Children resolve omitted options themselves. When using `rpi --server`, do not assume children inherit the parent's model, tool, or approval choices.

### Manage child sessions with rpc_client

`rpc_client` accepts only a `serverId` registered **in the current extension process**. Each call opens a new connection, selects the registered transport, and authenticates automatically. To reach another machine, use the [terminal client](/en/extensions/guides/remote) or the network protocol below.

1. Call `rpc_client` to start a child. Check `result.error` first, then read `result.result.sessionId` on success.

```json
{"serverId":"rpi-rpc-1","method":"start_session","params":{}}
```

2. Use `list_sessions` to verify the handle. To capture events, start the subscription in one concurrent call before sending a command from another. If calls must run sequentially, use the [single-connection Python example](#python) below to avoid missing events.

```json
{"serverId":"rpi-rpc-1","method":"subscribe","params":{"sessionId":"session-1"},"subscribe":true,"timeoutSeconds":30}
```

```json
{"serverId":"rpi-rpc-1","method":"send","params":{"sessionId":"session-1","command":{"id":"check-1","type":"get_state"}}}
```

`method: "subscribe"` creates the subscription. The top-level `subscribe: true` collects the acknowledgement and notifications in `events` with an `eventCount`. `timeoutSeconds` defaults to 30 and accepts 1 to 300 seconds. The outer deadline includes connection and authentication time, so a timeout can discard partial results. Check state after cancellation or timeout before creating another session or resending a command.

3. Use `rpc_client` to stop your child session. Then use `rpc_server` to inspect or stop the listener. `stop` affects all children tracked by that listener.

```json
{"serverId":"rpi-rpc-1","method":"stop_session","params":{"sessionId":"session-1"}}
```

```json
{"action":"status","id":"rpi-rpc-1"}
```

```json
{"action":"stop","id":"rpi-rpc-1"}
```

If you lose the listener ID, call `rpc_server` with `{"action":"list"}`. The host session also attempts cleanup at shutdown. If `stop` times out, check that the processes and port have been released.

## JSON-RPC connections and session protocol {#protocol}

The outer request `id` matches the listener's reply. The inner `command.id` matches the child's command response. `sessionId` identifies a live child. `subscriptionId` is valid only on the connection that created it. Keep these values separate from the listener `id` returned by `rpc_server` and the native persistent session ID.

| Method | Fields in `params` | Result and handling |
| --- | --- | --- |
| `authenticate` | `token` | Authenticate first on each new connection by default. Success returns `authenticated: true`. Missing authentication or an invalid token returns `-32001`. An invalid token closes the connection |
| `ping` | None | `type: "pong"` confirms the listener can handle requests. Verify model access separately |
| `start_session` | Ignored | Spawn a child and return `sessionId` and `session` |
| `subscribe` | `sessionId` | Wait for `status: "subscribed"` and `subscriptionId` before sending commands |
| `send` | `sessionId`, `command` | `status: "sent"` confirms only a write to child stdin. Read the event stream for the outcome |
| `unsubscribe` | `subscriptionId` | Release a subscription on the same connection. Returns `unsubscribed: true` or `-32000` for an unknown ID |
| `list_sessions` | None | Return the current child list. Check `id`, `pid`, and `state` |
| `stop_session` | `sessionId` | Remove and terminate the child. Returns `status: "stopped"` on success |
| `server_status` | None | Read the address, transport, sessions, and plaintext token. Restrict access to the output |

### Test authentication through cleanup in Python {#python}

With the default TCP listener running, save this code as `remote_check.py`. Run `python3 remote_check.py` in another terminal and enter the token when prompted. It uses only the Python 3 standard library and checks state without calling a model. Expect `pong`, a session handle, `get_state OK`, and `stopped` in order. If the connection drops or times out during cleanup, authenticate again and check the printed handle with `list_sessions`.

<<< @/snippets/remote-check.py

### Send prompts and consume events {#events}

Send the following request on a connection subscribed to a live session. Replace `session-1` with your handle. This request calls the server's model.

```json
{"jsonrpc":"2.0","id":8,"method":"send","params":{"sessionId":"session-1","command":{"id":"task-1","type":"prompt","content":"Reply with OK."}}}
```

1. Check the outer `error` or `result` for `id: 8`. Read `method: "event"` notifications concurrently and route them by `params.subscriptionId`. The native event is in `params.event`.
2. Track `agent_start`, `turn_start`, `message_update`, `message_end`, `tool_execution_start`, `tool_execution_update`, `tool_execution_end`, and `turn_end`. A task can span multiple turns. For rpi v1.4.0, the `response` with `id: "task-1"` confirms command admission. For a directly started prompt, wait for `agent_settled` with `requestId: "task-1"` and inspect `outcome` and `error`. Retries can produce multiple `agent_end` events. See [completion signals](/en/rpi/lifecycle#wire). `session_end` marks the end of the child output stream.
3. To adjust a session, set `command.type` to `set_model` with `model`, `set_thinking_level` with `level`, or `set_active_tools` with a replacement `tools` array. `abort` requests cancellation, `stop` asks the native loop to exit, and the outer `stop_session` reaps the handle.

Recent native versions default to `compact-deltas`. If you receive `ready`, check `semantics.messageUpdates`. A legacy `ready` without this field indicates `snapshot`. A subscription can miss `ready`, so handle the actual event shape too.

- For `text_delta`, `thinking_delta`, and `toolcall_delta`, accumulate `delta` by `contentIndex`. Replace the accumulated value when a full snapshot is present to avoid duplication. Reconcile the display with the complete `message_end` and final tool results.
- For older consumers, set `"rpcMessageUpdates":"snapshot"` when creating the listener. The other accepted value is `"compact-deltas"`. Omit the option to use the native executable's default. The mode is fixed when the child starts.
- Each connection supports 32 subscriptions. Exceeding the limit returns `-32002`. Each session buffers 256 broadcast events. A `lagged` notification reports the missed count in `skipped`. After reconnecting, authenticate again, check `list_sessions`, subscribe to surviving sessions, and refresh state with `get_state`. Subscriptions do not replay history.

For Rust integrations, [`ManagedConnection::connect_with_retry`](https://github.com/pi-rust/rpi-extension/blob/rpi-server-v0.3.15/packages/rpi-server/src/transport.rs) makes up to 10 connection attempts with increasing delays. This retry policy covers connection setup only. After a disconnect, your client must reauthenticate and restore subscriptions. Check the session state before retrying a `send` that may already have taken effect.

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

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page below.

## Related Links

- [Remote terminal and SSH connections](/en/extensions/guides/remote)
- [UI and services guide](/en/extensions/guides/frontends#rpi-server)
- [rpi-tui (can connect to rpi-server)](/en/extensions/packages/rpi-tui)
- [rpi-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md)
- [rpi-server source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server)
- [crates.io: rpi-server](https://crates.io/crates/rpi-server)
- [GitHub Release: rpi-server-v0.3.15](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)
- [Extension Catalog](/en/extensions/catalog)
