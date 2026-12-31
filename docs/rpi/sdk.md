---
pageClass: sdk-page
title: "用 Rust SDK 嵌入 rpi Agent"
description: "使用 rpi-agent、rpi-ai 和 rpi-harness 构建 Rust 智能体，订阅运行事件，接入工具，并用离线 Provider 验证会话和持久化结果。"
---

# SDK 集成

rpi 是 library-first 的 Agent 运行时。你可以只依赖需要的 crate，在自己的 Rust 程序里构建 Agent，或把同一套工具打包成全局 `rpi` 可加载的扩展。

## Crate 地图

以下按 [pi-rust v1.6.0 工作区清单](https://github.com/bigfish1913/pi-rust/blob/v1.6.0/Cargo.toml)列出 `crates/` 下的 **11 个产品 crate**。`examples/` 下的 4 个示例包另计。编译 v1.6.0 需要 Rust 1.101 或更新版本。[下方事件示例](#agent-events)仍使用 v1.4.0 和 Rust 1.88+。

**从哪里开始？** 在自己的进程中运行 Agent，先选 `rpi-agent` 和 `rpi-ai`。需要内置文件和命令工具再加 `rpi-tools`，需要持久化会话和压缩再选 `rpi-harness`。编写动态库扩展从 `rpi-plugin-sdk` 开始。

### 直接依赖怎么读 {#dependencies}

按 Cargo 依赖树从上往下读。每一级缩进表示上一层直接依赖这一层。例如，模型配置由 `rpi-runtime` 解析，会话日志由 `rpi-harness` 通过 `rpi-durable` 写入。

```text
rpi-cli
├── rpi-runtime
│   └── rpi-ai
├── rpi-harness
│   ├── rpi-durable
│   └── rpi-tools
│       ├── rpi-agent
│       │   └── rpi-ai
│       └── rpi-plugin-sdk
├── rpi-extensions
│   ├── rpi-agent
│   ├── rpi-ai
│   └── rpi-plugin-sdk
└── rpi-tui
```

上图节选了部分依赖路径。下表只列各 `Cargo.toml` 声明的工作区内直接依赖，合并不同平台的同名条目，排除第三方、构建和开发依赖。“—” 表示未直接依赖其他产品 crate。点击名称查看该版本的 Rust API。

| Crate 与 API | 职责 | 直接依赖的产品 crate |
| --- | --- | --- |
| [`rpi-ai`](https://docs.rs/rpi-ai/1.6.0/rpi_ai/) | 模型、消息、流式事件、`Provider` 接口和协议适配 | — |
| [`rpi-runtime`](https://docs.rs/rpi-runtime/1.6.0/rpi_runtime/) | 模型目录、凭据解析、模型选择与执行绑定 | `rpi-ai` |
| [`rpi-agent`](https://docs.rs/rpi-agent/1.6.0/rpi_agent/) | Agent 循环、`AgentTool` 接口、事件、队列与取消 | `rpi-ai` |
| [`rpi-tools`](https://docs.rs/rpi-tools/1.6.0/rpi_tools/) | 内置读写、编辑和命令工具，执行环境 `ExecutionEnv` | `rpi-agent`、`rpi-ai`、`rpi-plugin-sdk` |
| [`rpi-durable`](https://docs.rs/rpi-durable/1.6.0/rpi_durable/) | 检查点校验、进度投影、日志写入与存储 | — |
| [`rpi-harness`](https://docs.rs/rpi-harness/1.6.0/rpi_harness/) | `AgentHarness`、会话树、压缩、运行恢复与结算 | `rpi-agent`、`rpi-ai`、`rpi-durable`、`rpi-tools` |
| [`rpi-plugin-sdk`](https://docs.rs/rpi-plugin-sdk/1.6.0/rpi_plugin_sdk/) | 原生扩展的 C ABI、注册接口与可选开发辅助功能 | `rpi-ai`（仅 `provider`） |
| [`rpi-extensions`](https://docs.rs/rpi-extensions/1.6.0/rpi_extensions/) | 宿主侧动态库加载与工具、事件的跨 ABI 桥接 | `rpi-agent`、`rpi-ai`、`rpi-plugin-sdk` |
| [`rpi-tui`](https://docs.rs/rpi-tui/1.6.0/rpi_tui/) | 终端组件库，提供编辑器、布局和对话渲染 | — |
| [`rpi-cli`](https://docs.rs/rpi-cli/1.6.0/rpi_cli/) | 组装宿主，提供 `rpi` 可执行文件、终端与 RPC 等运行模式 | `rpi-agent`、`rpi-ai`、`rpi-extensions`、`rpi-harness`、`rpi-plugin-sdk`、`rpi-runtime`、`rpi-tools`、`rpi-tui` |
| [`rpi-telemetry`](https://docs.rs/rpi-telemetry/1.6.0/rpi_telemetry/) | 独立的 span 和事件接口，默认实现为空操作 | — |

### 容易混淆的边界 {#boundaries}

- **模型与会话**　`rpi-runtime` 负责解析宿主提供的配置与凭据。`rpi-harness` 组织会话，通过 `rpi-durable` 写入日志。`rpi-cli` 直接依赖 8 个产品 crate，经 `rpi-harness` 间接引入 `rpi-durable`。`rpi-harness` 的 `durable-sqlite` 特性会启用 `rpi-durable/sqlite`，默认不开启。
- **扩展与宿主**　`rpi-plugin-sdk` 默认启用 `json`，只有 `provider` 特性会引入 `rpi-ai` 并启用其 `providers` 特性。`rpi-tools` 复用 SDK 的环境变量名，Windows 下还启用 `process`。`rpi-extensions` 在宿主侧加载扩展，与 `rpi-harness` 之间没有直接依赖。
- **终端与遥测**　工作区的 `rpi-tui` 是组件库。[同名终端前端扩展](/extensions/packages/rpi-tui) 在独立仓库发布。v1.6.0 的 `rpi-telemetry` 是独立库，其余 10 个产品 crate 均未直接依赖它。v1.4.0 的 `rpi-ai`、`rpi-agent`、`rpi-harness` 和 `rpi-cli` 则有这项依赖。

要复核上表，在对应标签的 `pi-rust` 仓库根目录执行以下命令，查看 `packages[].dependencies` 的 `name`、`kind`、`optional` 和 `target`。发布次序另见 [`release-helper.rs` 的 `RELEASE_CRATES`](https://github.com/bigfish1913/pi-rust/blob/v1.6.0/release-helper.rs#L8-L20)。

```sh
cargo metadata --locked --no-deps --format-version 1
```

## 最小 Agent 与事件订阅 {#agent-events}

这个示例使用本地 `FauxProvider`，无需模型密钥。它在提交提示前订阅事件，输出[一次循环的事件顺序](/rpi/lifecycle#events)。

以下示例使用 Rust 1.88 或更新版本。将 [pi-rust v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 源码目录命名为 `pi-rust`。在它的上级目录运行 `cargo new --edition 2021 event-demo`，进入 `event-demo`，将以下三项加入 `Cargo.toml` 的 `[dependencies]`。

```toml
rpi-agent = { path = "../pi-rust/crates/rpi-agent" }
rpi-ai = { path = "../pi-rust/crates/rpi-ai" }
tokio = { version = "1", features = ["macros", "rt-multi-thread", "sync"] }
```

用以下内容替换 `src/main.rs`，然后运行 `cargo run`。

<<< @/snippets/agent-events.rs

输出从 `agent_start`、`turn_start` 开始，经过用户和助手消息，以 `turn_end`、`agent_end` 结束。这个短示例使用 Tokio 多线程运行时和同步流适配器，等提示完成后读取缓冲中的事件。长任务请并发读取 `recv().await` 的 `Result`，遇到 `Lagged` 时刷新状态。参阅[工具回合示例](/rpi/lifecycle#trace)和[扩展事件订阅](/extensions/lifecycle#example)。

## 订阅 Harness 运行并核对持久化结果 {#harness-events}

`AgentEvent` 适合渲染增量消息。需要区分运行终态和单次循环结束时，用 `AgentHarness`。在上例 `event-demo` 的 `[dependencies]` 中追加以下依赖。

```toml
rpi-harness = { path = "../pi-rust/crates/rpi-harness" }
```

在项目中创建 `examples/settlement.rs`，复制下方代码，运行 `cargo run --example settlement`。

<<< @/snippets/harness-events.rs

该示例验证同一 `lane`、同一 `run_id`、终态 `Completed` 和可回读的结果。输出依次为 `main`、本次运行 ID 和 `completed`。这里使用默认示例会话，回读只证明结果已进入当前会话记录。要跨进程恢复，还要配置持久化会话存储。

- `events().on()` 返回订阅守卫。示例保留 `_start_guard` 与 `_end_guard`，丢弃守卫就会退订。注册前的事件不会补发。
- 回调同步执行。示例只把事件副本发到通道，等待 `prompt_text` 返回后再检查。生产代码需要按[运行结果](/rpi/lifecycle#settlement)处理所有分支，避免在回调里阻塞或重入同一通道。
- 需要先展示快照再接收增量时，可使用 `events().watch(...)`。宿主先开始缓冲再采集快照，读取 `snapshot()` 后调用 `start()` 排空缓冲并进入实时接收，结束后调用 `unsubscribe()`。参阅[事件总线实现](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/events.rs)。

## 工具与执行环境

- 自定义工具实现 `rpi-agent::AgentTool`。
- 自定义 Provider 实现 `rpi-ai::Provider`。
- 写文件和执行命令通过 `ExecutionEnv` 接口隔离，测试时可使用 `InMemoryExecutionEnv`。
- 需要会话、压缩、技能与上下文文件时，再加入 `rpi-harness`。

## 从嵌入到扩展

同一份工具代码可以有两种打包方式：

1. **嵌入在应用进程里**：直接作为 Rust 依赖调用。
2. **全局扩展**：编译为 `cdylib`，依赖 `rpi-plugin-sdk`，由 `rpi` 在启动时动态加载。

扩展可以注册：

- 工具（[执行、取消与销毁](/extensions/lifecycle#tools)）
- 事件处理器（会话、工具、TUI 生命周期等）
- Provider 与渲染器
- 资源发现（技能目录、提示词、主题等）
- 输入补全与草稿交互

完整模板、ABI 约定、最佳实践和发布清单见[扩展编写指南](/extensions/authoring)。官方扩展的清单与安装命令见[扩展目录](/extensions/catalog)。

## 项目化 Agent

如果要构建一个独立的 Agent 项目（含工具、内嵌 Agent 和 cdylib 适配），可参考仓库文档：

- [Agent 项目结构创建指南](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [Agent 循环逐步解析](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/loop-walkthrough.md)
- [上下文压缩](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/context-compaction.md)

也可以直接将组合好的资源打包为 Agent Package，见 [Agent Packages](/packages/)。

## 开发与测试

```sh
cargo fmt --all
cargo check --workspace
cargo test --workspace
```

发布 crate 时按依赖顺序进行，并由自动化 Release PR 流程处理版本与 CHANGELOG。详见 [发布流程](https://github.com/bigfish1913/pi-rust/blob/main/docs/maintaining/releasing.md)。

## 调试与诊断

- `RPI_AGENT_DIAGNOSTICS=1`：上下文、请求、工具、会话追加延迟
- `RPI_FRAME_DIAGNOSTICS=1`：持久帧批处理与写入
- `RPI_EVENT_LOG=1`：扩展事件处理日志
- `rpi docs` 内置只读文档工具可查询 `debugging` 主题
