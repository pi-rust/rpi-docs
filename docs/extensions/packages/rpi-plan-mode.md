# `rpi-plan-mode` — 只读规划模式

`rpi-plan-mode` 为 rpi 增加类似 CodeX 的规划模式：先只读探索需求，再提交一份可审阅的 Markdown 实施计划，而不在规划期间修改代码。它是设计/审批工作流，不是任务调度器、子 Agent 分发器或执行编排 DAG。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-plan-mode`（只读规划模式） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.2.6` |
| crates.io 最新版本 | `0.2.6` |
| 源码 | [packages/rpi-plan-mode](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-plan-mode/README.md) · [crates.io](https://crates.io/crates/rpi-plan-mode) |
| 安装（推荐） | `rpi install rpi-plan-mode` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-plan-mode --github pi-rust/rpi-extension --version 0.2.6` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 245 |
| crates.io 近 90 天下载 | 245 |
| GitHub Release 平台归档下载 | 47（`rpi-plan-mode-v0.2.6`，6 个平台归档；清单 `rpi-extension.json` 下载 132） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 命令与工具

| 命令 | 作用 |
| --- | --- |
| `/plan` | 显示当前状态 |
| `/plan start` | 进入规划模式 |
| `/plan <请求>` | 进入规划模式并提交规划请求 |
| `/plan show` | 查看当前或上次保存的计划 |
| `/plan finalize` | 报告是否有已保存计划（不代表批准或执行） |
| `/plan exit` | 离开规划模式 |

| 工具 | 说明 |
| --- | --- |
| `plan_mode_start` | 可选字符串 `request`（去除首尾空白；空值视为无请求）。可在复杂任务中由模型自行进入；已激活时再次进入保持激活，不重置计划 |
| `plan_mode_complete` | 必填字符串 `plan`，仅在规划模式激活时有效；去除首尾空白后限制为 50,000 个 Unicode 字符（不是字节）；提交后保存计划、退出规划模式并恢复先前工具集 |

示意：

```json
{"plan":"1. 调查现有实现与测试\n2. 修改 src/foo.rs 并补充单元测试\n3. 运行 cargo test 与 clippy"}
```

## 规划期间的行为

- 激活时精确的工具白名单为 **`read`、`bash`、`docs`、`plan_mode_complete`**。它限制的是工具名，而不是 shell 命令：`bash` 只应用于非修改性检查，**不是只读沙箱**。
- 模型不应在规划期间编辑文件或实施更改；应把范围、受影响文件、具体实施步骤、已确定决策、风险与验证/验收检查写入完整 Markdown 设计。
- 提交计划不会授予用户批准，也不会启动实现；仍需遵守流程要求的用户确认。
- 计划保存在当前会话分支的 `plan-mode` 自定义 entry 中；会话分支是事实来源，fork、树导航和 resume 会恢复对应计划状态。
- 结果详情包含完整的 Markdown 计划与结构化大纲；扩展识别 `[DONE:1]` 标记和 checkbox 形式（如 `- [x] 2. Run tests`）作为进度显示元数据，它们不是调度节点。
- 从非激活状态通过 `/plan start` 或 `plan_mode_start` 进入会清除上一个内存中的计划；激活状态下再次进入不会重置。`/plan show` 查看当前或最后完成的计划。

**适用边界**：常规任务跟踪请用 `rpi-todo`；多任务依赖与并行执行请用 `rpi-orchestrator` 或 `rpi-workflow`。WorkrPi 的规划审批流程也使用本扩展（例如 `rpi-devflow` 包）。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-plan-mode)
- [rpi-devflow 工作流](/packages/rpi-devflow)
- [rpi-orchestrator（执行 DAG）](/extensions/packages/rpi-orchestrator)
- [rpi-plan-mode README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-plan-mode/README.md)
- [rpi-plan-mode 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode)
- [crates.io: rpi-plan-mode](https://crates.io/crates/rpi-plan-mode)
- [GitHub Release: rpi-plan-mode-v0.2.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-plan-mode-v0.2.6)
- [扩展目录](/extensions/catalog)

