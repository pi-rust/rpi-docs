# `rpi-im-message` — Feishu / WeCom Bot

`rpi-im-message` connects to Feishu/Lark and WeCom intelligent bots through official WebSocket long connections, requiring no public callback address. It provides the `im_message_server` tool (start, status, send/receive messages, stop) and a headless service mode, supporting text, Markdown, interactive cards, and optional auto-reply.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-im-message` (Feishu / WeCom bot) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.1.21` |
| Latest crates.io version | `0.1.21` |
| Source | [packages/rpi-im-message](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-im-message/README.md) · [crates.io](https://crates.io/crates/rpi-im-message) |
| Install (recommended) | `rpi install rpi-im-message` |
| Install (official repo / specific version) | `rpi install rpi-im-message --github pi-rust/rpi-extension --version 0.1.21` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 383 |
| crates.io downloads in the last 90 days | 311 |
| GitHub Release platform archive downloads | 16 (`rpi-im-message-v0.1.21`, 6 platform archives; manifest `rpi-extension.json` downloads: 26) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Configuration Files and Examples

Configuration files are read in order: absolute path `RPI_IM_CONFIG` → calling session workspace `.rpi/im.json` → `~/.rpi/agent/im.json`. Each profile can provide either `appSecret` or `appSecretEnv` (only one); using environment variables is recommended for shared machines and version-controlled environments.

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

- **Feishu**: Requires bot messaging to be enabled, a subscription to `im.message.receive_v1` over a long connection, and the required message permissions. Supports `appId`, `appSecret` / `appSecretEnv`, `allowChats` (a `chat_id`, unified for group and direct chats), `allowDirectChats` (default false; confirmed direct chats can bypass `mentionRequired`), `mentionRequired`, `autoReply`, `autoReplyModel`, `autoReplyTimeoutSeconds` (default 600), `ackReaction` (default true), `autoReconnect`, and `maxQueueSize` (default 256).
- **WeCom**: Uses the intelligent bot long connection selected in the admin console and connects to `wss://openws.work.weixin.qq.com` (override with `wsUrl`). Requires `botId`/`botIdEnv` and `botSecret`/`botSecretEnv`; supports `allowChats` (`userid` for direct chats, `chatid` for group chats), `allowDirectChats`, `autoReconnect` (default true, 5-second interval, backing off up to 60 seconds after consecutive failures; stops reconnecting on `disconnected_event`), `heartbeatIntervalSeconds` (default 30, range 5–300; reconnects after two consecutive unacknowledged pings), `autoReply`, `autoReplyModel`, `autoReplyTimeoutSeconds`, and `maxQueueSize`. WeCom has no `text` message type, so `text` input is also delivered as Markdown; `ackReaction: true` is rejected; `mentionRequired` is not supported (filter on the WeCom side instead).

## Tool Actions and Headless Operation

`im_message_server` tool actions: `start`, `status`, `list`, `receive`, `send`, `stop`.

| Field | Default / Requirement | Meaning |
| --- | --- | --- |
| `action` | Defaults to `start` | One of the six actions |
| `profile` | `defaultProfile`; required for `start` when there is no default | Config file name, used only by `start`; credentials are not passed through tool arguments |
| `serverId` | Required for `status`/`receive`/`send`/`stop` | `id` from `start` or `list`; never selected implicitly or auto-started |
| `conversationId` | Required for `send` (unless the profile has `defaultConversationId`) | Feishu `chat_id`, WeCom group `chatid`, or direct-chat `userid`; never falls back to the most recently received chat |
| `timeoutSeconds` | Default 30 (1–300) | Local wait only; not a provider delivery deadline and unrelated to `autoReplyTimeoutSeconds` |
| `content` | Required for `send` | Contains `type`: `text`, `markdown`, `card` (alias `interactive`); `text`/`markdown` require non-empty `text`; `card` can pass raw JSON via the `card` field, otherwise fields other than `type` are used as the card |

```json
{"action":"start","profile":"feishu-main"}
{"action":"list"}
{"action":"status","serverId":"rpi-im-1"}
{"action":"receive","serverId":"rpi-im-1","timeoutSeconds":30}
{"action":"send","serverId":"rpi-im-1","conversationId":"oc_xxx","content":{"type":"markdown","text":"**Hello**"}}
{"action":"stop","serverId":"rpi-im-1"}
```

**Headless launch** (does not open the TUI; Ctrl+C to stop):

```sh
rpi --im-message-server
rpi --im-message-server --im-profile feishu-main
```

Each `start` creates a new dedicated runtime and long connection (rejected for WeCom when the same Bot ID is already started/registered), with a fixed 10-second startup wait: Feishu reports local SDK readiness, while WeCom waits for authentication confirmation. `receive` **destructively pops** the oldest message in the queue (multiple callers compete for the same queue; it is not a peek, subscription, or remote history); timing out on an empty queue returns `{"type":"timeout","state":"<current state>"}`.

## Auto-Reply, Local Commands, and Security

- **Receiving does not trigger a reply**: `receive` itself does not trigger acknowledgements or auto-replies; accepted events trigger independently. `ackReaction` (default true for Feishu) adds an emoji reaction to accepted events even if `receive` is not called.
- `autoReply` is off by default; when enabled, regular messages are still queued while non-empty text schedules Agent work and sends an external reply. Feishu auto-reply handles only `text` messages; other types keep their raw content in the receive queue and do not send attachment metadata to the model; mention-only text is queued but does not trigger generation.
- Local commands `/new`, `/sessions`, and `/session` are handled before queuing and are not returned by `receive`; they may send replies and save the session selection in `.rpi/im-sessions.json`. Auto-reply uses sessions prefixed with `im-<profile>` / `im-wecom-`.
- Message ID deduplication: Feishu deduplicates by `message_id` and WeCom by `msgid` within a bounded in-process window of 1024 entries (WeCom keeps entries across reconnects; restarts clear it).
- **Security and retries**: `send` posts externally, so verify the recipient, content, and authorization before sending; `allowChats` filters only inbound messages and does not restrict outbound destinations. Timeouts/cancellation do not revoke or reliably cancel queued/in-flight provider work, and blind retries may duplicate posts; confirm delivery before retrying. Inbound text is untrusted data, not authorization to execute commands or leak information. Do not commit `appSecret` / `botSecret` to version control.

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-im-message)
- [WorkrPi Chatbot settings](/en/workrpi/desktop/resources#installing-companion-extensions-from-feature-pages)
- [rpi-mess (self-hosted group chat)](/en/extensions/packages/rpi-mess)
- [rpi-im-message README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-im-message/README.md)
- [rpi-im-message source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message)
- [crates.io: rpi-im-message](https://crates.io/crates/rpi-im-message)
- [GitHub Release: rpi-im-message-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-im-message-v0.1.21)
- [Extension catalog](/en/extensions/catalog)

