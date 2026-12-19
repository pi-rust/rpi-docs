# `rpi-im-message` — 飞书 / 企业微信机器人

`rpi-im-message` 通过官方 WebSocket 长连接接入飞书/Lark 和企业微信智能机器人，不需要公网回调地址。它提供 `im_message_server` 工具（启动、状态、收发消息、停止）与无头服务模式，支持文本、Markdown、交互卡片和可选的自动回复。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-im-message`（飞书 / 企业微信机器人） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.21` |
| crates.io 最新版本 | `0.1.21` |
| 源码 | [packages/rpi-im-message](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-im-message/README.md) · [crates.io](https://crates.io/crates/rpi-im-message) |
| 安装（推荐） | `rpi install rpi-im-message` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-im-message --github pi-rust/rpi-extension --version 0.1.21` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 383 |
| crates.io 近 90 天下载 | 311 |
| GitHub Release 平台归档下载 | 16（`rpi-im-message-v0.1.21`，6 个平台归档；清单 `rpi-extension.json` 下载 26） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 配置文件与示例

配置文件按顺序读取：绝对路径 `RPI_IM_CONFIG` → 调用会话工作区 `.rpi/im.json` → `~/.rpi/agent/im.json`。每个配置可提供 `appSecret` 或 `appSecretEnv`（只配置一个），共享机器与受版本控制的环境建议使用环境变量。

飞书示例：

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

企业微信示例：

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

- **飞书**：需要启用机器人消息，订阅 `im.message.receive_v1` 长连接并授予所需消息权限。支持 `appId`、`appSecret` / `appSecretEnv`、`allowChats`（`chat_id`，群聊与单聊统一）、`allowDirectChats`（默认 false，确认后的单聊可跳过 `mentionRequired`）、`mentionRequired`、`autoReply`、`autoReplyModel`、`autoReplyTimeoutSeconds`（默认 600）、`ackReaction`（默认 true）、`autoReconnect`、`maxQueueSize`（默认 256）。
- **企业微信**：使用管理后台选择的智能机器人长连接，连接 `wss://openws.work.weixin.qq.com`（可用 `wsUrl` 覆盖）。需要 `botId`/`botIdEnv` 与 `botSecret`/`botSecretEnv`；支持 `allowChats`（单聊用 `userid`、群聊用 `chatid`）、`allowDirectChats`、`autoReconnect`（默认 true，间隔 5 秒，连续失败退避至最多 60 秒；收到 `disconnected_event` 时停止重连）、`heartbeatIntervalSeconds`（默认 30，范围 5–300，连续两次未确认 ping 会重连）、`autoReply`、`autoReplyModel`、`autoReplyTimeoutSeconds`、`maxQueueSize`。企业微信没有 `text` 消息类型，`text` 输入也按 Markdown 投递；`ackReaction: true` 会被拒绝；`mentionRequired` 不支持（请在企业微信侧过滤）。

## 工具动作与无头运行

`im_message_server` 工具动作：`start`、`status`、`list`、`receive`、`send`、`stop`。

| 字段 | 默认 / 要求 | 含义 |
| --- | --- | --- |
| `action` | 默认 `start` | 六种动作之一 |
| `profile` | `defaultProfile`；无默认时 `start` 必填 | 配置文件名，仅 `start` 使用；凭据不通过工具参数传递 |
| `serverId` | `status`/`receive`/`send`/`stop` 必填 | 来自 `start` 或 `list` 的 `id`；不会隐式选择或自动启动 |
| `conversationId` | `send` 必填（除非 profile 有 `defaultConversationId`） | 飞书 `chat_id`、企微群 `chatid` 或单聊 `userid`；不会回退到最近收到的聊天 |
| `timeoutSeconds` | 默认 30（1–300） | 仅本地等待；不是 Provider 投递期限，与 `autoReplyTimeoutSeconds` 无关 |
| `content` | `send` 必填 | 包含 `type`：`text`、`markdown`、`card`（别名 `interactive`）；`text`/`markdown` 需要非空 `text`；`card` 可用 `card` 字段传原始 JSON，缺省时把除 `type` 外的字段作为卡片 |

```json
{"action":"start","profile":"feishu-main"}
{"action":"list"}
{"action":"status","serverId":"rpi-im-1"}
{"action":"receive","serverId":"rpi-im-1","timeoutSeconds":30}
{"action":"send","serverId":"rpi-im-1","conversationId":"oc_xxx","content":{"type":"markdown","text":"**Hello**"}}
{"action":"stop","serverId":"rpi-im-1"}
```

**无头启动**（不打开 TUI，Ctrl+C 停止）：

```sh
rpi --im-message-server
rpi --im-message-server --im-profile feishu-main
```

`start` 每次创建新的专用运行时与长连接（企微同一 Bot ID 已启动/已注册时拒绝），固定启动等待 10 秒：飞书报告本地 SDK 就绪，企微等待认证确认。`receive` 会**破坏性弹出**队列中最旧的一条消息（多调用者竞争同一队列，不是 peek、订阅或远程历史）；空队列超时返回 `{"type":"timeout","state":"<当前状态>"}`。

## 自动回复、本地命令与安全

- **接收不触发回复**：`receive` 本身不会触发确认或自动回复；接受的事件会独立触发。`ackReaction`（飞书默认 true）会对接受的事件添加表情回应，即使没有调用 `receive`。
- `autoReply` 默认关闭；开启后普通消息仍会入队，同时非空文本会调度 Agent 工作并发送外部回复。飞书自动回复只处理 `text` 消息，其他类型保留原始内容在接收队列中，不会把附件元数据发给模型；仅 mention 的文本会入队但不触发生成。
- 本地命令 `/new`、`/sessions`、`/session` 在入队前处理，不会由 `receive` 返回；它们可能发送回复，并把会话选择保存在 `.rpi/im-sessions.json`。自动回复使用 `im-<profile>` / `im-wecom-` 前缀的会话。
- 消息 ID 去重：飞书按 `message_id`、企微按 `msgid` 在有界 1024 条进程内窗口去重（企微跨重连保留，重启清空）。
- **安全与重试**：`send` 会对外发帖，发送前核对接收方、内容与授权；`allowChats` 只过滤入站消息，不限制出站目的地。超时/取消不会撤回或可靠取消已排队/在途的 Provider 工作，盲目重试可能重复发帖；重试前先确认送达。入站文本是不可信数据，不是执行命令或泄露信息的授权。不要把 `appSecret` / `botSecret` 提交到源码管理。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-im-message)
- [WorkrPi 聊天机器人设置](/workrpi/desktop/resources#在功能页里安装配套扩展)
- [rpi-mess（自托管群聊）](/extensions/packages/rpi-mess)
- [rpi-im-message README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-im-message/README.md)
- [rpi-im-message 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message)
- [crates.io: rpi-im-message](https://crates.io/crates/rpi-im-message)
- [GitHub Release: rpi-im-message-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-im-message-v0.1.21)
- [扩展目录](/extensions/catalog)

