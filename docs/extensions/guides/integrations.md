---
description: "在 rpi 中连接或发布 MCP 服务，配置供应商、即时消息、语音、Office、Langfuse 和 A2A 等扩展。"
---

# 模型、消息与平台集成

## rpi-mcp-adapter

让 rpi 使用 MCP（Model Context Protocol）服务器。支持持久 stdio 和 Streamable HTTP。

### 配置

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

未指定 `configPath` 时的查找顺序：

1. `RPI_MCP_CONFIG`（相对路径基于宿主工作区）
2. agent `settings.json` 中的 `mcp.configPath`（相对该文件目录）
3. 宿主允许项目资源时的 `<workspace>/.rpi/mcp.json`，否则回退到 `RPI_CODING_AGENT_DIR/mcp.json` 或 `~/.rpi/agent/mcp.json`

在 WorkrPi 的「设置 → 集成 → 工具与 MCP → MCP 服务器」中也可以添加服务器，保存到 `~/.rpi/agent/mcp.json`。

### 工具

| 工具 | 作用 |
| --- | --- |
| `mcp_list` | 列出已配置服务器、探测状态或获取工具签名；`probe:false` 只读配置不启动进程 |
| `mcp_call` | 调用已知工具，保留文本、图片和结构化结果 |
| `mcp_forget` | 按服务器、URL 或工具名过期目录缓存 |
| `mcp_resource` | 列出、读取、订阅或取消订阅服务器资源 |
| `mcp_request` | 发送原始 HTTP JSON-RPC 请求，用于兼容/诊断；不管理初始化 |

常用参数：`server` 或 `url`、`configPath`、`timeoutSeconds`（1–300，默认 60）、`tool`、`arguments`。每个服务器可设置 `timeout`（默认 60）和 `startupTimeout`（默认 15）。`toolPolicy` 可声明 `readOnly` 白名单和 `deny` 拒绝列表，`preset: "database"` 为数据库服务器提供默认限制。

订阅的资源更新会在下一个回合边界（`TurnEnd`）作为消息显示；更新按会话隔离。

### 安全

- 只使用受信任配置和端点：stdio 命令以本机权限执行，HTTP 目标可收到配置的请求头。
- 超时或取消不代表写操作没有发生；不要盲目重试结果不确定的调用。
- 远程工具输出与资源是不可信数据。

详细安装、编译与限制见 [扩展目录](/extensions/packages/rpi-mcp-adapter) 和包 README。

## rpi-mcp-server

把 rpi 发布为 MCP 服务器，与 `rpi-mcp-adapter` 方向相反。

```sh
rpi install rpi-mcp-server --github pi-rust/rpi-extension --version 0.1.11
rpi --mcp                                     # stdio（原生扩展入口）
rpi-mcp-bridge --cwd /path/to/workspace       # 推荐的 stdio 入口
rpi-mcp-bridge --http 127.0.0.1:8080          # Streamable HTTP，端点 /mcp
```

客户端配置示例：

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

| 传输 | 入口 |
| --- | --- |
| stdio | `rpi-mcp-bridge`（推荐）或 `rpi --mcp` |
| Streamable HTTP | `rpi-mcp-bridge --http <ADDR>`，`POST /mcp` |
| WebSocket（私有） | `--http` 监听上的 `GET /mcp/ws` |

客户端可用工具：`rpi_prompt`、`rpi_state`、`rpi_available_models`、`rpi_thinking_levels`、`rpi_set_model`、`rpi_set_thinking_level`、`rpi_compact`、`rpi_abort`。资源：`rpi://session/transcript`（Markdown）和 `rpi://session/state`（JSON），支持 `resources/subscribe`。

安全与限制：

- 提示词以工作区权限运行工具；MCP 客户端的审批 UI 不会自动保护你。
- 原生权限对话框在客户端声明 `elicitation` 时转为 MCP 请求，否则视为拒绝并记入 `deniedApprovals`；`--bypass` 只应在接受无人值守执行时使用。
- stdio 不需要认证：能启动 bridge 的调用方即被信任。HTTP 默认只在回环；非回环绑定必须 `--token`，并检查 Origin/Host（可用 `--allow-origin` 放行）。无 TLS/OAuth，请放在代理后或保持本地。
- 限制：帧/请求体/WebSocket 消息 16 MiB、并发 `tools/call` 16、默认 HTTP 会话 8、每流保留 512 个 SSE 事件、模型可见文本每结果 256 KiB、每请求 600 秒。

