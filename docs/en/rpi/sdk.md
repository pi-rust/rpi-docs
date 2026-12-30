---
title: "Embed an rpi Agent with the Rust SDK"
description: "Build an agent with rpi-agent, rpi-ai and rpi-harness. Subscribe to events, add tools and verify session persistence with an offline provider."
---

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

## Minimal agent and event subscription {#agent-events}

This example uses the local `FauxProvider` and needs no model key. It subscribes before submitting the prompt and prints the [events in one loop](/en/rpi/lifecycle#events).

Use Rust 1.88 or later. Name your [pi-rust v1.4.0 checkout](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) `pi-rust`. Run `cargo new --edition 2021 event-demo` in its parent directory, enter `event-demo`, and add these three entries under `[dependencies]` in `Cargo.toml`.

```toml
rpi-agent = { path = "../pi-rust/crates/rpi-agent" }
rpi-ai = { path = "../pi-rust/crates/rpi-ai" }
tokio = { version = "1", features = ["macros", "rt-multi-thread", "sync"] }
```

Replace `src/main.rs` with the following code and run `cargo run`.

<<< @/snippets/agent-events.rs

Output starts with `agent_start` and `turn_start`, passes through user and assistant messages, and ends with `turn_end` and `agent_end`. This short example uses Tokio's multithreaded runtime and a synchronous stream adapter, then drains the buffer after the prompt completes. For long tasks, consume the `Result` from `recv().await` concurrently and refresh state on `Lagged`. See the [tool trace](/en/rpi/lifecycle#trace) and [extension observer](/en/extensions/lifecycle#example).

## Subscribe to harness runs and verify recorded results {#harness-events}

Use `AgentEvent` for streaming messages and `AgentHarness` to distinguish a terminal run from the end of one loop. Add this dependency to `[dependencies]` in the preceding `event-demo` project.

```toml
rpi-harness = { path = "../pi-rust/crates/rpi-harness" }
```

Create `examples/settlement.rs` in the project, copy the following code, and run `cargo run --example settlement`.

<<< @/snippets/harness-events.rs

This verifies matching `lane` and `run_id` values, a `Completed` outcome, and a readable result. Output contains `main`, the generated run ID, and `completed`. The example uses the default session. Reading back the result proves it is in the current session records. Cross-process recovery also requires persistent session storage.

- `events().on()` returns a subscription guard. The example retains `_start_guard` and `_end_guard`. Dropping a guard unsubscribes it. Earlier events are not replayed.
- Callbacks run synchronously. The example only sends event copies to channels and checks them after `prompt_text` returns. Production code should handle all [run outcomes](/en/rpi/lifecycle#settlement). Avoid blocking callbacks or reentering the same lane.
- To show a snapshot before live events, use `events().watch(...)`. The host starts buffering before taking the snapshot. Read `snapshot()`, call `start()` to drain buffered events and switch to live delivery, then call `unsubscribe()` when done. See the [event bus implementation](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/events.rs).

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

- Tools with [execution, cancellation, and cleanup](/en/extensions/lifecycle#tools)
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
