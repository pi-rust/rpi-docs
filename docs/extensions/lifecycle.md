# 扩展生命周期与事件钩子

> 本页按 [rpi v1.4.0 与同版本 SDK](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 核对。事件编号、回调签名和宿主可选能力以该版本为准。

要知道模型为什么调用两次，先看 [rpi 运行生命周期](/rpi/lifecycle)。本页说明原生扩展何时收到事件、怎样解析载荷、哪些回调能改变宿主行为，以及何时释放资源。

| 目标 | 选用的入口 |
| --- | --- |
| 启动前检查依赖，缺失时阻止启动 | `BeforeTuiStart` 与 `EVENT_HANDLER_ABORT` |
| 为每个会话启动和关闭服务 | `SessionStart`、`SessionShutdown`，例如 [rpi-server](/extensions/packages/rpi-server) |
| 统计模型请求或读取新提示 | `BeforeProviderRequest`、`AfterProviderResponse`、`BeforeAgentStart` |
| 审批单次工具调用 | `ToolCall`，参阅[工具审批](#tools) |
| 更新回合计数、结束忙碌状态 | `TurnEndPayload` 统计回合，`AgentSettled` 确认主通道运行结束 |
| 热重载后安全回收线程和注册上下文 | `register_plugin_lifecycle` 的 `begin` 和 `finish` |

## 加载、注册与会话启动 {#startup}

1. 宿主根据资源配置发现动态库，检查二进制接口（ABI），调用 `rpi_plugin_register`。可用 `export_plugin!` 定义入口。检查 `PluginApi` 的可选字段和每次注册的返回值，缺少必要能力时返回错误。
2. 在注册阶段用 `register_event_handler` 订阅事件。要返回技能、提示词和主题路径，使用专门的 `register_resources_discover`，宿主在启动或重载时合并结果。
3. 内置交互终端在初始化前调用 `BeforeTuiStart`，界面与按键处理就绪后调用 `SessionStart`。会话内可执行多次运行，正常关闭时调用 `SessionShutdown`。

| 入口 | 生命周期的差异 |
| --- | --- |
| `rpi --native-tui` | 内置交互路径执行上述三个阶段。启动被否决时不会进入正常会话，已分配的资源也要能回收 |
| `rpi --mode rpc`、`rpi --server` | 原生无头路径同样执行 `BeforeTuiStart` 和 `SessionStart`。收到前者不能推断存在终端窗口。`rpi-server` 在后者启动监听 |
| `rpi --console` | 会经过交互启动检查与退出清理，不能依赖内置 TUI 就绪时才派发的 `SessionStart` |
| `rpi --connect` | 客户端不加载本地扩展。要观察工具和模型事件，请在执行 Agent 的服务端加载扩展 |
| `rpi -p`、`rpi --mode json -p` | 原生批处理分支直接执行提示，跳过上述三个交互启动和关闭钩子。前者输出最终回复，后者输出 JSON 事件 |
| 独立前端、共享宿主或自嵌入程序 | 以对应宿主接入的回调为准。直接创建 `rpi-agent` 时使用 `AgentEvent`，无需加载本机扩展 |

## SDK 的 38 个事件标签 {#tags}

`EventTag` 是扩展可以识别的标签集合。下表按使用场景分组，编号顺序不表示触发顺序。宿主、版本和运行模式决定实际派发范围。

| 场景 | 事件标签 | 处理建议 |
| --- | --- | --- |
| 启动与会话 | `BeforeTuiStart`、`SessionStart`、`SessionShutdown` | 无载荷。用于启动检查、初始化和会话清理 |
| 会话切换 | `SessionBeforeSwitch`、`SessionBeforeFork` | 新建、导入、切换或分叉前通知。操作仍可能取消 |
| 会话树 | `SessionBeforeTree`、`SessionTree` | 导航前与成功改变分支后。后者可用来刷新分支缓存 |
| 压缩 | `SessionBeforeCompact`、`SessionCompact` | 压缩前与写入压缩记录后。失败或未提交时没有成功通知 |
| 新提示与模型 | `BeforeAgentStart`、`BeforeProviderRequest`、`BeforeProviderHeaders`、`AfterProviderResponse` | 用 `data_text()` 读取可用的 JSON，按需选取字段并脱敏 |
| Agent 循环与运行 | `AgentStart`、`AgentEnd`、`AgentSettled` | 前两个对应单次循环，最后一个来自主通道运行结束。三者都是空通知 |
| 回合 | `TurnStart`、`TurnEnd`、`TurnEndPayload` | 需要回合统计时单独订阅 `TurnEndPayload`，避免重复计数 |
| 消息 | `MessageStart`、`MessageUpdate`、`MessageEnd` | 用 `message_text()`。更新携带模型流事件，客户端要自行累计增量 |
| 工具调用 | `ToolExecutionStart`、`ToolCall`、`ToolExecutionUpdate`、`ToolExecutionEnd` | 前三者用 `tool_call()`，结束用 `tool_result()`。按调用 ID 关联 |
| 用户交互 | `Input`、`EditorChange`、`UiPromptStart`、`UiPromptEnd`、`ModelSelect` | 按键路由、编辑器变化、交互对话框打开和关闭、模型选择。`EditorChange` 只含 `chars`、`empty`，不含草稿正文 |
| 依赖宿主接入 | `ProjectTrust`、`ResourcesDiscover`、`SessionInfoChanged`、`Context`、`ThinkingLevelSelect`、`ToolResult`、`UserBash` | SDK 声明了这些标签，标准路径不保证逐个派发。资源发现和工具结果改写应使用专用注册接口 |

会话树相关通知在当前原生路径中没有业务载荷。分支导航和压缩在交互终端及相应 RPC 操作中有前后通知。通过 `--fork` 启动和通过扩展运行时动作切换、分叉或导航时，不要依赖同样的事件序列。需要当前分支时可按宿主能力查询 `GetSessionBranch`。

### 新提示、模型请求与回合载荷 {#provider}

在模型请求路径中，宿主识别新用户提示后，在该提示的首次 `BeforeProviderRequest` 之前发送 `BeforeAgentStart`。同一提示经过工具回合可能触发多次模型请求。不要用事件名推断 `BeforeAgentStart` 一定先于底层循环的 `AgentStart`。

- 观察 `BeforeAgentStart` 时可读取 `prompt`、`imageCount`、`systemPrompt`、`sessionId`、`host` 等字段。要修改本次系统提示，使用 `register_before_agent_start` 的返回通道。
- `BeforeProviderRequest` 和 `BeforeProviderHeaders` 可能含凭据、请求头和完整消息。建议只记录模型名、耗时、计数等必要字段。`AfterProviderResponse` 提供最终助手消息。
- 回调只借用 `StablePluginEvent`。使用 SDK 的 `EventView` 按标签读取所需字段，在返回前复制要保存的数据。不要释放宿主字符串，不要假定空载荷可解析为 JSON。

`TurnEnd` 是无载荷通知。支持 `TurnEndPayload` 的宿主另行派发以下形态的数据。旧宿主可能只有前者。

```json
{"outcome":"stop","stopReason":"toolUse","toolResultCount":1,"pendingMessages":0}
```

这个回合产生了一个工具结果，排队消息数为零，模型仍可能进入下一轮。`outcome` 为 `stop` 时，`stopReason` 可以是 `stop`、`toolUse` 或 `length`。另两类 `outcome` 是 `aborted` 和 `error`。需要最终运行结果时参阅[运行状态](/rpi/lifecycle#outcomes)。`RetryScheduled` 是核心 `AgentEvent`，没有对应的扩展标签。

## 回调返回值与等待时间 {#veto}

| 分发路径 | 处理结果 | 单个处理器的等待时间 |
| --- | --- | --- |
| `BeforeTuiStart` | 第一个 `EVENT_HANDLER_ABORT` 停止本阶段分发，原生启动路径以退出码 `3` 退出 | 5 秒 |
| `SessionStart`、会话树等生命周期通知 | 否决只作记录，宿主继续操作 | 通过异步生命周期分发时为 10 秒 |
| `SessionShutdown` | 否决不会阻止关闭 | 通过异步生命周期分发时为 15 秒 |
| `ToolCall` 审批 | 只有 `EVENT_HANDLER_CONTINUE` 放行。否决、错误或超时都会阻止这次调用 | 600 秒，允许等待人工决定 |
| `Input` 按键路由 | `EVENT_HANDLER_CLAIMED` 表示已消费，`EVENT_HANDLER_CONTINUE` 交给后续处理 | 及时返回 |
| 消息等普通观察事件 | 返回 `EVENT_HANDLER_ERROR` 会记录错误。返回 `EVENT_HANDLER_ABORT` 也不能取消运行 | 不套用上述异步生命周期超时 |

生命周期处理器超过等待时间后，宿主可以继续，后台阻塞线程可能仍在执行。扩展要为自身的网络和文件操作设置期限。不要让 panic 跨越 ABI 边界。

## 工具审批与单次调用 {#tools}

`ToolExecutionStart` 表示宿主开始处理一次调用。参数校验或 `ToolCall` 审批仍可能阻止执行。要控制文件写入等副作用，订阅审批路径。要改写模型最终看到的结果，使用 `register_tool_result`。要显示执行结果，订阅 `ToolExecutionEnd` 并检查 `is_error`。

| 工具分支 | 有效调用句柄的生命周期 |
| --- | --- |
| 成功或失败 | `execute` 返回句柄，宿主反复调用非阻塞的 `poll`，得到最终结果或错误后调用一次 `destroy` |
| 取消 | 宿主观察到取消请求后调用 `cancel`，再调用 `destroy`。后台任务应尽快停止并避免访问已释放状态 |
| 审批拒绝 | 工具本体不执行，仍可能收到带错误的 `ToolExecutionEnd` |

`poll` 返回 `StepResult`。`Pending` 可携带进度，宿主稍后再轮询。`Done` 提供最终结果，`Err` 提供错误文本。即使某次轮询返回成功，若宿主在接收结果时已经观察到取消，仍会执行取消分支。`destroy` 必须安全释放句柄。

在同时接入扩展和宿主审批时，扩展的 `ToolCall` 检查先执行，只有通过的调用才进入宿主审批。结果转换还要处理失败结果。不要通过记录原始参数或结果来调试包含密钥、文件正文或用户数据的调用。参阅[工具适配器](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/tool.rs)。

每个调用句柄只持有本次工作的状态。工具可能并行运行，注册级共享资源需同步访问。详见[工具上下文与参数](/extensions/authoring#工具生命周期)。

## 实测一个只观察事件的扩展 {#example}

在 [pi-rust v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 源码目录 `pi-rust` 的上级目录中，用 Rust 1.88 或更新版本运行 `cargo new --lib --edition 2021 lifecycle-observer`，进入该目录。在生成的 `Cargo.toml` 中保留 `[package]`，将原有的 `[dependencies]` 部分替换为以下内容。

```toml
[lib]
crate-type = ["cdylib"]

[dependencies]
rpi-plugin-sdk = { path = "../pi-rust/crates/rpi-plugin-sdk" }
```

用下列代码替换 `src/lib.rs`。处理器只返回继续，由宿主记录调用。这样不会把提示词或凭据写入日志，也不会向 RPC 的标准输出混入调试文字。

<<< @/snippets/lifecycle-observer.rs

在已配置模型的机器上用 Bash 测试。这里用 `stop` 关闭原生 RPC 循环，无需发送模型请求。默认 Cargo 输出目录下，macOS 的文件后缀是 `.dylib`，Linux 是 `.so`，Windows 的文件名是 `lifecycle_observer.dll`。

```bash
cargo build
plugin=target/debug/liblifecycle_observer.dylib
if [ "$(uname -s)" = Linux ]; then plugin=target/debug/liblifecycle_observer.so; fi
export RPI_EVENT_LOG=1
export RPI_EVENT_LOG_PATH="$PWD/events.jsonl"
printf '%s\n' '{"id":"exit","type":"stop"}' | rpi --local-only --extension "$plugin" --mode rpc
rpi events path
rpi events tail
```

检查最近一次运行。正常情况下依次出现 `BeforeTuiStart`、`SessionStart`、`SessionShutdown`，`result` 为 `Continue`。没有提交提示，因此不会出现 `AgentStart`。按 `Ctrl+C` 停止跟踪。要观察回合，用相同的扩展参数运行 `rpi --local-only --extension "$plugin" --native-tui`，提交一个问题后退出。

日志是扩展处理器调用记录，只记录已注册且经过相应分发路径的事件。先核对 `plugin`、`event`、`result` 和 `duration_ms`，再排查加载失败、平台限制、超时或当前模式没有派发。测试后用 `unset RPI_EVENT_LOG RPI_EVENT_LOG_PATH` 恢复默认设置。

### 如何解读事件日志 {#diagnosis}

下面截取观察扩展的一条日志，省略了时间戳。耗时仅作示例。

```json
{"event":"SessionStart","plugin":"liblifecycle_observer","result":"Continue","duration_ms":0}
```

`duration_ms` 是本次处理器调用的耗时，不包含后续模型生成时间。`Continue` 表示处理器正常返回。服务是否启动、工具是否执行成功，仍需分别检查实际结果。

| 现象 | 判断与下一步 |
| --- | --- |
| 只有 `TurnEndPayload`，没有 `TurnEnd` | 示例只订阅带载荷的标签。两者需要分别注册 |
| 模型请求多次，`BeforeAgentStart` 只出现一次 | 模型桥接按时间戳识别新用户提示。统计模型请求用 `BeforeProviderRequest`，统计回合用 `TurnEndPayload` |
| 多次 `AgentEnd` 后只有一次 `AgentSettled` | 先看[重试轨迹](/rpi/lifecycle#wire)和运行 ID，再判断是否重复完成 |
| 模型生成了工具调用，文件却没有变化 | 检查参数校验、审批结果、`is_error` 和最终工具结果。开始事件本身无法证明工具已经执行 |
| 出现 `Timeout` 后还有后台活动 | 阻塞回调可能仍在运行。为后台工作增加取消检查和截止时间 |
| 重载后不再收到事件 | 检查新实例的注册结果、平台过滤和当前宿主，旧的注册可能已经进入清理阶段 |

## 注册与卸载 {#unload}

关闭会话、`/new`、`/reload`、`rpi dev` 监听到变更，或入口在部分注册后返回错误，都可能触发本次注册的清理。`SessionShutdown` 适合结束会话工作。对于仍有线程或回调在运行的动态库，按宿主能力使用 ABI v4 的可选 `register_plugin_lifecycle`。

1. **注册**。把扩展自己分配的上下文交给 `register_plugin_lifecycle`，检查成功后再启动后台工作。安装失败时自行回收。`api.user_data` 由宿主拥有。
2. **`begin`**。拒绝新工作并通知现有任务退出。允许重复调用，保持非阻塞，不等待线程、不回调宿主。
3. **`finish`**。相关工具、分发器和正在执行的调用释放保活引用后，宿主在清理线程调用它。在这里等待后台工作结束，释放上下文并返回 `0`。若无法确认安全退出，保留仍被使用的上下文并返回非零，宿主会保留动态库与宿主回调上下文直到进程退出。

共享宿主里旧注册的清理可能与新注册并行。只回收本次注册拥有的资源，不要假定最后一个会话结束就会卸载整个动态库。

[事件定义](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/lib.rs) · [事件转换与分发](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/translate.rs) · [模型回调](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/provider_hooks.rs) · [会话与结算](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/session.rs) · [扩展清理约定](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/docs/extensions/lifecycle.md)
