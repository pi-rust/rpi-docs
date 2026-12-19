# SDK 集成

rpi 是 library-first 的 Agent 运行时。你可以只依赖需要的 crate，在自己的 Rust 程序里构建 Agent，或把同一套工具打包成全局 `rpi` 可加载的扩展。

## Crate 地图

| Crate | 作用 |
| --- | --- |
| `rpi-ai` | Provider 抽象、模型定义与消息类型 |
| `rpi-agent` | Agent 循环、事件、工具调用与运行控制 |
| `rpi-tools` | 内置工具：`read`、`write`、`edit`、`bash` 与执行环境 |
| `rpi-harness` | 会话、压缩、技能、上下文文件和资源管理 |
| `rpi-plugin-sdk` | 稳定插件 ABI，用于编写 `cdylib` 扩展 |
| `rpi-extensions` | 动态加载扩展 |
| `rpi-tui` | 终端界面 |
| `rpi-cli` | `rpi` 命令行二进制 |
| `rpi-telemetry` | 遥测与追踪支持 |

依赖顺序（发布时也按此顺序）：

```text
rpi-telemetry → rpi-ai → rpi-agent → rpi-tools → rpi-harness →
rpi-plugin-sdk → rpi-extensions → rpi-tui → rpi-cli
```

Rust API 文档：

- <https://docs.rs/rpi-agent>
- <https://docs.rs/rpi-ai>
- <https://docs.rs/rpi-plugin-sdk>

## 最小 Agent

```rust
use rpi_agent::{AgentBuilder, AgentEvent};
use rpi_ai::providers::faux::{FauxProvider, FauxScript};
use rpi_ai::Provider;

#[tokio::main]
async fn main() {
    let provider = FauxProvider::new(
        FauxScript::new().with_text("Hello from the faux provider!"),
    );
    let model = provider.default_model().clone();

    let agent = AgentBuilder::new()
        .model(model)
        .system_prompt("You are a helpful assistant.")
        .stream_fn(make_stream_fn(provider))
        .build()
        .expect("agent builds");

    let mut events = agent.subscribe();
    agent.prompt("Hello!").await.expect("prompt succeeds");

    while let Some(event) = events.recv().await {
        if matches!(event, AgentEvent::AgentEnd { .. }) {
            break;
        }
    }
}
```

`FauxProvider` 返回确定性的本地响应，不需要 API Key 或网络，适合学习事件流、写测试和验证工具循环。

仓库自带离线示例：

```sh
cargo run -p minimal          # 无 API key、无网络
cargo run -p tools-example    # 真实工具往返，写入 out.txt
```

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

- 工具（`execute → poll → cancel → destroy` 生命周期）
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
