# `rpi-goal` — 会话级持久目标

`rpi-goal` 为当前会话分支设置一个目标，Agent 在每次结算后自动继续推进，直到完成、受阻、等待外部事件或触发预算/安全限制。目标状态、用量与等待状态会跨 reload 与上下文压缩保留。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-goal`（会话级持久目标） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.2.8` |
| crates.io 最新版本 | `0.2.8` |
| 源码 | [packages/rpi-goal](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-goal/README.md) · [crates.io](https://crates.io/crates/rpi-goal) |
| 安装（推荐） | `rpi install rpi-goal` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-goal --github pi-rust/rpi-extension --version 0.2.8` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 372 |
| crates.io 近 90 天下载 | 353 |
| GitHub Release 平台归档下载 | 53（`rpi-goal-v0.2.8`，6 个平台归档；清单 `rpi-extension.json` 下载 81） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 命令

```text
/goal <目标>                 启动目标模式
/goal start <目标>           显式启动（可加 --notes "补充说明文本"、--tokens 100k）
/goal / /goal status         查看状态与预算
/goal pause                  暂停继续并取消活动运行（宿主支持 Abort 时）
/goal resume                 恢复暂停、受阻或受限的目标
/goal stop                   完成并归档（别名 done、complete）
/goal clear                  清除目标及遗留项目文件
/goal turns <N>              轮次预算（0 清除）
/goal time <dur>             墙钟预算，如 30m / 2h / 1h30m（0 清除）
/goal tokens <N>             Token 预算，如 100k / 1.5m（0 清除）
/goal limit <N> [<dur>]      同时设置轮次和/或时间预算
/goal list                   列出活动和已归档目标
/goal settings               只读查看继续限制
/goal help                   用法
```

`status`、`start`、`pause`、`resume`、`stop`、`done`、`complete`、`clear`、`list`、`help`、`turns`、`time`、`tokens`、`limit`、`settings` 是保留首词；目标文本以它们开头时请使用 `/goal start <目标>`。目标上限 4,000 字符，更长说明请引用文件。

## 工具与状态

| 工具 | 用途 |
| --- | --- |
| `goal` | `start`、`update`、`pause`、`resume`、`complete`、`limit`、`show`、`list` |
| `goal_complete` | 需要精确的当前 `goal_id` 和基于证据的 `summary`；被接受的摘要以 Markdown 展示 |
| `goal_blocked` | 需要当前 `goal_id`、原因、证据与 `repeated_turns >= 3` |
| `goal_wait` | 需要当前 `goal_id` 与原因；让目标静默等待外部事件。`resume_after_ms` 是安全唤醒而非轮询间隔（小于 10000ms 会被钳制） |

| 状态 | 含义 | 自动继续 |
| --- | --- | --- |
| `active` | 正在推进目标 | 是 |
| `waiting` | 等待外部事件或等待截止 | 否 |
| `paused` | 被用户、中止或安全限制暂停 | 否 |
| `blocked` | 有证据的重复外部阻塞 | 否 |
| `usage_limited` | Provider 报告用量/配额限制 | 否 |
| `budget_limited` | 轮次、时间或 Token 预算耗尽 | 否 |
| `complete` | `goal_complete` 或 `/goal stop` 被接受 | 否 |

`/goal resume` 从任何停止状态恢复时会轮换 goal id 并重置安全 epoch；恢复等待中的目标保留 id。

## 运行机制

- **每个会话分支一个目标**：状态保存在当前分支的 `goal-state` 自定义 entry 中，不写项目文件，不会泄漏到其他会话或工作区。
- **只从结算边界继续**：`AgentSettled` 唤醒单个进程级工作器，每个结算边界最多发送一条继续消息；不会在活跃回合中注入继续。
- **显式停止原因**：普通助手文本永远不会完成目标；`goal_complete`、`goal_blocked`、`goal_wait` 都校验当前 goal id。
- **停止立即生效**：`/goal pause` 与限制触发的停止通过宿主 `Abort` 取消正在进行的工作；宿主缺少该能力时会明确报错，并在下一回合边界停止。
- **过期调用被拒绝**：替换、暂停、清除、完成或限制状态切换后，携带旧 goal id 的延迟调用会被拒绝。
- **子 Agent 隔离**：子 Agent 不得管理父目标，其回合不计入父目标轮次。
- 目标会启动重复的付费模型回合并可能修改工作区；默认安全限制不是美元费用上限，请谨慎设置预算。

## 继续限制与宿主验证

继续限制配置文件为 `~/.rpi/agent/goal.json`（`RPI_CODING_AGENT_DIR` 覆盖目录）：

```json
{
  "continuationLimits": {
    "automaticTurns": 25,
    "noProgressTurns": 3
  }
}
```

- `automaticTurns` 统计目标自动工作中的模型响应数（包含工具循环）；`null` 表示 Unlimited（状态栏显示 `Unlimited`）。
- `noProgressTurns` 统计连续无工具的自动输出；通过固定大小指纹比较，不保存原文；`null` 关闭保护。
- 文件缺失时使用默认值且不创建文件；无效文件也使用默认值并在 `/goal settings` 中标记只读，避免拼写错误静默关闭保护。
- 手动修改在下次会话启动或 `/reload` 生效；不支持从 TUI 写文件。

**宿主验证桥**（可选）：嵌入宿主可通过隐藏命令面 `/goal _verify-result` 记录外部验收结果，例如 `{"goalId":"<16-hex>","outcome":"pass"}`，或 `{"goalId":"<16-hex>","outcome":"notSatisfied","reason":"<未满足原因>","nextAction":"<下一步指令>"}`；`notSatisfied` 需要 `nextAction` 并把动作排入目标的待执行动作，`pass` 只记录并清除待执行动作。用户通过 `/goal stop` 停止的目标不会被重新打开。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-goal)
- [WorkrPi Goal 栏](/workrpi/desktop/workspace#问题审批与错误恢复)
- [rpi-goal README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-goal/README.md)
- [rpi-goal 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal)
- [crates.io: rpi-goal](https://crates.io/crates/rpi-goal)
- [GitHub Release: rpi-goal-v0.2.8](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-goal-v0.2.8)
- [扩展目录](/extensions/catalog)