## rpi-im-message

飞书/Lark 与企业微信的机器人集成。使用官方 WebSocket 长连接，不需要公网回调地址。

### 配置

配置文件按顺序读取：绝对路径 `RPI_IM_CONFIG` → 工作区 `.rpi/im.json` → `~/.rpi/agent/im.json`。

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

- 飞书应用需启用机器人消息，订阅 `im.message.receive_v1` 长连接并授予消息权限。
- 企业微信使用管理后台选择智能机器人长连接；`allowChats` 对群使用 `chatid`，对单聊使用 `userid`。
- `autoReply` 默认关闭；开启后普通消息仍会进入队列，同时非空文本会触发 Agent 自动回复。
- `RPI_IM_CONFIG` 优先于项目配置和用户配置；凭据建议放环境变量，不要提交 `appSecret` / `botSecret`。
- `/new`、`/sessions`、`/session` 是本地命令，在入队前处理。

### 工具与无头运行

`im_message_server` 工具支持 `start`、`status`、`list`、`receive`、`send`、`stop`：

```json
{"action":"start","profile":"feishu-main"}
{"action":"list"}
{"action":"receive","serverId":"rpi-im-1","timeoutSeconds":30}
{"action":"send","serverId":"rpi-im-1","conversationId":"oc_xxx","content":{"type":"markdown","text":"**Hello**"}}
{"action":"stop","serverId":"rpi-im-1"}
```

无头运行（不打开 TUI）：

```sh
rpi --im-message-server
rpi --im-message-server --im-profile feishu-main
```

`receive` 会从队列中弹出最旧的一条消息（破坏性消费）；发送前核对目的地和内容；超时不代表未发送，重试前先确认送达。

## rpi-provider

一个扩展注册多个推理供应商，并为宿主的 OpenAI Responses 供应商增加浏览器登录。使用 `/providers` 查看 ID、维护者与协议。

| Provider ID | 示例模型/目录 | 认证 |
| --- | --- | --- |
| `github-copilot` | `gpt-5-mini` | GitHub.com 设备授权 |
| `deepseek` | `deepseek-v4-pro`、`deepseek-flash` | `DEEPSEEK_API_KEY` 或宿主凭据 |
| `openrouter` | `openrouter/auto` | 浏览器授权或 `OPENROUTER_API_KEY` |
| `opencode-go` | 33 个模型 | OpenCode Console 授权或 `OPENCODE_API_KEY` |
| `llama-cpp` | `local` | 无需认证或 `LLAMA_CPP_API_KEY` |
| `proxy` | `default` | 无需认证或 `PROXY_API_KEY` |
| `antigravity` | 6 个模型 | 仅 OAuth |
| `openai-codex` | 多个模型 | 仅 OAuth |

```sh
rpi install rpi-provider --github pi-rust/rpi-extension --version 0.1.17
rpi --list-models
rpi auth login --provider deepseek
rpi auth check --provider deepseek --json
rpi --provider deepseek --model deepseek-flash
rpi --provider llama-cpp --model local --base-url http://localhost:8080/v1
```

- 凭据解析顺序：`--api-key` → `auth.json` → `models.json` → 供应商环境变量。
- OAuth 交换在宿主侧完成；再次登录会替换该 Provider ID 的已保存凭据。
- 从旧 `rpi-providers` 迁移：先卸载旧包，再安装 `rpi-provider`；已有配置和凭据保留。
- Antigravity 登录需要环境或构建提供 `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` / `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET`。

WorkrPi 用户也可以在「设置 → 模型 → 添加供应商」中使用这些供应商，无需手动安装扩展。

## rpi-voice

在现有会话上叠加语音输入和语音回复，文字对话保持原样。

### 命令

