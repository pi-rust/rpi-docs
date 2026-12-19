# `rpi-mcp-server` — MCP 服务器

`rpi-mcp-server` 把原生 rpi Agent 发布为 MCP 服务器：推荐使用 `rpi-mcp-bridge` 可执行文件（stdio 或 Streamable HTTP），也可使用 `rpi --mcp` 扩展入口。它接受 MCP 客户端的工具调用、读取会话资源，并将会话生命周期、结算与清理交给 `rpi-extcore`。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-mcp-server`（MCP 服务器） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.11` |
| crates.io 最新版本 | `0.1.11` |
| 源码 | [packages/rpi-mcp-server](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-server/README.md) · [crates.io](https://crates.io/crates/rpi-mcp-server) |
| 安装（推荐） | `rpi install rpi-mcp-server` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-mcp-server --github pi-rust/rpi-extension --version 0.1.11` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 59 |
| crates.io 近 90 天下载 | 59 |
| GitHub Release 平台归档下载 | 23（`rpi-mcp-server-v0.1.11`，6 个平台归档；清单 `rpi-extension.json` 下载 23） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 传输与启动

| 传输 | 启动方式 | 规范 | 适用场景 |
| --- | --- | --- | --- |
| stdio | `rpi-mcp-bridge`（推荐）或 `rpi --mcp` | MCP | 能启动命令的本地客户端 |
| Streamable HTTP | `rpi-mcp-bridge --http 127.0.0.1:8080` → `POST /mcp` | MCP | 容器、远程客户端或一个服务供多个客户端共享 |
| WebSocket | `--http` 监听上的 `GET /mcp/ws` | 私有，不是 MCP 传输 | 自有双向客户端 |

```sh
rpi install rpi-mcp-server
rpi --mcp                                         # 原生扩展入口（stdio）
rpi-mcp-bridge --cwd /path/to/workspace           # 推荐的 stdio 入口
rpi-mcp-bridge --http 127.0.0.1:8080 --cwd /path/to/workspace
```

- `rpi-mcp-bridge` 拥有自己的 stdin/stdout，可配合标准 `rpi` 使用，也不会与 `--acp`、`--http`、`--webserver` 竞争。
- `rpi --mcp` 必须单独运行；与 `--acp`、`--http`、`--server`、`--web`、`--webserver`、`--webui` 组合会被拒绝。
- 桥接选项：`--cwd`、`--model`、`--provider`、`--session-dir`、`--resume`、`--bypass`，以及 HTTP 选项 `--http`、`--token`、`--allow-origin`、`--max-sessions`。原生宿主从 `RPI_BIN`、同目录的 `rpi` 或 `PATH` 解析。
- 发布归档名为 `rpi-mcp-<platform>.tar.gz`，根目录包含 `rpi-mcp-bridge` 与 README；也可 `task pack-mcp` 在本地生成。

## 客户端配置与接口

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

**工具（8 个）**：`rpi_prompt`、`rpi_state`、`rpi_available_models`、`rpi_thinking_levels`、`rpi_set_model`、`rpi_set_thinking_level`、`rpi_compact`、`rpi_abort`。

**资源（只读）**：`rpi://session/transcript`（Markdown）与 `rpi://session/state`（JSON），支持 `resources/subscribe`，在运行结算时发送 `notifications/resources/updated`。

**Streamable HTTP 端点**：

| 端点 | 行为 |
| --- | --- |
| `POST /mcp` | JSON-RPC 帧。请求得到一个 JSON 响应；当客户端发送 `Accept: text/event-stream` 且正文调用 `rpi_prompt` 时返回 SSE 流。仅通知/响应返回 `202`。流事件使用 `id: <stream>:<seq>`，可用 `Last-Event-ID` 续读 |
| `GET /mcp` | 单会话独立 SSE 流，需要 `Mcp-Session-Id`（缺失 400，未知 404）；无游标时承载会话资源更新，带 `Last-Event-ID` 恢复原流 |
| `DELETE /mcp` | 终止会话（204），之后请求返回 404；挂起的 JSON 请求返回 503，未回答请求的流收到终止错误 |
| `OPTIONS /mcp` | 浏览器预检：允许来源返回 204 与 CORS 头，否则 403 |
| `GET /mcp/ws` | 私有 WebSocket 升级；首帧为 `{"jsonrpc":"2.0","method":"rpi/session","params":{"sessionId":"<会话 ID>"}}`，可用 `?session=<id>` 重连 |

- `initialize` 未带 `Mcp-Session-Id` 时创建会话并在响应头返回 id；之后每个请求必须携带；未知/已删除会话返回 404；重复初始化已打开会话返回 400。
- 会话上限由 `--max-sessions` 控制（默认 8，超限 initialize 返回 429），空闲 15 分钟后退休；`Ctrl+C`/`SIGTERM` 停止监听并关闭所有会话子进程后退出 0。
- SSE 每个流保留最多 512 个事件与 8 MiB 编码 JSON，每会话最多 16 个保留的 POST 流；超限会产生 gap，游标过期返回 404。

## 安全、限制与排错

- **提示词以工作区权限运行**：工具可编辑文件、执行命令与访问网络；MCP 客户端的审批 UI 不会自动保护你，Agent 在 rpi 内运行。使用 `--bypass` 只应在接受无人值守执行时。
- 原生权限对话框在客户端声明 `elicitation` 能力时转为 MCP `elicitation/create`；否则（或客户端忽略/无法回答）视为拒绝并记录到结果中的 `deniedApprovals`，运行仍会结算。
- **认证**：stdio 不需要认证（能启动桥接即被信任）。HTTP 默认只绑定回环；**非回环绑定必须提供 `--token`**，之后每个请求需要 `Authorization: Bearer <token>`；`Origin`/`Host` 检查回环与 `--allow-origin` 列表。没有 TLS 与 OAuth，请放在可信代理后或仅回环。
- **限制**：每帧/请求体/WebSocket 消息 16 MiB；并发 `tools/call` 16；默认 HTTP 会话 8；每会话保留流 16；每流保留 SSE 事件 512；模型可见文本每结果 256 KiB；每请求 600 秒；HTTP 会话 15 分钟无活动可退休（每分钟清理）。
- 未实现的功能以包 README 的 "Not implemented" 为准；该扩展与 `rpi-mcp-adapter` 方向相反，也与 `rpi-server`（rpi 自己的 JSON-RPC）无关。

| 现象 | 原因与处理 |
| --- | --- |
| `404 unknown or expired MCP session` | 会话被删除、空闲退休或服务重启；重新 `initialize` |
| SSE 重连后流结束 | 用 `Last-Event-ID` 续读；事件过期的流返回 404，重新读取资源并开新 GET |
| `429 too many MCP sessions` | 达到 `--max-sessions`；`DELETE /mcp` 或提高上限 |
| `-32603 another tool call is already driving the agent` | 每会话一次只能有一个 prompt；等待或 `rpi_abort` |
| `deniedApprovals` | 客户端未声明 elicitation、拒绝、未回答或对话框无法回答 |
| Prompt 永不结算 | 在该环境原生子进程可能在 `message_start` 后停滞；先直接用 `rpi --mode rpc` 检查 |

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-mcp-server)
- [rpi-mcp-adapter（使用 MCP 服务器）](/extensions/packages/rpi-mcp-adapter)
- [MCP 服务器集成指南](https://github.com/pi-rust/rpi-extension/blob/main/docs/mcp-server.md)
- [rpi-mcp-server README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-server/README.md)
- [rpi-mcp-server 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server)
- [crates.io: rpi-mcp-server](https://crates.io/crates/rpi-mcp-server)
- [GitHub Release: rpi-mcp-server-v0.1.11](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-server-v0.1.11)
- [扩展目录](/extensions/catalog)

