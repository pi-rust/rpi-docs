# `rpi-orchestrator` — 子进程委派与任务图编排

`rpi-orchestrator` 提供 `subagent`、`plan`、`dispatch` 三个工具：启动独立 `rpi -p` 子进程执行任务、在会话内维护任务依赖 DAG，并按就绪波次并发派发。它与 `rpi-subagents` 的宿主内存子会话不同，也与 `rpi-plan-mode` 的只读设计流程不同。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-orchestrator`（子进程委派与任务图编排） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.21` |
| crates.io 最新版本 | `0.1.21` |
| 源码 | [packages/rpi-orchestrator](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-orchestrator/README.md) · [crates.io](https://crates.io/crates/rpi-orchestrator) |
| 安装（推荐） | `rpi install rpi-orchestrator` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-orchestrator --github pi-rust/rpi-extension --version 0.1.21` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 292 |
| crates.io 近 90 天下载 | 292 |
| GitHub Release 平台归档下载 | 36（`rpi-orchestrator-v0.1.21`，6 个平台归档；清单 `rpi-extension.json` 下载 81） |
| Release 发布时间 | 2026-12-05 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 三个工具

**`subagent`**：在新的 `rpi -p` 子进程中运行一个有界任务并返回有界输出。不复制父对话；共享工作区，不创建 worktree 或沙箱。

| 参数 | 必填 | 默认 | 范围 |
| --- | --- | --- | --- |
| `task` | 是 | — | 非空白，默认最多 20,000 UTF-8 字节（`RPI_SUBAGENT_MAX_TASK_BYTES` 可调） |
| `role` | 否 | `worker` | 仅记录，当前不改变行为 |
| `provider` | 否 | 父绑定（尽力继承） | 非空覆盖，作为 `--provider`；会同时禁用 provider 与 model 的继承 |
| `model` | 否 | 父绑定（尽力继承） | 非空覆盖，作为 `--model`；同样禁用两者继承 |
| `maxTurns` | 否 | 8 | 1–32 |
| `timeoutSeconds` | 否 | 300 | 10–1800 |

```json
{"task":"审查 packages/rpi-lens 的缺陷","role":"reviewer","maxTurns":6,"timeoutSeconds":120}
```

**`plan`**：维护会话级内存任务图，按宿主提供的会话身份隔离（换会话从空图开始；旧宿主或临时会话共享一个回退图）。

| 动作 | 参数 | 效果 |
| --- | --- | --- |
| `set` | `nodes`（非空 JSON 数组） | 替换图，校验 id、依赖与无环 |
| `update` | `addNodes` / `removeIds` / `setDeps` / `reset` | 依次原子地新增、移除、改依赖、重置 |
| `show` | — | 渲染当前图 |

节点字段：`id`、`task`（均必填并去除首尾空白）、`deps?`、`role?`、`provider?`、`model?`、`maxTurns?`、`timeoutSeconds?`、`expectFile?`、`verify?`。`deps` 默认 `[]`，依赖必须存在且无环；无节点数量硬上限。

**`dispatch`**：每个就绪波次调用一次，节点依赖完成后才调度；`expectFile` 验收文件存在性，`verify` 运行聚焦的验证命令。只有具体证据通过时才应将节点标记为完成；退出码 0（含触达回合上限）不等于验收通过。

## 限制与设计注意

- 每个 `subagent` 节点是独立子进程；任务必须包含工作区绝对路径、允许文件、约束、交付物与验收检查。
- 并行任务共享工作区文件：必须分配互不重叠的写入所有权，并自行检查结果。
- 子进程成功退出但没有最终文本时，工具会明确报告缺失文本；检查生成的产物或其他交付物。
- `plan` 是**执行 DAG**，不是 `plan_mode_start` / `plan_mode_complete` 的只读设计与用户批准流程；先用规划模式确认方案，再用它调度已批准的工作。
- 宿主在旧版本缺少会话身份字段时共享回退图而不是拒绝；`plan`/`dispatch` 的结果在 `details` 中携带图以便检查。
- 验证与设计文档见包内 README、`DESIGN.md` 与 `ARCHITECTURE.md`。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-orchestrator)
- [rpi-subagents（宿主内存子会话）](/extensions/packages/rpi-subagents)
- [rpi-plan-mode（只读规划）](/extensions/packages/rpi-plan-mode)
- [rpi-orchestrator README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-orchestrator/README.md)
- [rpi-orchestrator 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator)
- [crates.io: rpi-orchestrator](https://crates.io/crates/rpi-orchestrator)
- [GitHub Release: rpi-orchestrator-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-orchestrator-v0.1.21)
- [扩展目录](/extensions/catalog)

