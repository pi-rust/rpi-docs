# `rpi-server` — 原生 RPC 服务端

`rpi-server` 通过 JSON-RPC 2.0 监听器提供原生 rpi RPC 会话与实时事件订阅，同一套方法可运行在 TCP（换行分隔 JSON）、WebSocket 与 WebSocket over TLS（WSS）之上。`rpi --server` 标志和 `rpc_server` 工具都可以启动监听器。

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

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 启动与参数

```sh
rpi install rpi-server --github pi-rust/rpi-extension
rpi --server
rpi --server --server-ws --port 9800
rpi --server --server-ws --port 9800 \
  --server-tls-cert cert.pem --server-tls-key key.pem
```

- 默认 TCP 地址为 `127.0.0.1:9800`。
- WSS 可添加 `--server-tls-cert` 与 `--server-tls-key`；使用 `--server-tls-client-ca` 要求每个握手提供客户端证书。
- WSS 客户端使用系统信任根校验服务端；监听器可在新连接中使用替换后的证书，重载失败时保留上一份有效配置。
- 在 rpi 会话内可调用 `rpc_server` 工具启动监听器，例如 `{"action":"start","transport":"ws","port":9800}`，保存返回的 `id` 供 `rpc_client`、`rpc_server` 的 status/stop 使用。
- 监听器 token 可控制会话，请勿公开 token 和状态输出。TCP 与明文 WebSocket 不加密传输。

## JSON-RPC 方法

| 方法 | 参数 | 行为 |
| --- | --- | --- |
| `start_session` | 启动设置（或空对象） | 启动原生子会话并返回实时 `sessionId` |
| `send` | `sessionId`、`command` | 把一条原生 RPC 命令写入子会话 |
| `subscribe` | `sessionId` | 订阅未来事件 |
| `unsubscribe` | `subscriptionId` | 释放订阅 |
| `list_sessions` | — | 返回监听器当前子会话句柄 |
| `stop_session` | `sessionId` | 停止并回收子会话 |
| `server_status` | — | 返回监听器状态（包含 token） |
| `ping` | — | 检查当前连接的 JSON-RPC 处理器 |

- `send` 的确认只表示已转发；进度与结算通过事件流获得。需要实时流时请先 `subscribe` 再发送命令。
- `rpc_client` 工具调用本身成功时，仍需检查嵌套的 JSON-RPC 错误。
- 使用完毕后停止自己拥有的会话与监听器；监听器支持重连行为与 compact 原生增量（`compact-deltas` 为默认消息更新模式，`snapshot` 可临时回退）。
- 完整协议细节可见[远程模式文档](/rpi/remote)。

## 工具：rpc_server 与 rpc_client

扩展为会话提供两个模型工具：

- `rpc_server`：`start` / `status` / `stop` 等动作，按传输（`tcp`、`ws`、`wss`）启动和管理监听器。
- `rpc_client`：连接监听器，创建或控制子会话，发送提示、订阅事件并读取结果。

工具注册使用宿主注入的会话身份与调用上下文；监听器令牌属于敏感信息，不应写入公开日志或共享会话记录。工具的参数与安全边界详见官方 README 中文版。

## 安全与限制

- token 认证保护会话控制；`server_status` 会返回 token，请限制其输出。
- 明文 TCP/WS 只适合回环或可信网络；跨机或公网请使用 WSS、TLS 客户端证书或额外网络访问控制。
- 会话与子进程在服务端运行，客户端不加载本地 Provider、工具或会话文件。
- 该扩展服务于 rpi 自身 JSON-RPC 客户端；与 `rpi-http`（HTTP/SSE API）、`rpi-mcp-server`（MCP 协议）方向不同。
- 测试入口：`cargo test --locked -p rpi-server registered_schemas`。

## 相关链接

- [rpi 远程模式](/rpi/remote)
- [界面与服务指南](/extensions/guides/frontends#rpi-server)
- [rpi-tui（可连接 rpi-server）](/extensions/packages/rpi-tui)
- [rpi-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-server/README.md)
- [rpi-server 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server)
- [crates.io: rpi-server](https://crates.io/crates/rpi-server)
- [GitHub Release: rpi-server-v0.3.15](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)
- [扩展目录](/extensions/catalog)

