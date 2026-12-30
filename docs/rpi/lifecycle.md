---
description: "用事件轨迹区分 rpi 会话、运行和回合，判断工具执行、重试、中止与最终结算，了解何时检查 RPC 的 agent_settled。"
---

# rpi 运行生命周期

> 本页以 [rpi v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 的原生运行路径为准。示例和源码链接使用同一版本。终端、RPC 客户端和扩展看到的事件范围不同。

**一次会话可以包含多次运行，一次运行可以包含多个回合。** 例如，你让 rpi 写入一个文件。模型第一轮请求 `write`，第二轮根据工具结果报告写入情况。回答结束后，你可以在原会话追问。

```text
会话
├─ 第一次运行 · 写入文件
│  ├─ 回合 1 · 模型 → write → 工具结果
│  └─ 回合 2 · 模型 → 最终答复
└─ 第二次运行 · 追问文件内容
   └─ 回合 1 · 模型 → 解释
```

| 你关心的问题 | 应该看哪里 |
| --- | --- |
| 启动时加载了哪些资源，在哪里执行命令？ | [启动与建立会话](#startup) |
| 一条消息为什么会出现多个开始和结束事件？ | [两轮执行示例](#trace)与[事件表](#events) |
| 脚本接到 `response` 后可以报告成功吗？ | [输出模式与实测重试轨迹](#wire) |
| 工具已结束，界面为何还显示运行中？ | [工具、排队与下一轮](#tools) |
| 何时能报告完成、失败或中止？ | [运行结果与重试](#outcomes) |
| 要订阅事件、阻止工具调用或清理扩展？ | [扩展生命周期与事件钩子](/extensions/lifecycle) |

## 启动与建立会话 {#startup}

以下以本地、启用会话持久化的 rpi 为例。库的使用者可以单独创建 `rpi-agent`，按需接入负责会话、队列和持久化的 `rpi-harness`。

| 阶段 | rpi 做什么 | 你可以控制什么 |
| --- | --- | --- |
| 选择入口 | 解析参数，确定交互终端、单次运行或原生 RPC 等模式 | `rpi`、`rpi -p "问题"`、`rpi --mode rpc`。`rpi --connect` 会提前进入[远程客户端](/extensions/guides/remote)，后续 Agent 生命周期在服务端发生 |
| 确定运行环境 | 根据工作目录、项目信任和配置选择模型、凭据及可用资源 | 用 `--provider`、`--model`、`--tools` 选择供应商、模型和工具。见[配置与模型](/rpi/configuration) |
| 打开会话 | 新建会话，或从已有会话的当前分支重建上下文 | `--continue` 继续最近会话，`--resume` 手动选择，`--session` 指定会话，`--fork` 从历史分叉 |
| 准备运行 | 加载扩展，合并工具、技能、提示词与上下文文件，为模型调用准备上下文 | [资源管理](/rpi/resources)说明项目级资源与全局资源的选择。`--no-extensions` 会跳过原生扩展加载 |
| 等待请求 | 在交互终端等待输入，在 RPC 模式等待命令，或直接处理单次提示 | 终端与 RPC 的启动钩子有差异，见[各入口的事件范围](/extensions/lifecycle#startup) |

这些阶段描述职责。共享宿主可以复用已加载的资源，切换会话也不需要重启整个进程。`--no-session` 适合临时任务，退出后不能从该次内存会话恢复。

## 从输入到两轮模型响应 {#trace}

下面是直接使用 `rpi-agent` 运行离线工具示例时的事件顺序。示例脚本让模型先调用 `write`，再回答写入结果。表中合并了连续的 `message_update`。

| 时间顺序 | 发生的事 | 观察到的事件 |
| --- | --- | --- |
| 1 | Agent 开始处理输入，进入第一轮 | `agent_start` → `turn_start` |
| 2 | 记录用户消息 | `message_start` → `message_end` |
| 3 | 模型逐步生成助手消息，其中包含 `write` 的参数 | `message_start` → 多次 `message_update` → `message_end` |
| 4 | 处理工具调用并得到结果 | `tool_execution_start` → `tool_execution_end` |
| 5 | 把工具结果作为消息放回上下文，结束第一轮 | `message_start` → `message_end` → `turn_end` |
| 6 | 第二轮模型读到工具结果并生成答复 | `turn_start` → `message_start` → 多次 `message_update` → `message_end` |
| 7 | 没有更多工具调用或排队消息，本次循环结束 | `turn_end` → `agent_end` |

这里共有 **1 次 Agent 循环、2 个回合、4 条消息、1 次工具调用**。在 Harness 路径中，用户提示可能在进入循环前已写入会话，因此扩展未必看到第 2 步。要读取新提示可用 [`BeforeAgentStart`](/extensions/lifecycle#provider)。

### 离线复现

在 [pi-rust v1.4.0 源码仓库](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 根目录运行以下示例。构建时需要 Rust 工具链和依赖，模型回复由本地 `FauxProvider` 生成，无需模型密钥。

```sh
cargo run --locked -p minimal
cargo run --locked -p tools-example
```

`minimal` 生成两条消息并确认 `AgentEnd`。`tools-example` 在临时目录真实写入 `out.txt`，核对内容后清理，最终有四条消息。原示例只打印摘要。要逐条观察，在 `examples/tools/src/main.rs` 中将清空事件队列的循环改成以下代码，或运行 [SDK 完整示例](/rpi/sdk#agent-events)。

```rust
while let Ok(event) = rx.try_recv() {
    println!("{}", event.type_tag());
}
```

## Agent 循环的事件表 {#events}

`rpi-agent` 的 `AgentEvent` 通过广播发送给进程内订阅者。第二列是 `type_tag()` 返回的名称。原生 RPC 会按协议转换字段，扩展则通过独立的 [`EventTag` 接口](/extensions/lifecycle#tags)接收通知。

| Rust 事件 | 事件名 | 怎样使用 |
| --- | --- | --- |
| `AgentStart` | `agent_start` | 一次循环开始，初始化本次输出和计时 |
| `TurnStart` | `turn_start` | 新一轮助手回复开始，重置本轮工具计数 |
| `MessageStart` | `message_start` | 按消息角色区分用户、助手、工具结果或自定义消息 |
| `MessageUpdate` | `message_update` | 渲染助手的文本、思考或工具参数增量。直接订阅 Rust 事件时也能取得部分消息快照 |
| `MessageEnd` | `message_end` | 以完整消息校准显示，助手仍可能要求调用工具 |
| `ToolExecutionStart` | `tool_execution_start` | 记录调用 ID、工具名和参数，调用还可能被校验或审批拒绝 |
| `ToolExecutionUpdate` | `tool_execution_update` | 可选的部分结果，短工具可能一次也不发送 |
| `ToolExecutionEnd` | `tool_execution_end` | 按 `tool_call_id` 匹配最终结果，检查 `is_error` |
| `TurnEnd` | `turn_end` | 读取本轮助手消息、按原顺序排列的工具结果及排队消息数 `pending_messages` |
| `RetryScheduled` | `retry_scheduled` | 查看重试序号 `attempt`、上限 `max_retries`、等待毫秒数 `delay_ms` 和错误 |
| `AgentEnd` | `agent_end` | 读取本次循环产生的消息。使用 Harness 时，还要看外层运行结果 |

先调用 `agent.subscribe()`，再提交提示。长任务应同时消费事件。广播缓冲有限，收到 `Lagged` 表示漏掉了事件，应重新读取状态。历史会话保存的是消息和会话记录，不能用来逐个回放每次流式更新。

## 输出模式与完成信号 {#wire}

同一条提示在不同接口上有不同的完成信号。下表针对 `v1.4.0` 的原生入口。请先确定消费的是哪种事件流。

| 入口 | 运行中能看到什么 | 怎样确认完成 |
| --- | --- | --- |
| `rpi -p "问题"` | 主要输出最终回复，适合简单脚本 | 等进程退出，检查退出码与错误输出 |
| `rpi --mode json -p "问题"` | 每行一个 JSON 对象，包含 `run_start`、模型和工具事件 | 用 `run_end` 的 `lane`、`runId`、`outcome` 和 `leafId` 关联终态，读取最后的 `result`。挂起没有 `run_end`，同时检查 `result.outcome` 与进程退出状态 |
| `rpi --mode rpc` | `ready`、命令 `response`、会话与 Agent 事件 | 对启动执行的 `prompt`，先检查命令是否被接受，再等相应的 `agent_settled`。检查 `outcome`、`error` 和 `aborted`，需要时读取 `finalText`、`pendingResume`、`reclaimed` |
| `rpi-server` | 外层 JSON-RPC 请求和 `method: "event"` 通知 | 先订阅。通过 `params.subscriptionId` 区分订阅，取出 `params.event` 后按原生 RPC 处理。参阅[远程协议](/extensions/packages/rpi-server#events) |
| 原生扩展 | `AgentEnd` 和 `AgentSettled` 等通知 | `AgentSettled` 来自主通道的 `RunEndEvent`，自身没有载荷。不要在扩展事件上读取 RPC 的 `outcome` 字段 |

### 用一条提示跟踪 RPC

在配置好模型后，执行 `rpi --mode rpc`，等待 `ready`，再向标准输入写入一行。这个例子会使用模型额度。

```json
{"id":"demo-1","type":"prompt","message":"Reply with OK."}
```

1. 收到 `type: "response"`、`id: "demo-1"` 后检查 `success`。命令被拒绝时直接处理错误。`accepted: true` 只确认接收。若返回 `disposition: "queued"`，保留 `entryId` 和 `queue`，不要假设每条排队消息都独占一次运行。
2. 对本例直接启动的执行，用 `requestId: "demo-1"` 关联 `agent_settled`。`executionId` 代表执行，`runId` 代表底层运行，两者都可能为空。结果为 `suspended` 时仍需处理延期响应。`get_state` 一类查询只需读取命令响应。
3. 处理结束后发送 `{"id":"exit","type":"stop"}` 退出。不要把 `stop` 紧跟在 `prompt` 后发送，它可能中止当前任务。

### 实测一次可重试错误

在本地测试中，模拟的 OpenAI 兼容服务第一次返回 HTTP 503 和 `overloaded`，第二次正常返回。测试将 `maxRetries` 设为 `1`、`baseDelayMs` 设为 `10`。以下是 `--mode json -p` 的观测顺序，省略了消息和回合事件。

```text
run_start
  agent_start → agent_end
  retry_scheduled
  agent_start → agent_end
run_end (completed)
result (completed)
```

这一次运行产生了两次 `agent_end`。同一测试在 RPC 模式中只收到一次 `agent_settled`，观察扩展也只收到一次 `AgentSettled`。若按 `agent_end` 统计完成的任务，会把这次任务计算两遍。不同事件流由独立的接收器消费，跨流关联应以标识和状态为准。参阅[原生输出实现](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/modes.rs)。

## 工具、排队与下一轮 {#tools}

1. 模型生成工具调用。rpi 查找工具、准备并校验参数，再执行适用的[工具审批钩子](/extensions/lifecycle#tools)。输出因长度限制截断时，未完成的调用会得到错误结果，工具不会执行。
2. 工具可以报告进度。执行结束后，结果作为独立的工具消息加入上下文。并行工具可能按完成顺序发出 `ToolExecutionEnd`，结果消息按模型发起调用的顺序写入。用调用 ID 配对，避免把先完成的结果算到另一个工具上。
3. 工具返回后，模型通常还要读取结果并决定下一步。单个工具报错后，模型仍可能更正参数或解释失败原因。判断本次运行是否成功要看外层结果。

### 运行中收到新消息 {#queues}

`rpi-harness` 的 `SendMessageOptions` 用 `deliverAs` 选择投递时机。下表使用 JSON 字段值。终端快捷键和 RPC 命令各有自己的参数，不能直接互换。

| 投递方式 | 进入模型上下文的时机 | 例子 |
| --- | --- | --- |
| `steer` | 运行中在下一个可接收引导消息的模型请求前加入，不会抢断正在执行的工具 | 正在找配置时补充「只看生产环境」 |
| `followUp` | 当前工具调用和引导消息处理完之后再继续 | 写完配置后再要求解释差异 |
| `nextTurn` | 等下一次显式提示，优先于 `triggerTurn` | 附加资料供下次提问使用 |

默认 `deliverAs` 是 `steer`。省略 `triggerTurn` 时，空闲状态只追加上下文，运行中按投递方式处理。显式 `false` 不会触发新的模型回合。`TurnEnd.pending_messages` 是当时仍在引导和后续队列里的消息数，不能用来判断所有工作都已完成。

## 运行结果、重试与中止 {#outcomes}

`rpi-harness` 把一个会话中的执行工作分配给运行通道（lane），默认主通道名为 `main`。`RunStartEvent` 带有 `lane` 和 `run_id`。同一次运行可能包含重试，订阅时用这两个字段关联开始与结束。

| 状态 | 含义 | 调用方怎样处理 |
| --- | --- | --- |
| `Completed` | 本次运行正常结束 | 展示结果，仍需根据任务目标核对实际产物 |
| `Aborted` | 用户或宿主中止运行 | 停止等待，检查已写入的文件和已发出的请求。取消不会自动回滚 |
| `Failed` | 本次运行以错误结束 | 查看错误和重试记录，核对副作用后再决定是否重发 |
| `Suspended` | 正在等待可延期的模型响应，运行仍然打开 | 保留返回的 `deferred` 句柄，通过 `resume` 继续，不要重复提交原提示 |

前三种状态会产生 `RunEndEvent`，包含 `lane`、`run_id`、`outcome` 和当前分支的 `leaf_id`。挂起时没有 `RunEndEvent`。可重试错误发生时，Harness 可以安排退避并再次尝试。每次尝试的 `AgentEnd` 都可能先于这次运行的最终结果。rpi 将 `main` 通道的 `RunEndEvent` 转为扩展通知 `AgentSettled`，通知本身不携带成败信息。

### 如何判断请求被接受、挂起或完成 {#settlement}

先处理 `prompt_text(...).await` 返回的 `HarnessResult`。外层 `Err` 表示提交或执行路径出错，例如通道忙或写入失败，此时没有可直接读取的 `RunResult`。外层 `Ok` 返回 `run_id` 和 `HarnessRunOutcome`，仍需检查 `outcome`。

| Harness 事件 | 字段 | 能确认什么 |
| --- | --- | --- |
| `run_start` | `lane`、`run_id` | 运行已进入启动路径。该通知早于 `operation_started` 写入，不能用它证明记录已持久化 |
| `compaction_progress` | `lane`、`manual`、`active` | `manual` 标记手动压缩，`active` 从真变假只表示该阶段结束。检查压缩结果或提交记录才能判断成功 |
| `run_end` | `lane`、`run_id`、`outcome`、`leaf_id` | 正常终态路径已提交 `operation_finished`。回调执行时该通道仍被占用，应在当前操作返回后再提交下一次运行 |

- **读取终态**。`get_result(&run_id)` 从会话记录读取可用结果。`Ok(None)` 只表示暂无可读终态，不能由此推断某个 ID 仍在运行。`Failed` 的 `final_entry_id` 和 `final_message` 都可能缺失，请保留结构化错误。
- **请求取消**。`request_abort(&run_id)` 返回 `true` 表示取消请求已送达匹配的活动运行。等最终结果确认是否为 `Aborted`。若需核实单次工具的记录，用 `inspect_execution(&tool_call_id)` 查找调用与已保存的结果。
- **恢复挂起**。把最新 `deferred.id` 或当前挂起消息的条目 ID 交给 `resume`。再次挂起时保存替换后的句柄。若轮询返回待执行的工具调用，Harness 可能在新的运行 ID 下继续，请使用实际返回的 `run_id`。

参阅 [Harness 订阅与结果回读示例](/rpi/sdk#harness-events)和[模型请求重试参数](/rpi/configuration#retry)。

## 压缩、恢复与关闭 {#session}

- **压缩上下文**。Harness 可在保存新提示后、发起模型请求前检查预算，也可在工具结果返回后检查下一轮所需的空间。手动 `/compact` 可提前生成摘要。压缩保留近期消息和摘要，原始历史仍保存在会话树中。参阅[压缩配置](/rpi/configuration#上下文压缩)。
- **恢复与分叉**。`rpi --continue` 继续最近的会话，`rpi --resume` 选择历史，`rpi --fork` 从指定位置另建会话。异常退出后以已提交的会话记录为准。外部工具可能已产生副作用，恢复前请核对文件、作业或远端状态。
- **退出**。结束一次运行后，交互会话仍可接收新输入。关闭会话时，宿主通知扩展释放会话资源。扩展重载、会话关闭和动态库卸载有各自的清理时机，详见[注册与卸载](/extensions/lifecycle#unload)。

### 为什么出现 `resume 1 of 3` {#recovery}

打开已有会话时，Harness 检查 `main` 通道未完成的操作并修复记录。若中断发生在重试等待期间、还没有生成任何回复，或当前分支仍需要模型继续处理工具结果或排队消息，宿主可能得到待续跑标记。内置交互终端在启动时没有初始提示且存在标记时尝试续跑。原生 RPC 客户端可以发送 `resume_pending`。

`Continuing the run that was interrupted (resume 1 of 3).` 表示同一中断链的第一次续跑。`resumedFrom` 记录链的起点，`resumeAttempt` 记录次数，最多续跑三次。续跑会使用模型额度，也可能执行工具。已有助手回复位于分支末尾时，最终检查会拒绝直接续跑。`--resume` 选择历史会话、`resume_pending` 续跑中断任务、`resume` 轮询挂起请求，三者用途不同。

### 崩溃时，工具到底执行了吗 {#replay}

持久化路径先提交包含工具调用的助手消息，再记录 `tool_started`，这样恢复时能定位到具体调用。进程可能在外部操作生效后、结果写入前中断。仅凭开始记录无法判断文件是否写入或请求是否已送达。

| 恢复时可见的信息 | 恢复策略 |
| --- | --- |
| 已有匹配的结果记录 | 使用已提交结果，避免重复执行 |
| 结果缺失，原记录和当前工具声明都为 `ToolReplay::Safe` | 只有工具可用且恢复路径允许时才可重放。注册了前置审批钩子时，打开已有会话的修复路径不会直接绕过审批重跑 |
| 结果缺失，任一侧为 `Never`、工具不可用或没有安全声明 | 默认 `Never`。恢复记录会标明结果未知。先核对文件差异、远程任务 ID 或业务回执，再决定是否手动重试 |

[中断恢复测试](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/tests/harness_run_e2e.rs)覆盖流式输出中断、重试等待时崩溃、重复打开同一会话及工具重放。[挂起与结算测试](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/tests/deferred_settlement.rs)覆盖多次轮询与终态通知。

## 对照源码

[Agent 循环](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/agent_loop.rs) · [AgentEvent 定义](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/events.rs) · [运行状态与事件](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/events.rs) · [会话与恢复](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/agent_harness.rs) · [远程事件消费](/extensions/packages/rpi-server#events)