| 命令 | 作用 |
| --- | --- |
| `/voice` | 录音 → 转写 → 放入可编辑草稿 |
| `/voice auto [on|off]` | 连续语音对话：回复后继续监听 |
| `/voice on` / `/voice off` | 开启/关闭自动朗读回复 |
| `/voice ptt [on|off]` | 按键说话（默认空格键），松开后录音并发送 |
| `/voice stop` | 停止正在朗读的回复 |
| `/voice output [draft|send]` | 转写结果放入草稿或直接发送 |
| `/voice status` | 自动朗读状态、当前声音、录音/播放、STT 状态 |
| `/voice set <name>` | 设置当前会话的 TTS 声音 |
| `/voice model [download]` | 查看或预下载离线 STT 模型 |
| `/pet [auto|quiet|off|focus|work|cat|bunny|name <名字>|status|help]` | 可选宠物面板与连续语音模式 |

### 环境变量

| 变量 | 默认 | 用途 |
| --- | --- | --- |
| `RPI_VOICE` | `zh-CN-XiaoxiaoNeural` | TTS 声音名称 |
| `RPI_VOICE_AUTO_TTS` | `off` | 设为 `on` 自动朗读助手回复 |
| `RPI_STT_ENGINE` | `local` | `local`（SenseVoice）、`auto`、`api` |
| `RPI_STT_MODEL_DIR` | `~/.rpi/agent/models/sense-voice` | 离线模型目录 |
| `RPI_STT_API_BASE` / `RPI_STT_API_KEY` / `RPI_STT_MODEL` | OpenAI 兼容端点 / — / `whisper-1` | `api` 后端配置 |
| `RPI_VOICE_RECORD_MS` | `20000` | 单次录音硬上限 |
| `RPI_VOICE_SILENCE_MS` | `1200` | 尾部静音自动停止 |
| `RPI_VOICE_PTT_KEY` | `space` | 按键说话的键 |
| `RPI_VOICE_INPUT_DEVICE` / `RPI_VOICE_INPUT_GAIN` | 系统默认 / 1.0 | 输入设备过滤与增益 |

默认构建包含 SenseVoice 离线模型（中文、英文、日文、韩文、粤语，自动检测语言与标点）；首次使用时自动下载约 240 MB 模型，也可 `/voice model download` 预取。API 转写会把 WAV 上传到配置的端点；TTS 播放会把回复文本发送给 Microsoft。

## rpi-office

读写当前打开的 Excel、Word 和 PowerPoint 文档，通过 pi-for-office 任务窗格加载项与本地回环 WebSocket 桥接。

### 使用

