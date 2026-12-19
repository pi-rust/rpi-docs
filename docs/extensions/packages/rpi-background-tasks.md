# `rpi-background-tasks` — 后台命令任务

`rpi-background-tasks` 让长命令（开发服务器、监听进程、大型构建、完整测试套件）在工具调用返回后继续运行：`background` 启动并立即返回任务 ID，`jobs` 用于列出、读取最近输出或停止任务。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-background-tasks`（后台命令任务） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.6` |
| crates.io 最新版本 | `0.1.6` |
| 源码 | [packages/rpi-background-tasks](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-background-tasks/README.md) · [crates.io](https://crates.io/crates/rpi-background-tasks) |
| 安装（推荐） | `rpi install rpi-background-tasks` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-background-tasks --github pi-rust/rpi-extension --version 0.1.6` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 72 |
| crates.io 近 90 天下载 | 54 |
| GitHub Release 平台归档下载 | 34（`rpi-background-tasks-v0.1.6`，6 个平台归档；清单 `rpi-extension.json` 下载 39） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 工具与参数

| 工具 | 参数 | 行为 |
| --- | --- | --- |
| `background` | `{command, label?}` | 启动命令并**立即返回**（绝不等待进程），返回 job id 与 pid |
| `jobs` | `{action:"list"|"tail"|"kill", jobId?, lines?, includeDone?}` | 列出所有任务与状态、读取某任务最近输出、停止运行中的任务 |

```json
{"command":"npm run dev","label":"dev server"}
{"action":"list"}
{"action":"tail","jobId":0,"lines":40}
{"action":"kill","jobId":0}
```

`background` 返回示例：

```text
Started background job 0 (pid 90788) — label: dev server
Command: npm run dev
This call returned immediately; the process is still running.
Use the `jobs` tool with action=tail, jobId=0 to read its output; action=list for all jobs; action=kill to stop it.
```

终端中可用 `/jobs` 打开当前会话任务检查器。

## 会话归属与状态语义

- **任务归创建它的会话所有**：宿主在每次插件工具调用注入的 `__rpi.sessionId` 在任务创建时记录且不再修改。
- `jobs` 的 list/tail/kill 只看到调用者自己的任务。fork 或克隆出的会话是不同会话：它继承对话，但不继承后台工作，不能查看或停止父会话的任务。
- 持久化的 `background-tasks` 快照按会话写入，只列出该会话的任务；一个会话的记录不会包含其他会话的命令或 pid。
- 宿主不提供会话 ID 时工具直接失败，而不是使用项目级回退（避免同目录所有会话共享任务）。访问其他会话的 job id 会返回 `job <id> belongs to another session`，与不存在的 ID 区分。
- Job ID 在宿主进程内单调递增，从 0 开始且全局唯一，不保证按会话连续。
- 每个任务始终处于明确的状态词汇（运行中、已退出、失败、已取消等，详见包内 README 的状态与快照契约）；执行期间受会话生命周期与宿主退出清理约束。
- 验证与平台行为（进程树归属、会话身份）详见包内 README；本地构建 `cargo build --locked -p rpi-background-tasks`。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-background-tasks)
- [rpi-todo（会话待办）](/extensions/packages/rpi-todo)
- [rpi-background-tasks README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-background-tasks/README.md)
- [rpi-background-tasks 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks)
- [crates.io: rpi-background-tasks](https://crates.io/crates/rpi-background-tasks)
- [GitHub Release: rpi-background-tasks-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-background-tasks-v0.1.6)
- [扩展目录](/extensions/catalog)

