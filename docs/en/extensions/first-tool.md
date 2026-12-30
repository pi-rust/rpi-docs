---
description: "Build a text_stats tool as a Rust dynamic library. Use an offline provider to verify registration, execution and the returned byte and Unicode scalar counts."
---

# Write your first Rust tool extension

This tutorial adds `text_stats` to rpi. For `你好 rpi`, the tool returns `bytes=10, scalars=6, lines=1`. Load the compiled libraries in rpi to follow a model request through tool execution and back to the model. The example counts only the supplied text and reads no project files.

| Name | Where it belongs |
| --- | --- |
| `rpi-text-stats` | Cargo package name for building and installing |
| `rpi_text_stats` | Rust library name. Cargo replaces hyphens with underscores |
| `text_stats` | Tool name registered with the model and used in `--tools` and tool events |
| `docs-demo` / `demo` | Provider and model IDs for the [offline provider](./provider-authoring.md#demo) |

## Run the complete example {#run}

Use rpi `1.4.0`, Rust `1.89` or later, Cargo, Python 3, and the native build tools for your platform. The tool itself declares Rust `1.88`. Locked provider dependencies require `1.89` for the complete demonstration. The first build may download dependencies. Model inference runs locally without an API key.

```sh
git clone https://github.com/pi-rust/rpi-docs.git
cd rpi-docs
rpi --version
cargo test --locked --manifest-path examples/rpi-text-stats/Cargo.toml
python3 examples/check_extension.py
```

On Windows, replace `python3` with `py -3` if needed. If you already have the docs checkout, start at `rpi --version` in its root directory. The script finds `rpi` on `PATH` or uses an absolute executable path from `RPI_BIN`.

**Expected output**

```text
text_stats OK: bytes=10, scalars=6, lines=1
```

The [verification script](https://github.com/pi-rust/rpi-docs/blob/main/examples/check_extension.py) reads the library paths from Cargo build messages. It uses a temporary working directory, a separate agent directory, and `--local-only` to load both examples explicitly. It checks the tool name, error flag, and `details` on `tool_execution_end` before checking the final `result`. Printing the expected reply without calling the tool would fail this test.

## Step 1. Create a tool crate {#crate}

To build your own tool, run `cargo new --lib --edition 2021 rpi-text-stats` outside a Cargo workspace. Enter the directory and replace the three files below. For a fresh crate, run `cargo test` once to generate `Cargo.lock` before using `--locked`.

### Cargo.toml

<<< @/../examples/rpi-text-stats/Cargo.toml

`cdylib` produces the native library the host can load. `rlib` supports Rust tests and reuse. `publish = false` prevents accidental publication of the teaching example. For public distribution, choose your own name and repository, document the license and usage, and [declare supported targets](./publishing.md).

## Step 2. Implement and register the tool {#implementation}

### src/lib.rs

<<< @/../examples/rpi-text-stats/src/lib.rs

| Location | Responsibility | Why it matters |
| --- | --- | --- |
| `stats` | Parse input, check `text` and its byte limit, and construct `content` and `details` | A plain Rust function is easy to test. Error messages identify the field and constraint without echoing input |
| `execute_handler!` | Receive parameters, store the result, and return a separate handle for each call | The SDK reclaims the input. This example handles short text. Move long operations to a worker |
| `poll` | Look up the handle, check cancellation, and return `Done` or `Err` | Work that has already completed can finish on the first poll. Otherwise return `Pending` |
| `cancel`, `destroy` | Signal cancellation, then retire the handle when the host requests cleanup | Cancellation can repeat. Cancelling one call leaves others intact |
| `export_plugin!` | Export `rpi_plugin_register`, check `register_tool`, and pass the schema and four callbacks | Return the registration status to the host so a failed registration is visible |

### Define the input and output

The model supplies `{"text":"你好 rpi"}`. The schema sets `additionalProperties: false` to constrain model inputs. After validation the host may inject `__rpi`, so the plugin reads the fields it needs rather than passing the entire host object into a struct that rejects unknown fields.

```json
{
  "content": [{"type":"text","text":"bytes=10, scalars=6, lines=1"}],
  "details": {"bytes":10,"scalars":6,"lines":1}
}
```

`content` gives the model a result. Clients and interfaces can read `details`. Both may be recorded. `text.len()` counts UTF-8 bytes and `chars().count()` counts Unicode scalar values. Combining sequences and some emoji contain multiple scalars. `lines()` follows Rust semantics. Empty text has zero lines and a final newline adds no extra line. Counting model tokens requires the corresponding tokenizer.

## Step 3. Test boundaries and cancellation {#tests}

### src/tests.rs

<<< @/../examples/rpi-text-stats/src/tests.rs

Run the following in the tool directory. For a newly created crate, run `cargo test` first.

```sh
cargo fmt --check
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo build --locked
```

The tests cover mixed Chinese and ASCII, missing fields, wrong types, the 4096-byte boundary, host context, independent handles, and cleanup. `take_step!` consumes and releases a step result. Pass each result to it exactly once.

## Step 4. Load the libraries and inspect events {#load}

To reproduce the script manually, run these Bash commands from the `rpi-docs` root. Both examples build into a shared directory so you know where to find the artifacts. The command selects the example tool and disables session persistence.

```bash
cargo build --locked --manifest-path examples/rpi-text-stats/Cargo.toml --target-dir examples/target
cargo build --locked --manifest-path examples/rpi-demo-provider/Cargo.toml --target-dir examples/target
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
rpi --offline --local-only --no-session \
  --extension "./examples/target/debug/librpi_demo_provider.$suffix" \
  --extension "./examples/target/debug/librpi_text_stats.$suffix" \
  --provider docs-demo --model demo --tools text_stats --mode json -p demo
```

The Windows libraries are `rpi_demo_provider.dll` and `rpi_text_stats.dll`. The Python script locates them automatically. `--offline` disables startup network operations. Native libraries still run with the current user's privileges. Inspect the code before loading it.

**Expected events**

The first model request generates the tool call and the second consumes its result. Omitting message deltas gives the following sequence.

```text
run_start → agent_start → turn_start
  tool_execution_start → tool_execution_end → turn_end
  turn_start → turn_end
agent_end → run_end → result
```

To inspect registration and selection, keep the paths and model options above and replace `--mode json -p demo` with `--mode rpc`. Wait for `ready`, then enter one line.

```json
{"id":"check","type":"get_available_tools"}
```

In the response with `id` of `check`, `data.tools` lists registered tools, `data.activeTools` reports the active selection, and `data.effectiveActiveTools` reflects the execution context. Check that the last list includes `text_stats`, then send `{"id":"exit","type":"stop"}`. A real model may answer directly even with the tool available. Check the actual tool events to verify execution.

## Troubleshooting {#troubleshooting}

| Symptom | What to check |
| --- | --- |
| Library missing | Check `cdylib` in `crate-type`, the build target, `debug` or `release`, the filename prefix, and Cargo's target directory |
| Missing `rpi_plugin_register` | Check that the export macro is compiled into the library exactly once. Inspect symbols with `nm -gU` on macOS or `nm -D` on Linux |
| Incompatible ABI | Check the actual `rpi --version`, SDK, platform, and architecture. Rebuild and avoid stale copies |
| Only `Demo ready` appears | The demo provider ran. Check that you also loaded the tool via `--extension`, passed the tool name to `--tools`, and started with a new user message |
| Tool registered but never called | Check effective tools, description, parameter schema, and model support. Use the offline provider to rule out model choice |
| Changes have no effect | Run `rpi dev-local` in the tool directory to exclude competing extensions, check build logs, and rebuild with `/reload` in the interactive terminal |

[Extension ABI, discovery, and debugging](./authoring.md) · [Providers and OAuth](./provider-authoring.md) · [Runtime lifecycle](/en/rpi/lifecycle#wire) · [Complete example source](https://github.com/pi-rust/rpi-docs/tree/main/examples)
