# `rpi-permission-gate` — 工具调用确认门

`rpi-permission-gate` 在可能危险的工具（`bash`、`write`、`edit`）执行前，通过宿主扩展 UI 对话框请求用户确认；用户拒绝时阻止该调用。它是通用策略层，只依赖宿主 `on("tool_call")` veto 与 `UiDialog` 能力。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-permission-gate`（工具调用确认门） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.8` |
| crates.io 最新版本 | `0.1.8` |
| 源码 | [packages/rpi-permission-gate](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permission-gate/README.md) · [crates.io](https://crates.io/crates/rpi-permission-gate) |
| 安装（推荐） | `rpi install rpi-permission-gate` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-permission-gate --github pi-rust/rpi-extension --version 0.1.8` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 215 |
| crates.io 近 90 天下载 | 215 |
| GitHub Release 平台归档下载 | 33（`rpi-permission-gate-v0.1.8`，6 个平台归档；清单 `rpi-extension.json` 下载 47） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 启用方式

扩展默认关闭，避免无法回答 UI 对话框的无头客户端挂起运行：

```sh
rpi --permission-gate           # 命令行标志
RPI_PERMISSION_GATE=1 rpi       # 或环境变量
rpi --permission-gate --bypass  # 仅本次跳过门控
```

- `rpi-acp` 默认为子会话启用 `--permission-gate`，因此在 Zed 等客户端中会看到权限审批；使用 `rpi --acp --bypass` 可跳过这些审批。
- `--bypass` 优先于 `--permission-gate` 与 `RPI_PERMISSION_GATE=1`，只作用于当前进程（以及 ACP 子进程），不修改保存的设置；它只禁用本门控，其他扩展策略与普通问题仍然生效。
- 旧变量 `RPI_ACP_NO_PERMISSION_GATE=1` 仍受支持：阻止 ACP 添加启用标志，但不会覆盖显式的 `RPI_PERMISSION_GATE=1`。

## 行为与限制

| 工具 | 对话框摘要 | 是否门控 |
| --- | --- | --- |
| `bash` | 命令（截断） | 是 |
| `write` | `write <path> (<n> bytes)` | 是 |
| `edit` | `edit <path> (<n> replacements)` | 是 |
| 其他工具 | — | 否 |

- **允许** → 工具原样执行。
- **拒绝** → 处理器返回 `EVENT_HANDLER_ABORT`，宿主阻止工具，模型看到错误结果（例如 `extension rpi-permission-gate blocked tool bash`）。
- **无 UI / 对话框失败 / 超时** → 默认阻止（fail closed）。
- 在 RPC 集成中启用前，请确认客户端能够显示并回答确认对话框；只有交互式 TUI 或 `--mode rpc` UI 桥（如 `rpi-acp` 映射为 `session/request_permission`）能提供答案。
- 只门控 `bash`、`write`、`edit`，策略故意保持简单；不解析命令参数。
- 暂不支持「记住选择」或项目级允许列表；每个工具调用一次确认（并行批次不合并）。
- 持久规则请使用 [rpi-permissions](/extensions/packages/rpi-permissions)（需要宿主接入钩子执行）。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-permission-gate)
- [rpi-acp（将确认映射为 ACP 权限请求）](/extensions/packages/rpi-acp)
- [rpi-permissions（规则存储）](/extensions/packages/rpi-permissions)
- [rpi-permission-gate README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permission-gate/README.md)
- [rpi-permission-gate 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate)
- [crates.io: rpi-permission-gate](https://crates.io/crates/rpi-permission-gate)
- [GitHub Release: rpi-permission-gate-v0.1.8](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permission-gate-v0.1.8)
- [扩展目录](/extensions/catalog)

