# `rpi-subagents` — 宿主管理的子 Agent 委派

`rpi-subagents` 注册 `delegate_task` 工具，用宿主的 `IndependentRun` 能力在**当前宿主进程内**创建受管的内存子会话，流式返回进度并在结束时交付结构化报告。它不是子进程工具，也不创建 worktree 或文件系统沙箱。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-subagents`（宿主管理的子 Agent 委派） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.21` |
| crates.io 最新版本 | `0.1.21` |
| 源码 | [packages/rpi-subagents](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-subagents/README.md) · [crates.io](https://crates.io/crates/rpi-subagents) |
| 安装（推荐） | `rpi install rpi-subagents` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-subagents --github pi-rust/rpi-extension --version 0.1.21` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 400 |
| crates.io 近 90 天下载 | 383 |
| GitHub Release 平台归档下载 | 70（`rpi-subagents-v0.1.21`，6 个平台归档；清单 `rpi-extension.json` 下载 181） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 委派如何工作

- 子会话继承父会话当前有效的模型/Provider 绑定（含私有认证与端点）、思考等级、提示词与资源、已激活的项目工具、工作目录与审批钩子；模型切换与显式加载的 Provider 无需重建 CLI 参数。
- 子任务**不复制父对话历史**，必须自包含：目标、必要上下文与路径、允许范围、约束、验收检查和预期报告。
- `role` 只是标签，不选择预定义 Agent、提示词、工具或权限。
- 子 Agent 不能再委派；宿主返回的 `sessionId` 标识子对话记录，而共享扩展工具仍由父会话拥有。
- 权限请求与 `ask_user` 直接使用父 UI 邮箱；没有交互消费者时保持明确拒绝/报错，不会默认放行。
- 并行子任务共享工作区与扩展状态：请先分配互不重叠的写入范围；这不是 OS 安全沙箱。

## 参数、边界与报告

| 参数 | 默认与范围 |
| --- | --- |
| `task` | 唯一必填模型字段；非空白字符串，默认最多 20,000 UTF-8 字节。原始文本（含周边空白）原样转发。`RPI_SUBAGENT_MAX_TASK_BYTES`（1–1,048,576）可在启动前调整上限 |
| `role` | 省略或非字符串默认 `worker`；去空白后 1–200 UTF-8 字节；空/纯空白被拒绝 |
| `maxTurns` | 默认 8，钳制到 0–32；0 禁用回合保护并要求宿主接受无限子回合；`RPI_SUBAGENT_MAX_TURNS=0` 可固定为无限策略，1–32 固定有限预算 |
| `timeoutSeconds` | 默认 300，钳制到 10–1800；子任务总墙钟预算，包含模型生成、工具执行与等待 |

示例：

```json
{
  "task": "审查 packages/rpi-subagents/README.md 并与 src/lib.rs 对照。只读，不修改文件。检查参数默认值与宿主管理/子进程措辞。报告不一致处、路径和修改建议；验收：每个暴露的参数都已检查。",
  "role": "reviewer",
  "maxTurns": 8,
  "timeoutSeconds": 300
}
```

- 进度回调携带**累计文本快照**而不是单个子增量，消费者应替换显示；同一轮询最多合并为一份快照；节省增量时保留跨轮文本且不在队列中保存累计副本。
- 部分工具结果包含 `details: {kind:"rpi-delegation-progress", progressPercent}`；百分比根据已用时间与子超时估算（从 1 开始，最高到 95），不是完成度。
- 最终报告 `kind: "rpi-delegation"`，成功时 `progressPercent: 100`。
- 必须同时检查报告与 `turnLimited`；`status: "completed"` 或退出码 0 不等于验收通过，调用方仍需检查实际产物并运行验收。
- 宿主/扩展需同时支持对应协议；旧宿主会明确要求升级，不会回退到默认配置的子进程。
- 验证：`cargo test -p rpi-subagents`。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-subagents)
- [rpi-orchestrator（子进程与任务图）](/extensions/packages/rpi-orchestrator)
- [rpi-devflow（使用 delegate_task 的工作流包）](/packages/rpi-devflow)
- [rpi-subagents README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-subagents/README.md)
- [rpi-subagents 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents)
- [crates.io: rpi-subagents](https://crates.io/crates/rpi-subagents)
- [GitHub Release: rpi-subagents-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-subagents-v0.1.21)
- [扩展目录](/extensions/catalog)

