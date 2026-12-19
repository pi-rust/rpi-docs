# `rpi-workflow` — 版本化项目工作流

`rpi-workflow` 让项目创建、修订、检查并运行可复用的工作流：定义保存在项目 `.rpi/workflows/` 下，每个修订不可变；工作流按顺序调用普通 rpi 工具，支持输入引用、前一步输出引用、检查点与显式中断恢复。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-workflow`（版本化项目工作流） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.1` |
| crates.io 最新版本 | `0.1.1` |
| 源码 | [packages/rpi-workflow](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-workflow/README.md) · [crates.io](https://crates.io/crates/rpi-workflow) |
| 安装（推荐） | `rpi install rpi-workflow` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-workflow --github pi-rust/rpi-extension --version 0.1.1` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 16 |
| crates.io 近 90 天下载 | 16 |
| GitHub Release 平台归档下载 | 28（`rpi-workflow-v0.1.1`，6 个平台归档；清单 `rpi-extension.json` 下载 35） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 工作流工具

| 动作 | 参数 | 结果 |
| --- | --- | --- |
| `create` | `id` 与 `definition` 或 `template` | 保存并返回修订 1 |
| `update` | `id`、`expectedRevision`、`definition` | 若期望修订为当前版本则保存新修订（乐观并发） |
| `list` | 可选 `after`、`limit` | 返回 ID 与最新修订号；用 `nextAfter` 继续翻页 |
| `get` | `id`，可选 `revision` | 读取指定修订，默认最新 |
| `check` | `id`，可选 `revision`、`input` | 返回 `healthy` 与步骤诊断；检查引用规则、输入、可证明的参数大小与活动工具名，不执行步骤 |
| `run` | `id`，可选 `revision`、`input`、`timeoutMs`、`acknowledgeRunId` | 启动时固定修订；返回运行状态，成功时把最后一步的结构化 `details` 作为 `output` |
| `status` | `id` | 返回当前会话分支上该工作流的最新检查点 |

示例（使用 Todo 模板）：

```json
{"action":"create","id":"follow-up","template":{ }}
```

```json
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
```

```json
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
```

- 模板是 `{schemaVersion:1, id:"namespace/name", version:正整数, definition}` 对象；新定义记录模板 ID 与版本，之后可独立演进。步骤实现是宿主注册的普通工具。
- 引用语法：`{"$input":"/text"}` 引用任意输入部分；`{"$step":{"id":"list","pointer":"/nextId"}}` 引用先前步骤的结构化 `details`（JSON Pointer，`""` 选择整个值）。引用作为 JSON 值嵌入对象或数组。
- 工具名、参数键与步骤顺序由定义固定；不要在可复用模板和定义中放入密钥。
- 文件位于宿主工作区的 `.rpi/workflows/`；修订文件对工具不可变，`update` 检查期望修订并发布下一个文件，不覆盖并发写入者；旧修订仍可 `get`/`check`/`run`。
- 需要宿主支持 ToolProgram v1 与过滤式、条件化的会话 entry 写入。

## 检查点、恢复与限制

- 运行状态属于当前会话分支。每次派发前和宿主确认每个结果后写入受保护的检查点；`status` 返回固定定义修订、运行 ID、已完成步骤 ID 以及任何未确认步骤。
- `outcome_unconfirmed` 表示该步骤可能已经产生副作用：分支上该工作流的下一次 `run` 需要用户在核对未解决的影响后提供精确的 `acknowledgeRunId`，随后从第 1 步开始全新运行。
- `between_steps` 只包含已确认结果；`failed`、`stopped`、`completed` 描述已确认的终态。任何新运行都从第 1 步开始。
- 最多 **32 个顺序步骤**；定义、输入与解析后的步骤参数各有 **64 KiB** 编码上限；结构化步骤结果合计保留最多 **256 KiB**；默认运行截止 30 秒，最大 120 秒。
- 在宿主启动调用之前取消或超时会记录为 stopped（写入成功时）；一旦尝试宿主启动调用，中断可能使步骤结果为未确认，恢复必须显式发起新运行。
- 验证：`cargo test --locked -p rpi-workflow`、Clippy，以及使用真实原生扩展的 `packages/rpi-workflow/tests/native_workflow_smoke.py`（模板创建、只读检查、跨扩展执行、修订更新、分支切换与进程重启后的检查点恢复）。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-workflow)
- [rpi-todo（工作流常用步骤工具）](/extensions/packages/rpi-todo)
- [rpi-orchestrator（并行任务图）](/extensions/packages/rpi-orchestrator)
- [rpi-workflow README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-workflow/README.md)
- [rpi-workflow 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow)
- [crates.io: rpi-workflow](https://crates.io/crates/rpi-workflow)
- [GitHub Release: rpi-workflow-v0.1.1](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-workflow-v0.1.1)
- [扩展目录](/extensions/catalog)

