# `rpi-langfuse` — Langfuse 追踪与 Prompt 管理

`rpi-langfuse` 把原生 rpi 的会话、模型、工具、轮次与压缩观察通过 OTLP over HTTP JSON 上报到 Langfuse（携带 Langfuse v4 ingestion 版本头），并提供 `langfuse_score`、`langfuse_prompt`、`langfuse_trace` 工具读写同一 Langfuse 项目。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-langfuse`（Langfuse 追踪与 Prompt 管理） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.4.11` |
| crates.io 最新版本 | `0.4.11` |
| 源码 | [packages/rpi-langfuse](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-langfuse/README.md) · [crates.io](https://crates.io/crates/rpi-langfuse) |
| 安装（推荐） | `rpi install rpi-langfuse` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-langfuse --github pi-rust/rpi-extension --version 0.4.11` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 366 |
| crates.io 近 90 天下载 | 366 |
| GitHub Release 平台归档下载 | 19（`rpi-langfuse-v0.4.11`，6 个平台归档；清单 `rpi-extension.json` 下载 36） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 安装与配置

```sh
rpi install rpi-langfuse --github pi-rust/rpi-extension
export LANGFUSE_PUBLIC_KEY='<public-key>'
export LANGFUSE_SECRET_KEY='<secret-key>'
export LANGFUSE_BASE_URL=https://cloud.langfuse.com   # 可选，默认官方云
```

- 也可以把 `baseUrl`、`publicKey`、`secretKey` 直接写入 `.rpi/langfuse.json` 或 `~/.rpi/agent/langfuse.json`；`RPI_LANGFUSE_CONFIG` 可指定绝对路径配置文件。
- **环境变量优先于配置文件**。
- `LANGFUSE_TRACING_ENABLED=false` 会禁用追踪配置加载与手动工具。
- 自托管实例填写实际 `baseUrl`（例如 `https://langfuse.example.com`）；请求使用 HTTPS，本机测试可用回环 HTTP。

## 模型可用工具

| 工具 | 作用 |
| --- | --- |
| `langfuse_score` | 为 `traceId`（可选 `observationId`）创建分数，或列出一页分数 |
| `langfuse_prompt` | 按名称读取 Prompt，或创建 `isActive: true` 的版本；`list` 动作同样需要 `name` |
| `langfuse_trace` | 读取单个 trace 的 observations，或一页根级 observations；`get` 需要 `id`，最多请求 200 条 observation |

- 每次工具调用只发**一次** HTTP 请求，不会自动分页。
- Trace 查询使用查询安全的 trace ID，例如：

```json
{"action":"get","id":"trace-123"}
```

- 对超时的 score 或 prompt 写入，重试前先核对远端状态，避免重复写入。
- 通过 `rpi-langfuse` 上报的会话会沿用原生会话 ID，WorkrPi 的「会话调用链」插件（`session-trace`）可读取同一 Langfuse 项目进行关联。
- **隐私**：Trace 可能包含提示词、模型输出与工具数据；请把导出器指向正确的 Langfuse 项目，把凭据放在环境变量或私有配置文件中，并在分享前审阅 Trace 内容。
- 验证：`cargo test --locked -p rpi-langfuse`；完整中文参数与排错见包内 README.zh-CN.md。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-langfuse)
- [WorkrPi 会话调用链插件](/plugins/catalog#session-trace)
- [rpi-langfuse README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-langfuse/README.md)
- [rpi-langfuse 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse)
- [crates.io: rpi-langfuse](https://crates.io/crates/rpi-langfuse)
- [GitHub Release: rpi-langfuse-v0.4.11](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-langfuse-v0.4.11)
- [扩展目录](/extensions/catalog)

