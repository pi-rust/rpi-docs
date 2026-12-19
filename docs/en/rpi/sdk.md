# SDK Integration

rpi is a library-first agent runtime. You can depend on only the crates you need to build an agent in your own Rust program, or package the same set of tools as an extension that the global `rpi` can load.

## Crate Map

| Crate | Purpose |
| --- | --- |
| `rpi-ai` | Provider abstraction, model definitions, and message types |
| `rpi-agent` | Agent loop, events, tool calls, and run control |
| `rpi-tools` | Built-in tools: `read`, `write`, `edit`, `bash`, and the execution environment |
| `rpi-harness` | Sessions, compaction, skills, context files, and resource management |
| `rpi-plugin-sdk` | Stable plugin ABI for writing `cdylib` extensions |
| `rpi-extensions` | Dynamic extension loading |
| `rpi-tui` | Terminal interface |
| `rpi-cli` | The `rpi` command-line binary |
| `rpi-telemetry` | Telemetry and tracing support |

Dependency order (also the release order):

```text
rpi-telemetry → rpi-ai → rpi-agent → rpi-tools → rpi-harness →
rpi-plugin-sdk → rpi-extensions → rpi-tui → rpi-cli
```

Rust API documentation:

- <https://docs.rs/rpi-agent>
- <https://docs.rs/rpi-ai>
- <https://docs.rs/rpi-plugin-sdk>

## Minimal Agent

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

`FauxProvider` returns deterministic local responses and needs no API key or network, making it suitable for learning the event stream, writing tests, and verifying the tool loop.

The repository ships offline examples:

```sh
cargo run -p minimal          # no API key, no network
cargo run -p tools-example    # real tool round trip, writes out.txt
```

## Tools and the Execution Environment

- Custom tools implement `rpi-agent::AgentTool`.
- Custom providers implement `rpi-ai::Provider`.
- File writes and command execution are isolated behind the `ExecutionEnv` interface; tests can use `InMemoryExecutionEnv`.
- Add `rpi-harness` when you need sessions, compaction, skills, and context files.

## From Embedding to Extensions

The same tool code can be packaged in two ways:

1. **Embedded in the application process**: call it directly as a Rust dependency.
2. **Global extension**: compile it as a `cdylib` that depends on `rpi-plugin-sdk`, and `rpi` loads it dynamically at startup.

Extensions can register:

- Tools (with the `execute → poll → cancel → destroy` lifecycle)
- Event handlers (session, tool, TUI lifecycle, and more)
- Providers and renderers
- Resource discovery (skill directories, prompts, themes, and more)
- Input completion and draft interaction

See the [extension authoring guide](/en/extensions/authoring) for the full template, ABI conventions, best practices, and publishing checklist. See the [extension catalog](/en/extensions/catalog) for the list of official extensions and installation commands.

## Project-Based Agents

To build a standalone agent project (with tools, an embedded agent, and a cdylib adapter), see these repository documents:

- [Guide to creating an agent project structure](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [Step-by-step walkthrough of the agent loop](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/loop-walkthrough.md)
- [Context compaction](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/context-compaction.md)

You can also package assembled resources directly as an Agent Package; see [Agent Packages](/en/packages/).

## Development and Testing

```sh
cargo fmt --all
cargo check --workspace
cargo test --workspace
```

Crates are released in dependency order, with versions and the CHANGELOG handled by an automated Release PR workflow. See the [release process](https://github.com/bigfish1913/pi-rust/blob/main/docs/maintaining/releasing.md) for details.

## Debugging and Diagnostics

- `RPI_AGENT_DIAGNOSTICS=1`: context, request, tool, and session append latency
- `RPI_FRAME_DIAGNOSTICS=1`: persistent frame batching and writes
- `RPI_EVENT_LOG=1`: extension event handling log
- The built-in read-only `rpi docs` tool can query the `debugging` topic
