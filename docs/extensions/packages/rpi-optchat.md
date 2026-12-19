# `rpi-optchat` — 会话持久记忆

`rpi-optchat` 移植了 OptChat 的记忆模型：把当前会话分支的消息与工具活动记录为只追加日志，折叠成有界摘要视图，并提供 `zoom`、`search` 工具与 `/optchat` 命令回看历史。记忆随会话分支保存，不需要后台工作器。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-optchat`（会话持久记忆） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.5` |
| crates.io 最新版本 | `0.1.5` |
| 源码 | [packages/rpi-optchat](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-optchat/README.md) · [crates.io](https://crates.io/crates/rpi-optchat) |
| 安装（推荐） | `rpi install rpi-optchat` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-optchat --github pi-rust/rpi-extension --version 0.1.5` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 33 |
| crates.io 近 90 天下载 | 33 |
| GitHub Release 平台归档下载 | 26（`rpi-optchat-v0.1.5`，6 个平台归档；清单 `rpi-extension.json` 下载 39） |
| Release 发布时间 | 2026-12-08 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 记忆模型与存储

- 当前分支的消息和工具活动通过 `AppendEntry` 记录为 `optchat-entry` 自定义条目。
- 日志折叠为摘要树，视图保持在 **128 KB** 预算内；摘要行可由模型重写（`/optchat compact on`），否则回退到抽取式截取。
- 视图结构保存为 `optchat-view` 条目，恢复会话时显示相同行而不是重新折叠日志。
- 记忆镜像到按配置隔离的项目存储 `.rpi/optchat/<profile>.jsonl`，其他会话可附加；支持导入 Claude Code、ChatGPT、JSONL 与纯文本历史。
- 存储即会话分支本身：fork 跟随新分支，丢弃分支时记忆一起消失，恢复会话时重新加载。没有后台工作器、持久调度器状态；未开启模型压缩时不会调用模型。
- 需要在 `register_before_agent_start` 中向系统提示追加一行简短 pointer，让模型知道记忆存在。
- 要求宿主支持 `GetSessionBranch` 返回 `filtered: true` 以及接受 `{"customType","data"}` 的 `AppendEntry`；宿主无法过滤分支时会拒绝读取而不是当作全量记忆。

## 工具与命令

| 工具 | 用途 |
| --- | --- |
| `zoom` | `id` + 可选 `n`、`offset`、`limit`。`n=1` 打开日志中的原消息（按 25,000 字符分页）；更大的 2 的幂打开从 `id` 开始（`id` 必须是 `n` 的倍数）的 `n` 条消息摘要块，分成两半 |
| `search` | `text` + 可选 `before`；在当前会话日志中不区分大小写查找，由新到旧每页 20 条，`before: id` 继续查找更早匹配 |

```text
/optchat                 状态：消息数、视图行数、字节数、类型统计
/optchat view [lines]    查看摘要视图（由新到旧，默认 40 行）
/optchat view all        查看完整视图（上限 30000 字节）
/optchat zoom <id> [n]   打开消息或消息块
/optchat search <text>   按内容查找
/optchat note <text>     追加持久备注
/optchat import <file> [--format claude|chatgpt|jsonl|text]
/optchat profile [name]  查看或切换跨会话配置
/optchat compact on|off  是否允许模型重写摘要行
```

- 两个工具都只读取当前会话分支，返回文本与 `details.kind = "optchat"`。
- 用户命令 `/optchat view`、`/optchat zoom`、`/optchat search` 与工具共享同一记忆，内部条目通过 `{"display":false}` 避免在支持渲染的 TUI 中重复显示。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-optchat)
- [rpi-btw（只读旁问）](/extensions/packages/rpi-btw)
- [rpi-optchat README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-optchat/README.md)
- [rpi-optchat 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat)
- [crates.io: rpi-optchat](https://crates.io/crates/rpi-optchat)
- [GitHub Release: rpi-optchat-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-optchat-v0.1.5)
- [扩展目录](/extensions/catalog)

