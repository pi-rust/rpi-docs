# `rpi-btw` — 只读旁问 /btw

`/btw` 在 WorkrPi 或终端中打开一个独立的侧聊：回答用 Markdown 显示，有自己的滚动缓冲与追问输入，不会写入主对话记录。它用于在主任务运行时快速询问当前上下文，而不打断或污染主对话。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-btw`（只读旁问 /btw） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.5` |
| crates.io 最新版本 | `0.1.5` |
| 源码 | [packages/rpi-btw](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-btw/README.md) · [crates.io](https://crates.io/crates/rpi-btw) |
| 安装（推荐） | `rpi install rpi-btw` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-btw --github pi-rust/rpi-extension --version 0.1.5` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 165 |
| crates.io 近 90 天下载 | 165 |
| GitHub Release 平台归档下载 | 39（`rpi-btw-v0.1.5`，6 个平台归档；清单 `rpi-extension.json` 下载 64） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 命令与按键

```text
/btw
/btw 当前设计对会话生命周期做了什么假设？
/btw status
/btw hide
/btw show
/btw cancel
/btw new 另一个问题
/btw clear
/btw help
```

| 命令 / 按键 | 效果 |
| --- | --- |
| `/btw`、`/btw show` | 打开或恢复侧聊；空线程显示输入框 |
| `/btw <问题>` 或在侧聊输入框按 Enter | 发起或追问；生成期间提交的问题进入队列 |
| `PageUp` / `PageDown`、`Ctrl+Home` / `Ctrl+End` | 滚动、跳到顶部或最新回答；新文本到达时保留当前阅读位置 |
| `/btw hide`、`Esc` | 隐藏视图，生成在后台继续 |
| `/btw cancel`（侧聊聚焦时 Ctrl+C） | 取消侧聊生成与队列，已完成回合保留 |
| `/btw new <问题>` | 取消并丢弃当前线程，开始新线程 |
| `/btw clear` | 取消并丢弃线程、队列与视图 |
| `/btw status` | 显示最新请求状态、排队数量与完整可用回答 |

保留命令只匹配精确小写名称；`new` 后可用空白分隔问题。宽终端（全屏）中侧聊在右侧打开，点击选择焦点，滚轮滚动鼠标下的面板；regular 模式或列宽低于 100 时占满视图。无交互 UI 的宿主仍可返回状态。

## 上下文与限制

- 侧聊使用提交时的模型、Provider 绑定与思考设置（队列中的任务也一样）。
- 新线程带入主对话中已提交的用户/助手文本片段，最多 **64 KiB**；追问包含侧聊线程中成功完成的回合，失败或取消的部分回答也可能出现在视图里。
- 侧聊请求**没有工具**，历史只保存在内存中。主任务正常完成不会终止侧聊，侧聊可以继续。
- 会话切换或关闭、扩展卸载或重新加载会清除侧聊状态。
- 问题去掉首尾空白后 1–20,000 UTF-8 字节；宿主默认请求超时 120 秒。
- 单个回答最多 256 KiB 与 8,192 个文本增量；超过任一限制请求失败。
- 每个线程串行运行，最多排队 8 个问题；保留最近 16 个已完成回合与 1 MiB 问答文本；裁剪旧回合时视图显示 `recent history only`。
- 宿主保留最多 16 个 owner 与 8 个运行/结算中的 worker；取消的 worker 退出前仍占用槽位。
- 需要支持 SideQuestion action 25 且 `protocolVersion >= 2` 的宿主（rpi 0.6.0+）。`/btw help` 本地可用，不探测宿主。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-btw)
- [WorkrPi 旁问用法](/workrpi/desktop/workspace#问题审批与错误恢复)
- [rpi-btw README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-btw/README.md)
- [rpi-btw 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw)
- [crates.io: rpi-btw](https://crates.io/crates/rpi-btw)
- [GitHub Release: rpi-btw-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-btw-v0.1.5)
- [扩展目录](/extensions/catalog)

