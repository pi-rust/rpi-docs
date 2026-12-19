# `rpi-ask-user` — 交互式提问

`rpi-ask-user` 提供 `ask_user` 工具，用于工作流需要用户明确决策的场景：可以提问单个问题或最多 3 个顺序问题，支持选项、多选、自由文本与确认，并返回结构化答案。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-ask-user`（交互式提问） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.14` |
| crates.io 最新版本 | `0.1.14` |
| 源码 | [packages/rpi-ask-user](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ask-user/README.md) · [crates.io](https://crates.io/crates/rpi-ask-user) |
| 安装（推荐） | `rpi install rpi-ask-user` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-ask-user --github pi-rust/rpi-extension --version 0.1.14` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 334 |
| crates.io 近 90 天下载 | 285 |
| GitHub Release 平台归档下载 | 72（`rpi-ask-user-v0.1.14`，6 个平台归档；清单 `rpi-extension.json` 下载 157） |
| Release 发布时间 | 2026-12-07 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数与默认值

| 参数 | 默认 / 说明 |
| --- | --- |
| `type` | `question`（默认）或 `confirm` |
| `question` | 问题模式下，去除首尾空白后 1–500 字符；为批量项提供缺省文本；confirm 模式下作为 `summary` 的回退 |
| `questions` | 可选批量数组，1–3 个对象，顺序显示；每项可用自己的 `question`/`prompt`，再回退顶层 |
| `options` | 可选数组：最多 5 个选项，`allowMultiple` 为 true 时最多 6 个；超过会被拒绝；省略/空表示自由文本。顶层选项**不会**被批量项继承 |
| `id` | 可选答案标识（默认单问题 `q1`，批量按索引 `q1`/`q2`/`q3`）；顶层 id 不继承 |
| `context`、`header` | 可选背景与标题；批量项回退顶层值 |
| `allowMultiple` | 默认 `false`；允许多选 |
| `allowFreeform` | 默认 `true`；每张卡片旁保留自由文本回答；只有选项穷尽且必须从选项中选择时才设为 `false` |
| `allowComment` | 默认 `false`；允许在选择旁添加额外评论 |
| `displayMode` | `overlay` 或 `inline`；省略时由宿主决定 |
| `timeout` | 每题的正整数秒数；**开放式输入问题不要设置**，让用户自行查找或粘贴。仅用于短选择/确认，并至少给 300 秒 |
| `suggest` | 可选输入建议/占位文本，不是已选答案 |
| `summary` | confirm 模式下非空确认文本（回退 `question`） |

批量项继承 `header`、`context`、`allowMultiple`、`allowFreeform`、`allowComment`、`displayMode`、`timeout`、`suggest`；选项和 id 不继承。选项对象使用 `title` 与可选 `description`。

## 交互、结果与兼容

- 当宿主暴露 rpi UI 运行时动作时，工具发送唯一的 `requestId`/`toolCallId`，返回 `Pending`，等待交互式 UI 回答后返回 `Done`；自由文本用输入编辑器，带选项用选择器；超时或取消会关闭挂起的 UI 请求。
- 工具结果只包含可读的答案摘要与结构化 `details.answers`，不包含传输 JSON。
- 超时会以错误结束整个批次，之前已回答的内容不会出现在完成的工具结果中；只有确实需要短选择时才设置超时。
- 宿主没有交互式 UI 时返回明确错误 `ask_user requires an interactive UI`。
- 额外提供 `/ask_user` 命令（供暴露命令选择器的宿主使用）：接受纯问题文本或 JSON，例如 `/ask_user {"question":"Which target?","options":["Linux","Windows"]}`；只渲染批量中的第一个问题并在命令消息中报告提交值。需要顺序对话与结构化答案时请用工具。
- 只应在缺失用户决策时使用；不要推断答案，也不要把 UI 请求当作批准。它要求真实用户输入，不能无人值守。
- 验证：`cargo test -p rpi-ask-user`。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-ask-user)
- [WorkrPi 问题卡与审批](/workrpi/desktop/workspace#问题审批与错误恢复)
- [rpi-ask-user README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ask-user/README.md)
- [rpi-ask-user 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user)
- [crates.io: rpi-ask-user](https://crates.io/crates/rpi-ask-user)
- [GitHub Release: rpi-ask-user-v0.1.14](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ask-user-v0.1.14)
- [扩展目录](/extensions/catalog)