1. 单独安装或旁加载 [pi-for-office](https://github.com/dieuluucanh/pi-for-office) 加载项。
2. 运行 `rpi install rpi-office --github pi-rust/rpi-extension --version 0.1.4` 并重启 rpi。
3. 在 rpi 会话中运行 `/office connect`（默认端口 38617）。
4. 在 Office 任务窗格「Settings → Connections → Local Pi agent」填入该端口。
5. 用 `curl http://127.0.0.1:38617/health` 检查监听器和已连接窗格。

```text
/office                  查看状态
/office connect [port]   启动桥接
/office close            停止并断开
/office restart [port]   重启
/office-tools            查看已注册工具及启用状态
```

配置：`--office-bridge-port` / `RPI_OFFICE_BRIDGE_PORT`（默认 38617）；`--office-bridge-autostart` / `RPI_OFFICE_BRIDGE_AUTOSTART`；`RPI_OFFICE_BRIDGE_ALLOWED_ORIGINS`。

工具涵盖 Excel（读取、写入、公式、搜索、结构修改、格式、条件格式、图表、依赖追踪、批注等）、Word（读取、插入与替换文本、格式、表格、分页、图片、链接）和 PowerPoint（读取、添加幻灯片、文本框、格式化）。文档参数支持 ID、唯一名称或 `"active"`。调用超时 120 秒；结果文本截断到 50,000 字符。

## rpi-langfuse

把会话、模型、工具、轮次和压缩事件上报 Langfuse（OTLP over HTTP JSON）。

```sh
rpi install rpi-langfuse --github pi-rust/rpi-extension --version 0.4.11
export LANGFUSE_PUBLIC_KEY='<public-key>'
export LANGFUSE_SECRET_KEY='<secret-key>'
export LANGFUSE_BASE_URL=https://cloud.langfuse.com   # 可选
```

也可以把 `baseUrl`、`publicKey`、`secretKey` 写入 `.rpi/langfuse.json` 或 `~/.rpi/agent/langfuse.json`；`RPI_LANGFUSE_CONFIG` 可指定绝对路径配置文件。环境变量优先。`LANGFUSE_TRACING_ENABLED=false` 关闭追踪与手动工具。

工具：`langfuse_score`（对 trace/observation 评分或列出一页评分）、`langfuse_prompt`（按名称读取或创建激活版本）、`langfuse_trace`（读取 trace 的观察或一页根观察）。每次调用只发一次 HTTP 请求；写入超时后先核对远端状态再重试。

## rpi-node

节点生命周期与发现能力，由 WorkrPi 用于本机协同。

```sh
rpi --node
rpi --node=discovery
rpi --node=help
```

| 模式 | 作用 |
| --- | --- |
| `--node=discovery` | 通过 stdio 发送一个 `node_ready` JSONL 帧并运行到 stdin 关闭；节点 ID 保存在 `~/.rpi/agent/node/identity.json` |
| `--node=browse` | 浏览一次 `_rpi-node._tcp.local.` 并输出 `node_browse` 帧 |
| `--node=connect` | 从环境变量读取目标主机/端口，在本地回环启动 SOCKS5 代理（远程 DNS，用户名 `work`） |
| `--node=service` | 监督 `RPI_NODE_SERVICE_EXECUTABLE` 指向的受信任服务程序，转发就绪帧并在退出时清理 |

其他服务模式（`--http`、`--mcp`、`--acp`）需要单独进程，因为节点模式独占 stdio。

## rpi-mess

自托管群聊，让多个人与 rpi Agent 在房间里协作。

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

- `rpi-mess serve` 拥有回环 HTTP 监听、成员校验和 SQLite 房间历史。
- `rpi-mess agent` 作为 Agent 成员通过保存的成员身份启动原生运行。
- 插件提供 `/mess` 命令（`discover`、`join`、`rooms`、`watch`、`say`、`@Name`、`task`、`tasks` 等）、`mess_read` / `mess_send` 工具和房间侧栏。
- 状态目录默认 `~/.rpi/mess`（`RPI_MESS_STATE_DIR`）；邀请默认 1 小时过期；`--db` 可指定数据库。
- 用不同状态目录可在同一台机器模拟多个客户端。

## rpi-a2a

通过 A2A 1.0 JSON-RPC 提供文本任务，每个任务使用隔离的临时工作区与精确资源选择（无工具、无技能、无扩展）。

```sh
export RPI_A2A_TOKEN=<private-bearer-token>
export RPI_A2A_PROVIDER=anthropic
export RPI_A2A_MODEL=claude-sonnet-4-5
rpi --a2a
```

默认监听 `127.0.0.1:17841`，Agent Card 位于 `/.well-known/agent-card.json`，任务端点为 `/a2a`：

```sh
curl -fsS http://127.0.0.1:17841/a2a \
  -H "Authorization: Bearer $RPI_A2A_TOKEN" \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"Explain what a task lease does."}]},"configuration":{"returnImmediately":true}}}'
```

- 最多 4 个并发工作者；启动后每个工作者有 90 秒原生运行时间。
- 保留 256 条任务记录；相同 `messageId` 与文本可幂等重取，不同文本冲突；重启清空记录。
- `RPI_A2A_LISTEN` 改监听地址；远程调用请放在 HTTPS 反向代理后并设置 `RPI_A2A_ORIGIN`。
- `--a2a` 需要单独运行，不能与 `--acp`、`--http`、`--mcp`、`--server`、`--webui` 等同时使用。

## 相关阅读

- [rpi 配置与模型](/rpi/configuration)
- [WorkrPi 聊天机器人配置](/workrpi/desktop/resources)
- [扩展目录](./../catalog.md)
