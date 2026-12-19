# `rpi-a2a` — A2A 1.0 任务服务

`rpi-a2a` 通过 A2A 1.0 JSON-RPC 提供文本任务：独立 `rpi-a2a` 可执行文件与原生 `rpi --a2a` 扩展共享回环监听器与内存任务后端。每个任务使用隔离的临时目录和精确资源选择（无工具、无技能、无扩展）启动原生 RPC 子会话。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-a2a`（A2A 1.0 任务服务） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.5` |
| crates.io 最新版本 | `0.1.5` |
| 源码 | [packages/rpi-a2a](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-a2a/README.md) · [crates.io](https://crates.io/crates/rpi-a2a) |
| 安装（推荐） | `rpi install rpi-a2a` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-a2a --github pi-rust/rpi-extension --version 0.1.5` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 25 |
| crates.io 近 90 天下载 | 25 |
| GitHub Release 平台归档下载 | 19（`rpi-a2a-v0.1.5`，6 个平台归档；清单 `rpi-extension.json` 下载 17） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 启动与配置

```sh
rpi install rpi-a2a --github pi-rust/rpi-extension
export RPI_A2A_TOKEN=<private-bearer-token>
export RPI_A2A_PROVIDER=anthropic
export RPI_A2A_MODEL=claude-sonnet-4-5
rpi --a2a
```

源码构建与本地加载（macOS 示例）：

```sh
cargo build --locked -p rpi-a2a
rpi --extension "$PWD/target/debug/librpi_a2a.dylib" --a2a
```

Linux 为 `librpi_a2a.so`，Windows 为 `rpi_a2a.dll`；独立可执行文件为 `target/debug/rpi-a2a`，同样读取环境变量。`--help` 列出覆盖项，包括原生 rpi 可执行文件路径。

| 环境变量 | 默认 / 说明 |
| --- | --- |
| `RPI_A2A_TOKEN` | 私有 bearer token；持有者共享同一服务的任务范围 |
| `RPI_A2A_PROVIDER`、`RPI_A2A_MODEL` | 精确的 Provider 与模型 ID |
| `RPI_A2A_LISTEN` | 默认 `127.0.0.1:17841` |
| `RPI_A2A_ORIGIN` | 公开 HTTPS origin（放在反向代理后时设置） |
| `RPI_A2A_NAME` | 公开 Agent Card 上的名称 |

`--a2a` 必须单独运行，不能与 `--acp`、`--http`、`--mcp`、`--node`、`--server`、`--web`、`--webserver`、`--webui` 组合。插件通过 `StdioLifecycle` 认领宿主生命周期，并启动加载它的同一个 rpi 可执行文件。

## 发送任务与协议

Agent Card 位于 `/.well-known/agent-card.json`，JSON-RPC 端点为 `/a2a`。异步提交示例：

```sh
curl -fsS http://127.0.0.1:17841/a2a \
  -H "Authorization: Bearer $RPI_A2A_TOKEN" \
  -H 'A2A-Version: 1.0' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"SendMessage","params":{"message":{"messageId":"example-1","role":"ROLE_USER","parts":[{"text":"Explain what a task lease does."}]},"configuration":{"returnImmediately":true}}}'
```

- `GetTask` 使用任务 `id` 返回当前状态与文本产物。省略 `returnImmediately` 时，提交后会等待最多 120 秒让任务结算；等待超时后，可用相同 `messageId` 与文本在 `returnImmediately` 模式重新提交以恢复任务 ID。
- `CancelTask` 在原生清理后返回取消状态。
- 后端最多接纳 **4 个 worker**，全部占用时返回 busy 错误；每个 worker 在启动后有 **90 秒**原生运行时间。服务关闭会关闭接纳、取消活动 worker 并等待清理；HTTP 断开不会停止已接纳任务。
- 最多保留 **256 条任务记录**；容量满时最旧的已结算记录及其 message-ID 关联过期。重试保留中的 `messageId` 且文本相同返回原任务；文本不同返回冲突。重启清空所有记录。
- 共享路由器每个任务支持一个文本请求；支持的 JSON-RPC 操作见 `rpi-a2a-core` README。
- **安全**：默认只监听回环；远程调用请放在 HTTPS 反向代理后并设置 `RPI_A2A_ORIGIN`。所有持有同一 bearer 的调用方共享任务范围；不要公开 token。每个任务在无工具、无技能、无扩展的精确资源选择下运行，但仍是拥有服务账户权限的进程。
- 验证：`cargo test --locked -p rpi-a2a-core -p rpi-a2a -p rpi-mess`，以及 `packages/rpi-a2a/tests/native.py --plugin target/debug/librpi_a2a.dylib` 原生 harness。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-a2a)
- [rpi-mess（通过与 A2A 暴露房间 Agent）](/extensions/packages/rpi-mess)
- [rpi-a2a README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-a2a/README.md)
- [rpi-a2a 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a)
- [crates.io: rpi-a2a](https://crates.io/crates/rpi-a2a)
- [GitHub Release: rpi-a2a-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-a2a-v0.1.5)
- [扩展目录](/extensions/catalog)

