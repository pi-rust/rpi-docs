# rpi-server 远程会话与 RPC 服务

`rpi-server` 扩展负责监听网络、认证客户端、管理子进程和转发事件。**只想从另一台电脑操作项目？** 按[远程终端指南](/extensions/guides/remote)安装扩展并连接。下文面向要配置服务、调用工具或编写客户端的读者。

| 层次 | 谁负责 | 何时发生 |
| --- | --- | --- |
| 监听器 | `rpi-server` 扩展 | `rpi --server` 启动会话并触发扩展，或由 `rpc_server` 工具创建 |
| 远程终端 | rpi 自带的 `--connect` 客户端 | 通过 TCP 连接，显示远端输出并转发用户输入 |
| Agent 执行 | 服务端的 `rpi --mode rpc` 子进程 | 每次 `start_session` 启动一个独立进程，使用服务端项目、模型和工具 |

## 启动监听器与选择传输 {#transport}

先在服务端[配置模型](/rpi/configuration)并运行 `rpi install rpi-server --github pi-rust/rpi-extension`。选择下表中的一种方式启动，保持服务端进程运行。启动成功后检查输出中的 `address`、`transport` 和 `state`。

| 场景 | 启动方式 | 客户端如何发送消息 |
| --- | --- | --- |
| 远程终端、命令行脚本 | `rpi --server` | 默认 `127.0.0.1:9800`，TCP 每行一个 JSON 对象，行尾为换行符 |
| 本机 WebSocket 调试 | `rpi --server --server-ws --port 9801` | 连接 `ws://127.0.0.1:9801/`，每个文本帧一个 JSON 对象 |
| 加密的 WebSocket 服务 | `--server-ws` 加证书链和私钥，见下节 | 连接证书所覆盖的 `wss://` 地址，握手后按 WS 格式发送 |

