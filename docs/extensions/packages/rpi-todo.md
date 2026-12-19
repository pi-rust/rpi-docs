# `rpi-todo` — 会话待办清单

`rpi-todo` 为当前会话提供 Pi 兼容的待办清单：模型用 `todo` 工具跟踪待处理、进行中和已完成的任务，用户可用 `/todos` 查看同一分支的状态。状态保存在会话分支中，fork 与分支切换各自恢复。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-todo`（会话待办清单） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.3.7` |
| crates.io 最新版本 | `0.3.7` |
| 源码 | [packages/rpi-todo](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-todo/README.md) · [crates.io](https://crates.io/crates/rpi-todo) |
| 安装（推荐） | `rpi install rpi-todo` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 407 |
| crates.io 近 90 天下载 | 338 |
| GitHub Release 平台归档下载 | 82（`rpi-todo-v0.3.7`，6 个平台归档；清单 `rpi-extension.json` 下载 118） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 工具动作与参数

```text
todo: list | add | update | toggle | clear
```

| 参数 | 默认 / 要求 | 说明 |
| --- | --- | --- |
| `action` | 默认 `list` | `list`、`add`、`update`、`toggle`、`clear` |
| `text` | `add` 必填 | 去除首尾空白后不能为空；其他动作忽略 |
| `id` | `update` / `toggle` 必填 | 无符号 64 位整数，使用 `list` / `add` 返回的稳定 ID |
| `status` | `update` 必填 | `pending`、`in_progress`、`completed` |
| `includeDone` | 默认 `false` | 只影响 `list` 的文本输出；结果 `details` 始终包含全部任务 |

示例：

```json
{"action":"add","text":"修复登录测试并运行 cargo test"}
{"action":"list","includeDone":true}
{"action":"update","id":0,"status":"in_progress"}
{"action":"toggle","id":1}
{"action":"clear"}
```

- ID 从 **0** 开始且稳定；移除或恢复会话后，ID 不一定等于数组位置，操作前先 `list`。
- 已知目标状态时优先用 `update`；`toggle` 翻转完成状态并清除 `in_progress`。
- `clear` 删除全部任务（含已完成）并把下一个 ID 重置为 0。
- 每个成功变更在发布内存状态前追加 `todo-state` 自定义 entry，并确认非空 `entryId`；列表、无变化更新、空清除与无效输入不会追加。
- 恢复时只查询当前分支最新的一个 `todo-state` 快照（`filtered: true`、`limit: 1`），不读取完整对话记录。恢复失败或追加确认不明确时会阻止读写，直到会话重新加载。
- 适合可执行的工作跟踪，不应作为项目长期待办、编排 DAG 或设计审批替代品。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-todo)
- [rpi-plan-mode](/extensions/packages/rpi-plan-mode)
- [rpi-todo README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-todo/README.md)
- [rpi-todo 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo)
- [crates.io: rpi-todo](https://crates.io/crates/rpi-todo)
- [GitHub Release: rpi-todo-v0.3.7](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-todo-v0.3.7)
- [扩展目录](/extensions/catalog)

