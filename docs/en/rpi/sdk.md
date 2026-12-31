---
pageClass: sdk-page
title: "Embed an rpi Agent with the Rust SDK"
description: "Build an agent with rpi-agent, rpi-ai and rpi-harness. Subscribe to events, add tools and verify session persistence with an offline provider."
---

# SDK Integration

rpi is a library-first agent runtime. You can depend on only the crates you need to build an agent in your own Rust program, or package the same set of tools as an extension that the global `rpi` can load.

## Crate Map

The [pi-rust v1.6.0 workspace manifest](https://github.com/bigfish1913/pi-rust/blob/v1.6.0/Cargo.toml) lists **11 product crates** under `crates/` plus four separate example packages under `examples/`. Building v1.6.0 requires Rust 1.101 or later. The [event examples below](#agent-events) still use v1.4.0 and Rust 1.88+.

**Where should I start?** Use `rpi-agent` and `rpi-ai` for an in-process agent. Add `rpi-tools` for built-in file and shell tools or `rpi-harness` for persistent sessions and compaction. Start with `rpi-plugin-sdk` to write a native extension.

### Reading direct dependencies {#dependencies}

Read this like a Cargo dependency tree. Each parent directly depends on its children. For example, the CLI uses `rpi-runtime` for model configuration and `rpi-harness` uses `rpi-durable` to write session journals.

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

The diagram shows selected paths. The table lists normal workspace dependencies from each `Cargo.toml`, combining repeated platform entries and excluding third-party, build and dev dependencies. A dash means no direct dependencies on other product crates. Select a crate name for its versioned Rust API.

| Crate and API | Purpose | Direct product dependencies |
| --- | --- | --- |
| [`rpi-ai`](https://docs.rs/rpi-ai/1.6.0/rpi_ai/) | Models, messages, streaming events, the `Provider` trait and protocol adapters | — |
| [`rpi-runtime`](https://docs.rs/rpi-runtime/1.6.0/rpi_runtime/) | Model catalog, credential resolution, model selection and execution bindings | `rpi-ai` |
| [`rpi-agent`](https://docs.rs/rpi-agent/1.6.0/rpi_agent/) | Agent loop, `AgentTool` trait, events, queues and cancellation | `rpi-ai` |
| [`rpi-tools`](https://docs.rs/rpi-tools/1.6.0/rpi_tools/) | Built-in file, editing and shell tools and the `ExecutionEnv` abstraction | `rpi-agent`, `rpi-ai`, `rpi-plugin-sdk` |
| [`rpi-durable`](https://docs.rs/rpi-durable/1.6.0/rpi_durable/) | Checkpoint validation, progress projection, journal commits and storage | — |
| [`rpi-harness`](https://docs.rs/rpi-harness/1.6.0/rpi_harness/) | `AgentHarness`, session trees, compaction, run recovery and settlement | `rpi-agent`, `rpi-ai`, `rpi-durable`, `rpi-tools` |
| [`rpi-plugin-sdk`](https://docs.rs/rpi-plugin-sdk/1.6.0/rpi_plugin_sdk/) | C ABI, registration interfaces and optional helpers for native extension authors | `rpi-ai` (`provider` only) |
| [`rpi-extensions`](https://docs.rs/rpi-extensions/1.6.0/rpi_extensions/) | Host-side library loader and ABI bridge for tools and events | `rpi-agent`, `rpi-ai`, `rpi-plugin-sdk` |
| [`rpi-tui`](https://docs.rs/rpi-tui/1.6.0/rpi_tui/) | Terminal components, editor, layout and transcript rendering | — |
| [`rpi-cli`](https://docs.rs/rpi-cli/1.6.0/rpi_cli/) | Host assembly, the `rpi` executable, terminal and RPC modes | `rpi-agent`, `rpi-ai`, `rpi-extensions`, `rpi-harness`, `rpi-plugin-sdk`, `rpi-runtime`, `rpi-tools`, `rpi-tui` |
| [`rpi-telemetry`](https://docs.rs/rpi-telemetry/1.6.0/rpi_telemetry/) | Standalone span and event contracts with a no-op default | — |

### Boundaries to watch {#boundaries}

- **Models and sessions.** `rpi-runtime` resolves configuration and credentials supplied by the host. `rpi-harness` manages sessions and uses `rpi-durable` for journal writes. `rpi-cli` depends directly on eight product crates and pulls in `rpi-durable` through `rpi-harness`. The optional `durable-sqlite` feature on `rpi-harness` forwards to `rpi-durable/sqlite`.
- **Extensions and hosts.** `rpi-plugin-sdk` enables `json` by default. Only `provider` pulls in `rpi-ai` and enables its `providers` feature. `rpi-tools` shares environment variable names with the SDK and enables `process` on Windows. `rpi-extensions` loads plugins on the host side. Neither it nor `rpi-harness` directly depends on the other.
- **Terminal and telemetry.** The workspace `rpi-tui` is a component library. The [terminal frontend extension of the same name](/en/extensions/packages/rpi-tui) ships from a separate repository. In v1.6.0, `rpi-telemetry` stands alone. None of the other ten product crates directly depend on it. In v1.4.0, `rpi-ai`, `rpi-agent`, `rpi-harness` and `rpi-cli` did.

To verify the table, run the following at the root of the tagged `pi-rust` checkout. Inspect `name`, `kind`, `optional` and `target` in `packages[].dependencies`. For the publishing sequence, see [`RELEASE_CRATES` in release-helper.rs](https://github.com/bigfish1913/pi-rust/blob/v1.6.0/release-helper.rs#L8-L20).

```sh
cargo metadata --locked --no-deps --format-version 1
```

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