三种传输共用 JSON-RPC 2.0 方法。`--bind` 选择监听地址，`--port` 选择端口。TCP 和 WS 都以明文传输令牌与内容。远程终端仅支持 TCP，跨机器时使用 [SSH 转发](/extensions/guides/remote#ssh)。若需要 HTTP 请求与服务器推送事件（SSE），请使用 [rpi-http](/extensions/packages/rpi-http)。

默认自动生成令牌。`--token` 可以指定令牌，`--no-token` 关闭认证。建议保留自动生成的令牌。启动日志、工具的 `start`、`status`、`list` 和协议的 `server_status` 都可能包含明文令牌，分享前须脱敏。监听器允许持有令牌的人启动具有宿主权限的进程。

### WSS 与双向 TLS {#tls}

下面的命令在回环地址启动 WSS。把示例路径换成实际 PEM 文件。客户端连接时使用与证书匹配、能解析到该监听器的主机名或 IP。

```sh
rpi --server --server-ws --port 9802 \
  --server-tls-cert /etc/rpi/chain.pem \
  --server-tls-key /etc/rpi/key.pem
```

- 文件必须可读，证书链和私钥必须匹配。缺少任一文件、格式错误或未启用 `--server-ws` 时，TLS 配置会导致启动失败。通过工具配置时，`tlsCert`、`tlsKey` 和 `tlsClientCa` 只适用于 `transport: "wss"`。
- 追加 `--server-tls-client-ca /etc/rpi/client-ca.pem` 后，每个客户端都必须提供受该 CA 信任的证书。双向 TLS（mTLS）校验连接身份。令牌认证仍独立生效。
- `0.3.15` 的 `rpc_client` 使用 `webpki_roots` 内置公共根证书，未提供客户端证书参数。私有 CA、自签名证书或 mTLS 场景应使用支持相应信任配置和客户端证书的外部客户端。
- 监听器在接受新连接时检查文件修改时间，检查间隔至少 10 秒。替换证书、私钥或客户端 CA 后用新连接验证。现有连接保持原握手状态，重载失败时继续使用上一次有效配置。

## 在已有会话中使用工具 {#tools}

### 用 rpc_server 创建监听器

以下示例均为工具输入，每次提交一个 JSON 对象。为避免与默认监听器冲突，示例使用 `9803`。`start` 只启动监听器。下例为将来的子会话关闭持久化并显式关闭自动批准。

```json
{"action":"start","transport":"tcp","bind":"127.0.0.1","port":9803,"noSession":true,"approve":false}
```

保存返回的 `id`。下文用 `rpi-rpc-1` 代表本次监听器，用 `session-1` 代表后续创建的子进程。实际调用时分别换成返回值。

| `rpc_server` 启动字段 | 含义与约束 |
| --- | --- |
| `action`、`bind`、`port`、`transport` | 省略 `action` 会新建监听器。默认 `tcp`、`127.0.0.1:9800`。可选 `ws`、`wss`。避免端口 `0`，当前注册地址会保留 `:0` |
| `token`、`noToken` | 空令牌或省略时自动生成。`noToken: true` 覆盖令牌并禁用认证 |
| `provider`、`model`、`baseUrl`、`thinking` | 子进程的模型供应商、模型、供应商接口地址和思考等级。`baseUrl` 指向模型服务 |
| `name`、`systemPrompt`、`appendSystemPrompt` | 会话名、系统提示和要追加的提示数组。参数可能出现在进程列表中，请勿放密钥 |
| `tools`、`excludeTools`、`extension`、`extensionsDir`、`skill`、`promptTemplate` | 工具允许或排除列表和要加载的资源。以上数组及 `appendSystemPrompt` 每项非空，每个数组最多 128 项 |
| `session`、`sessionId`、`sessionDir`、`noSession` | 选择持久会话及目录。前两个键互斥，且都与 `noSession: true` 冲突，即使值是 `null` 也算传入 |
| `noTools`、`noBuiltinTools`、`noSkills`、`noPromptTemplates`、`noContextFiles`、`noExtensions` | 值为 `true` 时向子进程传递对应的禁用开关 |
| `enablePiPackages`、`offline`、`headless`、`approve` | 选择资源加载、离线启动、无界面运行和批准行为。省略 `approve` 沿用子进程默认设置，`true` 自动批准，`false` 禁用自动批准。`offline` 不会隔离网络 |
| `rpcMessageUpdates` | 设置后续子进程的[消息更新模式](#events) |

启动设置在创建监听器时保存。`start_session` 忽略 `params`，未设置的选项由子进程自行解析。通过 `rpi --server` 启动时，也不要假定父进程的模型、工具与批准选项会自动传给子进程。

### 用 rpc_client 管理子会话

`rpc_client` 只接受**当前扩展进程内**登记的 `serverId`。每次调用都建立新连接，按监听器记录选择传输并自动认证。要连接另一台机器，请使用[终端客户端](/extensions/guides/remote)或下文的网络协议。

1. 调用 `rpc_client` 创建子会话。先检查 `result.error`，成功后读取 `result.result.sessionId`。

```json
{"serverId":"rpi-rpc-1","method":"start_session","params":{}}
```

2. 用 `list_sessions` 核对返回的会话。需要接收事件时，先在一个并发调用中启动下面的订阅，另一个调用再发送命令。若调用只能串行执行，使用下方的[单连接 Python 示例](#python)以免错过事件。

```json
{"serverId":"rpi-rpc-1","method":"subscribe","params":{"sessionId":"session-1"},"subscribe":true,"timeoutSeconds":30}
```

```json
{"serverId":"rpi-rpc-1","method":"send","params":{"sessionId":"session-1","command":{"id":"check-1","type":"get_state"}}}
```

`method: "subscribe"` 建立订阅，顶层 `subscribe: true` 让工具收集确认和通知，返回 `events` 与 `eventCount`。`timeoutSeconds` 默认 30，可设为 1 至 300 秒。外层超时包含连接和认证时间，可能收不到已收集的部分事件。取消或超时后先查实际状态，避免重复创建会话或发送命令。

3. 用 `rpc_client` 停止自己创建的子会话。再用 `rpc_server` 查询监听器或停止它。`stop` 会影响该监听器管理的全部子进程。

```json
{"serverId":"rpi-rpc-1","method":"stop_session","params":{"sessionId":"session-1"}}
```

```json
{"action":"status","id":"rpi-rpc-1"}
```

```json
{"action":"stop","id":"rpi-rpc-1"}
```

忘记监听器 ID 时，调用 `rpc_server` 并传入 `{"action":"list"}`。宿主会话退出时也会尝试清理。在 `stop` 超时后，还应检查进程和端口是否已释放。

## JSON-RPC 连接与会话协议 {#protocol}

外层请求的 `id` 匹配监听器应答，内层 `command.id` 匹配子进程的命令响应。`sessionId` 标识运行中的子进程，`subscriptionId` 只在建立订阅的连接内有效。请区分这些值与 `rpc_server` 返回的监听器 `id` 和原生持久会话 ID。

| 方法 | `params` 中的字段 | 结果与处理方式 |
| --- | --- | --- |
| `authenticate` | `token` | 默认每条新连接首先认证。成功返回 `authenticated: true`。未认证或令牌错误返回 `-32001`，令牌错误时断开连接 |
| `ping` | 无 | `type: "pong"` 说明监听器能处理请求，模型仍需单独验证 |
| `start_session` | 忽略 | 新建子进程，返回 `sessionId` 和 `session` |
| `subscribe` | `sessionId` | 等待 `status: "subscribed"` 和 `subscriptionId`，然后再发送命令 |
| `send` | `sessionId`、`command` | `status: "sent"` 仅表示写入子进程标准输入。实际结果来自事件流 |
| `unsubscribe` | `subscriptionId` | 在原连接上释放订阅，返回 `unsubscribed: true`。未知编号返回 `-32000` |
| `list_sessions` | 无 | 返回当前子会话数组，用 `id`、`pid`、`state` 核对进程 |
| `stop_session` | `sessionId` | 移除并终止子进程，成功返回 `status: "stopped"` |
| `server_status` | 无 | 获取监听地址、传输、会话和明文令牌，限制输出范围 |

### 用 Python 验证从认证到清理的全过程 {#python}

在默认 TCP 服务运行时，将下列代码保存为 `remote_check.py`，在另一个终端运行 `python3 remote_check.py`，按提示输入令牌。脚本只使用 Python 3 标准库，查询状态时不会调用模型。预期依次看到 `pong`、本次会话句柄、`get_state OK` 和 `stopped`。如果清理时连接已断开或超时，请重新认证并用 `list_sessions` 核对刚才的句柄。

<<< @/snippets/remote-check.py

### 发送提示并消费事件 {#events}

要执行任务，在已订阅的活动会话中发送下列请求。把 `session-1` 换成自己的句柄。该请求会调用服务端模型。

```json
{"jsonrpc":"2.0","id":8,"method":"send","params":{"sessionId":"session-1","command":{"id":"task-1","type":"prompt","content":"Reply with OK."}}}
```

1. 检查外层 `id: 8` 对应的 `error` 或 `result`。并行读取 `method: "event"` 通知，按 `params.subscriptionId` 分流。`params.event` 才是原生事件。
2. 跟踪 `agent_start`、`turn_start`、`message_update`、`message_end`、`tool_execution_start`、`tool_execution_update`、`tool_execution_end` 和 `turn_end`。一次任务可能有多轮，对于 rpi v1.4.0，`id: "task-1"` 的 `response` 确认命令是否被接受。对直接启动的提示，等待 `requestId: "task-1"` 的 `agent_settled` 并检查 `outcome` 与 `error`。重试期间可能出现多次 `agent_end`。参阅[输出模式与完成信号](/rpi/lifecycle#wire)。`session_end` 表示子进程输出流结束。
3. 需要调整会话时，`command.type` 可使用 `set_model`（`model`）、`set_thinking_level`（`level`）或 `set_active_tools`（`tools` 数组，整体替换）。`abort` 请求中止运行，`stop` 请求退出原生循环，外层 `stop_session` 负责回收句柄。

新版原生进程默认使用 `compact-deltas`。如果收到 `ready`，查看 `semantics.messageUpdates`。旧版 `ready` 缺少此字段时按 `snapshot` 处理。订阅可能错过 `ready`，也要能按实际事件结构处理。

- 对 `text_delta`、`thinking_delta`、`toolcall_delta`，按 `contentIndex` 累积 `delta`。若已有累计快照，使用快照覆盖，避免重复追加。以完整的 `message_end` 和工具最终结果校准显示。
- 兼容旧消费者时，在创建监听器时设置 `"rpcMessageUpdates":"snapshot"`。另一个允许值是 `"compact-deltas"`。省略时沿用原生程序默认值。模式在子进程启动后固定。
- 每条连接最多 32 个订阅，超限返回 `-32002`。单个会话的广播缓冲为 256 条。收到 `lagged` 时，`skipped` 表示遗漏数。重连后重新认证，查询 `list_sessions`，订阅仍在运行的会话并用 `get_state` 刷新状态。订阅不回放历史。

开发 Rust 客户端时，[`ManagedConnection::connect_with_retry`](https://github.com/pi-rust/rpi-extension/blob/rpi-server-v0.3.15/packages/rpi-server/src/transport.rs) 最多尝试连接 10 次，间隔逐次增加。重试只覆盖建立连接这一步。断线后由客户端重新认证并恢复订阅。对于可能已生效的 `send`，先核对会话状态再决定是否重试。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-server`（原生 RPC 服务端） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.3.15` |
| crates.io 最新版本 | `0.3.15` |
| 源码 | [packages/rpi-server](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md) · [crates.io](https://crates.io/crates/rpi-server) |
| 安装（推荐） | `rpi install rpi-server` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-server --github pi-rust/rpi-extension --version 0.3.15` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 373 |
| crates.io 近 90 天下载 | 332 |
| GitHub Release 平台归档下载 | 14（`rpi-server-v0.3.15`，6 个平台归档；清单 `rpi-extension.json` 下载 19） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 下方的 GitHub Release 页查看。

## 相关链接

- [远程终端与 SSH 连接](/extensions/guides/remote)
- [界面与服务指南](/extensions/guides/frontends#rpi-server)
- [rpi-tui（可连接 rpi-server）](/extensions/packages/rpi-tui)
- [rpi-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md)
- [rpi-server 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server)
- [crates.io: rpi-server](https://crates.io/crates/rpi-server)
- [GitHub Release: rpi-server-v0.3.15](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)
- [扩展目录](/extensions/catalog)
