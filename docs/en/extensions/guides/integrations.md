---
description: "Connect to MCP servers or expose rpi as a service. Explore integrations for model providers, messaging, voice, Office, Langfuse and A2A."
---

# Models, Messaging, and Platform Integrations

## rpi-mcp-adapter

Lets rpi use MCP (Model Context Protocol) servers. Supports persistent stdio and Streamable HTTP.

### Configuration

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

Lookup order when `configPath` is not specified:

1. `RPI_MCP_CONFIG` (relative paths are based on the host workspace)
2. `mcp.configPath` in the agent `settings.json` (relative to that file's directory)
3. `<workspace>/.rpi/mcp.json` when the host allows project resources, otherwise fall back to `RPI_CODING_AGENT_DIR/mcp.json` or `~/.rpi/agent/mcp.json`

In WorkrPi you can also add servers under "Settings → Integrations → Tools and MCP → MCP Servers", which saves them to `~/.rpi/agent/mcp.json`.

### Tools

| Tool | Purpose |
| --- | --- |
| `mcp_list` | List configured servers, probe status, or get tool signatures; `probe:false` only reads configuration without starting processes |
| `mcp_call` | Call a known tool, preserving text, images, and structured results |
| `mcp_forget` | Expire catalog cache entries by server, URL, or tool name |
| `mcp_resource` | List, read, subscribe to, or unsubscribe from server resources |
| `mcp_request` | Send raw HTTP JSON-RPC requests for compatibility/diagnostics; does not manage initialization |

Common parameters: `server` or `url`, `configPath`, `timeoutSeconds` (1–300, default 60), `tool`, `arguments`. Each server can set `timeout` (default 60) and `startupTimeout` (default 15). `toolPolicy` can declare a `readOnly` allow list and a `deny` deny list, and `preset: "database"` provides default restrictions for database servers.

Subscribed resource updates are shown as messages at the next turn boundary (`TurnEnd`); updates are isolated per session.

### Security

- Use only trusted configuration and endpoints: stdio commands run with local privileges, and HTTP targets can receive configured request headers.
- A timeout or cancellation does not mean a write did not happen; do not blindly retry calls whose result is uncertain.
- Remote tool output and resources are untrusted data.

For detailed installation, compilation, and limitations, see the [Extension Catalog](/en/extensions/packages/rpi-mcp-adapter) and the package README.

## rpi-mcp-server

Publishes rpi as an MCP server, the reverse direction of `rpi-mcp-adapter`.

```sh
rpi install rpi-mcp-server --github pi-rust/rpi-extension --version 0.1.11
rpi --mcp                                     # stdio (native extension entry point)
rpi-mcp-bridge --cwd /path/to/workspace       # recommended stdio entry point
rpi-mcp-bridge --http 127.0.0.1:8080          # Streamable HTTP, endpoint /mcp
```

Client configuration example:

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

| Transport | Entry Point |
| --- | --- |
| stdio | `rpi-mcp-bridge` (recommended) or `rpi --mcp` |
| Streamable HTTP | `rpi-mcp-bridge --http <ADDR>`, `POST /mcp` |
| WebSocket (private) | `GET /mcp/ws` on the `--http` listener |

Tools available to clients: `rpi_prompt`, `rpi_state`, `rpi_available_models`, `rpi_thinking_levels`, `rpi_set_model`, `rpi_set_thinking_level`, `rpi_compact`, `rpi_abort`. Resources: `rpi://session/transcript` (Markdown) and `rpi://session/state` (JSON), with `resources/subscribe` support.

Security and limits:

- Prompts run tools with workspace privileges; the MCP client's approval UI does not automatically protect you.
- Native permission dialogs become MCP requests when the client declares `elicitation`; otherwise they count as denials and are recorded in `deniedApprovals`. Use `--bypass` only when you accept unattended execution.
- stdio needs no authentication: any caller that can start the bridge is trusted. HTTP listens on loopback by default; non-loopback binds require `--token` and check Origin/Host (use `--allow-origin` to allow an origin). There is no TLS/OAuth, so put it behind a proxy or keep it local.
- Limits: 16 MiB per frame/request body/WebSocket message, 16 concurrent `tools/call`, 8 HTTP sessions by default, 512 retained SSE events per stream, 256 KiB of model-visible text per result, and 600 seconds per request.

## rpi-im-message

Bot integration for Feishu/Lark and WeCom. Uses the official WebSocket long connection and requires no public callback URL.

### Configuration

Configuration files are read in order: absolute path from `RPI_IM_CONFIG` → workspace `.rpi/im.json` → `~/.rpi/agent/im.json`.

Feishu example:

```json
{
  "defaultProfile": "feishu-main",
  "profiles": {
    "feishu-main": {
      "provider": "feishu",
      "domain": "feishu",
      "appId": "cli_xxx",
      "appSecretEnv": "RPI_FEISHU_APP_SECRET",
      "transport": "long_connection",
      "allowChats": ["oc_xxx"],
      "mentionRequired": true,
      "autoReply": true,
      "autoReplyTimeoutSeconds": 600,
      "ackReaction": true,
      "autoReconnect": true,
      "maxQueueSize": 256
    }
  }
}
```

WeCom example:

```json
{
  "defaultProfile": "wecom-main",
  "profiles": {
    "wecom-main": {
      "provider": "wecom",
      "domain": "wecom",
      "botId": "bot_xxx",
      "botSecretEnv": "RPI_WECOM_BOT_SECRET",
      "transport": "long_connection",
      "allowChats": ["zhangsan", "wr_group"],
      "autoReply": true,
      "autoReconnect": true,
      "heartbeatIntervalSeconds": 30,
      "maxQueueSize": 256
    }
  }
}
```

- The Feishu app must enable bot messages, subscribe to `im.message.receive_v1` over the long connection, and grant message permissions.
- For WeCom, select the intelligent bot long connection in the admin console; `allowChats` uses `chatid` for groups and `userid` for single chats.
- `autoReply` is off by default; when enabled, ordinary messages still enter the queue, and non-empty text also triggers an automatic Agent reply.
- `RPI_IM_CONFIG` takes precedence over project and user configuration; put credentials in environment variables and do not commit `appSecret` / `botSecret`.
- `/new`, `/sessions`, and `/session` are local commands handled before queueing.

### Tools and Headless Operation

The `im_message_server` tool supports `start`, `status`, `list`, `receive`, `send`, and `stop`:

```json
{"action":"start","profile":"feishu-main"}
{"action":"list"}
{"action":"receive","serverId":"rpi-im-1","timeoutSeconds":30}
{"action":"send","serverId":"rpi-im-1","conversationId":"oc_xxx","content":{"type":"markdown","text":"**Hello**"}}
{"action":"stop","serverId":"rpi-im-1"}
```

Headless operation (without opening the TUI):

```sh
rpi --im-message-server
rpi --im-message-server --im-profile feishu-main
```

`receive` pops the oldest message from the queue (destructive consumption); verify the destination and content before sending; a timeout does not mean the message was not sent, so confirm delivery before retrying.

## rpi-provider

One extension registers multiple inference providers and adds browser login to the host's OpenAI Responses provider. Use `/providers` to see IDs, maintainers, and protocols.

| Provider ID | Example Models/Catalog | Authentication |
| --- | --- | --- |
| `github-copilot` | `gpt-5-mini` | GitHub.com device authorization |
| `deepseek` | `deepseek-v4-pro`, `deepseek-flash` | `DEEPSEEK_API_KEY` or host credentials |
| `openrouter` | `openrouter/auto` | Browser authorization or `OPENROUTER_API_KEY` |
| `opencode-go` | 33 models | OpenCode Console authorization or `OPENCODE_API_KEY` |
| `llama-cpp` | `local` | No authentication or `LLAMA_CPP_API_KEY` |
| `proxy` | `default` | No authentication or `PROXY_API_KEY` |
| `antigravity` | 6 models | OAuth only |
| `openai-codex` | Multiple models | OAuth only |

```sh
rpi install rpi-provider --github pi-rust/rpi-extension --version 0.1.17
rpi --list-models
rpi auth login --provider deepseek
rpi auth check --provider deepseek --json
rpi --provider deepseek --model deepseek-flash
rpi --provider llama-cpp --model local --base-url http://localhost:8080/v1
```

- Credential resolution order: `--api-key` → `auth.json` → `models.json` → provider environment variables.
- The OAuth exchange happens on the host side; logging in again replaces the saved credentials for that Provider ID.
- Migrating from the old `rpi-providers`: uninstall the old package first, then install `rpi-provider`; existing configuration and credentials are kept.
- Antigravity login requires the environment or build to provide `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` / `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET`.

WorkrPi users can also use these providers under "Settings → Models → Add Provider" without installing the extension manually.

## rpi-voice

Adds voice input and voice replies on top of an existing session, leaving text conversation unchanged.

### Commands

| Command | Effect |
| --- | --- |
| `/voice` | Record → transcribe → place in an editable draft |
| `/voice auto [on|off]` | Continuous voice conversation: keep listening after the reply |
| `/voice on` / `/voice off` | Turn automatic reading of replies on/off |
| `/voice ptt [on|off]` | Push to talk (space bar by default); releasing finishes recording and sends |
| `/voice stop` | Stop the reply currently being read aloud |
| `/voice output [draft|send]` | Put the transcription in a draft or send it directly |
| `/voice status` | Auto-read status, current voice, recording/playback, STT status |
| `/voice set <name>` | Set the TTS voice for the current session |
| `/voice model [download]` | Show or pre-download the offline STT model |
| `/pet [auto|quiet|off|focus|work|cat|bunny|name <name>|status|help]` | Optional pet panel and continuous voice mode |

### Environment Variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `RPI_VOICE` | `zh-CN-XiaoxiaoNeural` | TTS voice name |
| `RPI_VOICE_AUTO_TTS` | `off` | Set to `on` to read assistant replies automatically |
| `RPI_STT_ENGINE` | `local` | `local` (SenseVoice), `auto`, `api` |
| `RPI_STT_MODEL_DIR` | `~/.rpi/agent/models/sense-voice` | Offline model directory |
| `RPI_STT_API_BASE` / `RPI_STT_API_KEY` / `RPI_STT_MODEL` | OpenAI-compatible endpoint / — / `whisper-1` | `api` backend configuration |
| `RPI_VOICE_RECORD_MS` | `20000` | Hard limit for a single recording |
| `RPI_VOICE_SILENCE_MS` | `1200` | Trailing silence auto-stop |
| `RPI_VOICE_PTT_KEY` | `space` | Push-to-talk key |
| `RPI_VOICE_INPUT_DEVICE` / `RPI_VOICE_INPUT_GAIN` | System default / 1.0 | Input device filter and gain |

The default build includes the SenseVoice offline model (Chinese, English, Japanese, Korean, Cantonese, with automatic language and punctuation detection); on first use it downloads about 240 MB of models automatically, or `/voice model download` prefetches them. API transcription uploads the WAV to the configured endpoint; TTS playback sends reply text to Microsoft.

## rpi-office

Reads and writes the currently open Excel, Word, and PowerPoint documents, bridged through the pi-for-office task pane add-in and a local loopback WebSocket.

### Usage

1. Install or sideload the [pi-for-office](https://github.com/dieuluucanh/pi-for-office) add-in separately.
2. Run `rpi install rpi-office --github pi-rust/rpi-extension --version 0.1.4` and restart rpi.
3. Run `/office connect` in an rpi session (default port 38617).
4. Enter that port in the Office task pane under "Settings → Connections → Local Pi agent".
5. Use `curl http://127.0.0.1:38617/health` to check the listener and the connected panes.

```text
/office                  show status
/office connect [port]   start the bridge
/office close            stop and disconnect
/office restart [port]   restart
/office-tools            show registered tools and their enabled state
```

Configuration: `--office-bridge-port` / `RPI_OFFICE_BRIDGE_PORT` (default 38617); `--office-bridge-autostart` / `RPI_OFFICE_BRIDGE_AUTOSTART`; `RPI_OFFICE_BRIDGE_ALLOWED_ORIGINS`.

Tools cover Excel (read, write, formulas, search, structural changes, formatting, conditional formatting, charts, dependency tracing, comments, and more), Word (read, insert and replace text, formatting, tables, pagination, images, links), and PowerPoint (read, add slides, text boxes, formatting). Document arguments accept an ID, a unique name, or `"active"`. Calls time out after 120 seconds; result text is truncated to 50,000 characters.

## rpi-langfuse

Reports sessions, model, tool, turn, and compaction events to Langfuse (OTLP over HTTP JSON).

```sh
rpi install rpi-langfuse --github pi-rust/rpi-extension --version 0.4.11
export LANGFUSE_PUBLIC_KEY='<public-key>'
export LANGFUSE_SECRET_KEY='<secret-key>'
export LANGFUSE_BASE_URL=https://cloud.langfuse.com   # optional
```

You can also write `baseUrl`, `publicKey`, and `secretKey` to `.rpi/langfuse.json` or `~/.rpi/agent/langfuse.json`; `RPI_LANGFUSE_CONFIG` can point to an absolute configuration file path. Environment variables take precedence. `LANGFUSE_TRACING_ENABLED=false` disables tracing and the manual tools.

Tools: `langfuse_score` (score a trace/observation or list one page of scores), `langfuse_prompt` (read by name or create an active version), `langfuse_trace` (read a trace's observations or one page of root observations). Each call makes only one HTTP request; after a write timeout, check the remote state before retrying.

## rpi-node

Node lifecycle and discovery capabilities, used by WorkrPi for local collaboration.

```sh
rpi --node
rpi --node=discovery
rpi --node=help
```

| Mode | Effect |
| --- | --- |
| `--node=discovery` | Sends one `node_ready` JSONL frame over stdio and runs until stdin closes; the node ID is saved in `~/.rpi/agent/node/identity.json` |
| `--node=browse` | Browses `_rpi-node._tcp.local.` once and outputs a `node_browse` frame |
| `--node=connect` | Reads the target host/port from environment variables and starts a SOCKS5 proxy on local loopback (remote DNS, username `work`) |
| `--node=service` | Supervises the trusted service program pointed to by `RPI_NODE_SERVICE_EXECUTABLE`, forwarding readiness frames and cleaning up on exit |

Other service modes (`--http`, `--mcp`, `--acp`) need a separate process, because node mode exclusively occupies stdio.

## rpi-mess

Self-hosted group chat that lets multiple people collaborate with an rpi Agent in rooms.

```sh
rpi-mess create "Engineering"
rpi-mess invite <room-id>
rpi-mess serve
rpi-mess join http://127.0.0.1:17839 <invite> Alice
rpi-mess rooms
rpi-mess send <room-id> "Hello from Alice"
rpi-mess read <room-id> --after 0
rpi-mess watch <room-id> --after 0
```

- `rpi-mess serve` owns the loopback HTTP listener, membership checks, and SQLite room history.
- `rpi-mess agent` joins as an Agent member and starts a native run using the saved member identity.
- The plugin provides the `/mess` command (`discover`, `join`, `rooms`, `watch`, `say`, `@Name`, `task`, `tasks`, and more), `mess_read` / `mess_send` tools, and a room sidebar.
- The state directory defaults to `~/.rpi/mess` (`RPI_MESS_STATE_DIR`); invites expire after 1 hour by default; `--db` specifies the database.
- Use different state directories to simulate multiple clients on the same machine.

## rpi-a2a

Serves text tasks over A2A 1.0 JSON-RPC, with each task using an isolated temporary workspace and precise resource selection (no tools, no skills, no extensions).

```sh
export RPI_A2A_TOKEN=<private-bearer-token>
export RPI_A2A_PROVIDER=anthropic
export RPI_A2A_MODEL=claude-sonnet-4-5
rpi --a2a
```

Listens on `127.0.0.1:17841` by default; the Agent Card is at `/.well-known/agent-card.json` and the task endpoint is `/a2a`:

```sh
curl -fsS http://127.0.0.1:17841/a2a \
  -H "Authorization: Bearer $RPI_A2A_TOKEN" \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"Explain what a task lease does."}]},"configuration":{"returnImmediately":true}}}'
```

- At most 4 concurrent workers; after startup each worker has 90 seconds of native run time.
- Keeps 256 task records; the same `messageId` and text can be fetched idempotently, while different text conflicts; a restart clears the records.
- `RPI_A2A_LISTEN` changes the listen address; for remote calls, place it behind an HTTPS reverse proxy and set `RPI_A2A_ORIGIN`.
- `--a2a` must run on its own and cannot be combined with `--acp`, `--http`, `--mcp`, `--server`, `--webui`, and similar.

## Related Reading

- [rpi Configuration and Models](/en/rpi/configuration)
- [WorkrPi Chatbot Configuration](/en/workrpi/desktop/resources)
- [Extension Catalog](./../catalog.md)
