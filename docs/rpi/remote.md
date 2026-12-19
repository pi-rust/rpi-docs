# 远程模式

rpi 可以把 Agent 运行在一个**无头服务端**，再从另一个进程的 TUI 远程驱动。客户端只负责输入和显示，不加载本地 Provider、工具、扩展或会话文件。

## 快速开始

```sh
# 服务端：不启动 TUI，启动时打印 token
rpi --server --port 9899

# 客户端：远程 TUI
rpi --connect 127.0.0.1:9899 --token <token>

# 或通过环境变量提供 token
export RPI_SERVER_TOKEN=<token>
rpi --connect 127.0.0.1:9899
```

服务端只监听 TCP。每个 `start_session` 会启动一个 `rpi --mode rpc` 子进程真正执行 Agent 循环。

### 服务端参数

| 参数 | 说明 |
| --- | --- |
| `--server` | 进入无头服务端模式 |
| `--port <n>` | 监听端口，默认 `9800` |
| `--bind <ip>` | 监听地址，默认 `127.0.0.1` |
| `--token <t>` | 指定认证 token；默认随机生成 32 位十六进制 |
| `--no-token` | 关闭认证，仅限可信本地环境 |

启动日志示例：

```text
rpi-server listening on 127.0.0.1:9899
token: <generated-token>
```

### 客户端参数

| 参数 | 说明 |
| --- | --- |
| `--connect <host:port>` | 连接服务端并进入远程 TUI |
| `--token <t>` | 认证 token；缺省时使用环境变量 `RPI_SERVER_TOKEN` |

`--token` 优先于环境变量；空或纯空白的环境变量会被忽略。`--connect` 在启动早期被拦截，直接跳过 Provider、harness、会话和扩展的全部本地构建。

## 认证

服务端启用 token（默认）时，客户端必须在任何其他请求之前完成认证：

1. 发送 `{"jsonrpc":"2.0","id":1,"method":"authenticate","params":{"token":"<服务端启动时打印的 token>"}}`
2. 匹配返回 `{"result":{"authenticated":true}}`，之后可正常调用其他方法。
3. 不匹配返回 `{"error":{"code":-32001,"message":"invalid token"}}` 并断开连接。
4. 未认证调用其他方法（包括 `subscribe`）返回 `authentication required`。

`--no-token` 启动的服务端不校验 token。

## 外层协议：JSON-RPC（TCP）

每行一个 JSON 对象。

| 方法 | 参数 | 结果 |
| --- | --- | --- |
| `authenticate` | `{token}` | `{authenticated:true}`；失败 `-32001` |
| `start_session` | `{}` | `{sessionId, session}`，启动 `rpi --mode rpc` 子进程 |
| `subscribe` | `{sessionId}` | `{subscriptionId, sessionId, status:"subscribed"}` |
| `send` | `{sessionId, command}` | `{sessionId, status:"sent"}`，把命令写入子进程 stdin |
| `stop_session` | `{sessionId}` | `{sessionId, status:"stopped"}` |
| `list_sessions` / `server_status` / `ping` | — | 会话列表 / 服务端信息 / `{type:"pong"}` |

订阅后服务端推送事件：

```json
{"jsonrpc":"2.0","method":"event","params":{"subscriptionId":7,"event":{ }}}
```

## 内层协议：`--mode rpc` 的 JSONL

子进程 stdout 每行是以下之一：

- `{"type":"ready"}`：就绪标记
- 生命周期事件：`agent_start`、`agent_end`、`retry_scheduled`、`turn_start`、`turn_end`、`message_start`、`message_update`（含 `eventType`、`delta`、`contentIndex` 便捷字段）、`message_end`、`tool_execution_start`、`tool_execution_update`、`tool_execution_end`
- 命令响应：`{"type":"response","id":<请求 id>,"status":"ok"|"error","result":<结果>|"error":<错误>}`

客户端可发送的命令（`RemoteCommand`）：`prompt`、`abort`、`get_state`、`set_model`、`set_thinking_level`、`set_active_tools`、`ping`、`stop`。

### 消息更新模式

新版 `--mode rpc` 默认使用 `compact-deltas`：

```sh
rpi --mode rpc                                      # 默认 compact-deltas
rpi --mode rpc --rpc-message-updates=compact-deltas # 显式选择
rpi --mode rpc --rpc-message-updates=snapshot       # 迁移期临时回退
```

模式在进程启动时固定，不能在运行中的会话内切换。`ready` 会声明：

```json
{"type":"ready","semantics":{"messageUpdates":"compact-deltas"}}
```

旧版本缺少 `semantics.messageUpdates` 时按 `snapshot` 理解。

在 compact 模式下，`text_delta`、`thinking_delta`、`toolcall_delta` 类型的 `message_update` 不再重复携带顶层 `message` 和 `assistantMessageEvent.partial`：

```json
{"type":"message_update","assistantMessageEvent":{"type":"text_delta","contentIndex":0,"delta":"你好"},"eventType":"text_delta","contentIndex":0,"delta":"你好"}
```

客户端应按 `contentIndex` 累积内容，不要在更新已带累计快照时再次追加。结构性 start/end 更新仍保留快照；工具最终 payload 和 `message_end` 是权威数据。

推荐升级顺序：先升级同时兼容两种格式的客户端和 `rpi-extension` 适配器，再把 CLI 升级到默认 compact 的版本。

## 远程 TUI 命令

| 命令 | 作用 |
| --- | --- |
| 直接文本 + `Enter` | 发送 prompt，流式显示回复、思考和工具 |
| `/abort` | 中断当前运行 |
| `/state` | 刷新 `get_state`（模型、思考等级、工具） |
| `/model <id>` | 切换模型 |
| `/thinking <level>` | 设置思考等级（`off`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max` 或模型声明的原生档位） |
| `/tools` | 显示当前启用的工具 |
| `/help` | 命令帮助 |
| `/exit`、`/quit`、`/q` | 退出 |
| `Ctrl+C` | 运行中中断；空闲时退出 |

以下命令依赖本地 harness 状态，在远程模式下不可用并会提示「不支持」：

`/tree`、`/fork`、`/switch`、`/export`、`/name`、`/reload`。

## 限制

- `start_session` 使用**服务端进程的默认参数**（Provider、模型、工具来自服务端启动配置）；客户端可在会话内用 `/model`、`/thinking`、`/tools` 调整。
- 客户端不做本地会话持久化；会话文件保存在服务端。
- TUI 需要真实终端（alt-screen）；非 TTY 环境下 `--connect` 会在认证或握手阶段返回错误。
- 远程模式只提供终端协议。程序化会话管理和事件订阅也可以使用 `rpi-server` 扩展或 HTTP API，见[rpi-server 详解](/extensions/packages/rpi-server)。

## 测试与排查

- 服务端是否启动：进程输出中应包含监听地址和 token。
- 客户端认证：确认 `--token` 或 `RPI_SERVER_TOKEN` 与服务端一致。
- 网络与地址：默认只监听 `127.0.0.1`；跨机访问需显式 `--bind` 并注意防火墙与 token 保护。
- 协议升级：旧客户端无法理解 `compact-deltas` 时，可在服务端子进程启动时显式传 `snapshot`，或升级客户端。
