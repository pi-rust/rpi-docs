---
title: "Build Native rpi Extensions in Rust"
description: "Use rpi-plugin-sdk to register tools, commands and event handlers. Learn C ABI ownership rules and how to debug, test and install your Rust extension."
---

# Extension Authoring Guide

rpi loads Rust dynamic libraries in the host process. An extension uses the C application binary interface (ABI) exposed by `rpi-plugin-sdk` to register tools, commands, event handlers, model providers, and renderers. Native code has the host's OS privileges. Load only trusted libraries. Desktop panels use a separate [WorkrPi plugin API](/en/plugins/authoring#panel-call).

This guide checks the [official authoring guide in Chinese](https://rpi.bigfisharc.cn/guide.html?doc=extension-authoring&lang=zh) against the [rpi v1.4.0 source](https://github.com/bigfish1913/pi-rust/tree/v1.4.0). Standalone examples use SDK `1.4.0` and unified ABI v4. In an existing repository, check its dependency pins, host version, and available interfaces first.

| Goal | Start here | Acceptance check |
| --- | --- | --- |
| Add a model tool for the first time | [Build and run text_stats](./first-tool.md) | The real host reports one successful call and the structured result agrees with the final reply |
| Initialize at session startup or approve tool calls | [Extension lifecycle and hooks](./lifecycle.md) | The chosen entry point sends events and denial and timeout paths behave as intended |
| Add slash commands, completions, or notices | [Commands and host actions](#actions) | Commands are discoverable and missing UI support degrades safely |
| Deliver skills, prompts, or themes | [Resource discovery](#discovery) | Paths resolve at startup and reload |
| Add a model, streaming response, or login flow | [Providers and OAuth](./provider-authoring.md) | Verify discovery, execution, cancellation, and credential isolation separately |
| Distribute to a team or publish | [Local development and updates](#local-development-loop) · [Packaging and publishing](./publishing.md) | A clean environment can install, update, and uninstall the correct build |

## Choose the reuse layer first

| Requirement | Dependency |
| --- | --- |
| Add a tool or command to `rpi` | Only `rpi-plugin-sdk` is needed |
| Shared sessions, workspaces, RPC, and event replay for Web / ACP / remote adapters | Additionally use `rpi-extcore` (a regular Rust library, not a plugin entry point) |

Do not link `rpi-extensions`, `rpi-cli`, or harness-private modules into a plugin; those belong to the host. Some versions of the official `rpi-extension` workspace pin `rpi-plugin-sdk = "=0.31.0"`. Follow the existing dependency declaration in that workspace. For a standalone crate, use the SDK version shown below.

## Project layout

```text
my-rpi-extension/
├── Cargo.toml
├── README.md
├── src/
│   ├── lib.rs
│   ├── tool.rs
│   └── error.rs
└── tests/
    └── behavior.rs
```

`Cargo.toml`:

```toml
[package]
name = "my-rpi-extension"
version = "0.1.0"
edition = "2021"
license = "MIT"
repository = "https://github.com/example/my-rpi-extension"

[lib]
crate-type = ["cdylib", "rlib"]

[dependencies]
rpi-plugin-sdk = "=1.4.0"
serde_json = "1"

[package.metadata.rpi.prebuilt]
supported-targets = [
  "x86_64-pc-windows-msvc",
  "x86_64-unknown-linux-gnu",
  "aarch64-unknown-linux-gnu",
  "x86_64-unknown-linux-musl",
  "x86_64-apple-darwin",
  "aarch64-apple-darwin",
]
```

- `cdylib` is the artifact the host loads; `rlib` makes Rust integration tests easier.
- `[package.metadata.rpi.prebuilt].supported-targets` determines which platforms are built when releasing; by default only the five GNU/Windows/macOS targets are built, and musl is not added automatically. See the [publishing guide](./publishing.md).

## ABI entry point

The host looks up `rpi_plugin_register` and passes a `PluginApi` function table to the extension. `export_plugin!` exports the entry point and checks `abi_version` and `struct_size`. A missing mandatory prefix, incompatible version, or incomplete optional slot fails registration. A shorter compatible table may omit newer slots, so test each optional capability.

This excerpt comes directly from the [working tool example](./first-tool.md#implementation). The full source includes imports and the `execute`, `poll`, `cancel`, and `destroy` functions.

<<< @/../examples/rpi-text-stats/src/lib.rs#registration

1. **Declare.** `declare` accepts JSON. The default `priority` is `100`. Event handlers run in ascending numeric order, with registration order breaking ties. An empty `platforms` allows all platforms. Otherwise dispatch skips nonmatching handlers. This declaration neither produces cross-platform artifacts nor isolates native code.
2. **Register.** `register_tool` takes a `StableToolSchema`, four callbacks, and a plugin string deallocator. Check each required operation's return code. Return a nonzero status when a required slot is missing or registration fails.
3. **Supply guidance.** Register a tool before calling `register_tool_prompt` for its name. `promptSnippet` gives a brief purpose. `promptGuidelines` can supply usage rules. Older hosts without the slot can still use the registered tool. The session tool policy also determines availability.

### String and callback ownership {#ownership}

| Data crossing the boundary | Who releases it | Recommended handling |
| --- | --- | --- |
| `params` passed to `execute` | The extension takes ownership and uses the host deallocator | The two-argument `execute_handler!` adopts and releases it. Avoid a second free |
| Call IDs, `StbStringRef`, and strings inside `StablePluginEvent` | Borrowed for the callback. The original owner releases them | Use `event_handler!`, `EventView`, or `stb_text!`. Copy any value you need later |
| Tool schema, progress, final results, and resource discovery `out` | The plugin allocates them and the host uses the registered `plugin_free_string` | Return `StbString` and register `callbacks::free_string`. Stop using the buffer when ownership transfers |
| Owned strings returned by host actions | Release according to the host contract | Prefer `call_action!`. For manual adoption use the matching deallocator exactly once |

Never let a panic cross `extern "C"`. The SDK supplies `guard`, `guard_or`, and callback macros. Report the relevant field and cause without logging complete requests, tokens, or file contents.

### Shared sessions and reload {#shared}

A shared Unix host can run multiple sessions against one library image. Opt in using `export_shared_plugin!` only after handling concurrent registrations, independent shutdown, and reload safely. Keep separate contexts per registration and handles per tool invocation. Set the working directory explicitly on child processes because sessions share process environment and working directory. Older callbacks can overlap a new registration. See [registration and unloading](./lifecycle.md#unload).

## Tool lifecycle

The normal path is `execute → poll → destroy`. Only the cancellation path calls `cancel` before destruction. See [tool approval and invocation](/en/extensions/lifecycle#tools).

- `execute` starts the work and returns a handle/state without blocking.
- `poll` reports progress, partial results, or the final result in a non-blocking way.
- Put long-running work on a thread or task; the cancellation flag must be able to end the work within a bounded time.
- Use explicit synchronization for shared mutable data; keep registration context and per-call handle state separate.
- When an individual tool fails, return a structured error rather than taking down the whole host.

| Callback | Implementation | Failure or cancellation |
| --- | --- | --- |
| `execute` | Allocate one handle per call. `ToolHandles::insert_with_cancel` can share a cancellation flag with a worker | A null handle signals startup failure. A valid handle can carry a validation error for the first poll |
| `poll` | Return `Pending`, `Done`, or `Err`. Invoke `partial_cb` synchronously inside `poll` after releasing the state lock | Never retain callback pointers between polls. Report each update via the callback or inline `Pending` once |
| `cancel` | Signal cancellation safely across threads and tolerate repeated requests | Keep the handle valid. Workers must check cancellation and stop I/O |
| `destroy` | The host calls this once per valid handle. Retire the handle and release its state | Workers must no longer access retired objects or callbacks |

### Host context

After parsing model parameters, the host injects reserved `__rpi` context (session ID, cwd, runtime handle, and so on). Extensions should:

- tolerate extra top-level fields, but never declare `__rpi` or host handles as model parameters;
- use the session/run identifiers injected by the host instead of assuming a global singleton;
- set limits on paths, URLs, commands, counts, and output sizes.

For example, a model submits `{"text":"hello"}` and the plugin may receive the following object. Fields depend on host support.

```json
{
  "text": "hello",
  "__rpi": {
    "cwd": "/work/demo",
    "sessionId": "example-session",
    "projectResourcesAllowed": true
  }
}
```

- The host injects context after parsing model arguments and before `execute`. The original tool events omit the injected metadata. Read it through `HOST_CONTEXT_KEY` and exclude it from the model's required arguments.
- `cwd`, `sessionId`, or the whole object can be absent. A missing or false `projectResourcesAllowed` gives no permission to load project resources. Partition session state by ID. With no ID, report the limitation or use invocation-local state.
- For strict business schemas, extract host context before deserializing the remaining fields with unknown-field rejection. Never persist invocation-specific `runtimeHandle` or `runtimeKey` values or return them to the model.

### Tool descriptions and schemas

Tool metadata is a public contract; a README does not automatically become model context:

- **description**: purpose, when to choose this tool over similar ones, prerequisites, externally visible side effects, and result limits.
- **parameter schema**: canonical names, nested structures, action-dependent requirements, defaults, ranges, and units; state explicitly whether the limits apply to result count, characters, bytes, request time, or total time.
- Keep optional fields optional; use parameter descriptions to explain action-dependent required fields (provider adapters may drop `if`/`then`).
- Give arrays concrete `items` and objects concrete `properties`; inline nested structures and avoid `$ref`/`$defs` (some Gemini converters do not resolve references).
- Do not put "accepted but deprecated" parse aliases into the model schema either; the schema should steer toward stable, predictable calls.
- Use the same constant/JSON file for schema tests and registration; do not maintain a test-only copy.

### Limit temporary results in model context {#retention}

Large tool catalogs and temporary lookups can set `rpi.providerContext` in successful result `details`. These two lines are separate `details` objects. The first retains a result and the second releases a matching item later.

```jsonl
{"rpi.providerContext":{"action":"retain","group":"example.catalog","target":"database","items":["lookup"],"additionalTurns":1}}
{"rpi.providerContext":{"action":"forget","group":"example.catalog","target":"database","item":"lookup"}}
```

`retain` keeps the full result for the next model request. `additionalTurns` is capped at 20 extra turns. `forget` matches earlier results in the same group. Matching one item expires the whole result body. The model sees a short notice after expiration, while history retains the full result. This cannot erase sensitive data.

## Event handlers, resource discovery, and providers

Capabilities that can be registered through `PluginApi` (check as needed):

| Capability | Purpose |
| --- | --- |
| Event handler | Observe session, tool, turn, and UI events. The [dispatch path](/en/extensions/lifecycle#veto) determines whether a veto can block an operation |
| Tool | Register tools the model can call |
| Resource discovery | Dynamically supply skill, prompt, theme paths, and so on |
| Provider / renderer | Add model providers and UI rendering |
| Command and completion | Register slash commands and input completions |
| UI component / panel | Provide status lines, panels, or dialogs |
| Runtime actions | Call host-provided capabilities such as Abort, AppendEntry, UiDialog, and ToolProgram |

Returning a veto during `BeforeTuiStart` makes the CLI abort startup with exit code 3 and print the reason. To debug event handlers, set `RPI_EVENT_LOG=1` and use `rpi events tail` to inspect each call's result.

See [Extension lifecycle and hooks](/en/extensions/lifecycle) for all 38 tags, a registration example, callback timeouts, and reload cleanup.

### Dynamic resource discovery {#discovery}

Place fixed resources in conventional directories. Use `register_resources_discover` when resource paths depend on the current project, environment, or an external installation. A team tool might locate an installed documentation bundle using the supplied `cwd`.

1. Check `api.register_resources_discover` and register a two-input `string_handler!` callback, a plugin deallocator, and the registration context.
2. The callback borrows `cwd` and `reason`. The latter is `startup` or `reload`. Check existence and allowed roots. Avoid following arbitrary paths supplied by untrusted projects.
3. Write the result to `out` and return `0` on success. Replace these illustrative paths with locally resolved paths. Skills and prompts accept files or directories. Themes require specific JSON files.

```json
{
  "skillPaths": ["/work/team/skills/review/SKILL.md"],
  "promptPaths": ["/work/team/prompts"],
  "themePaths": ["/work/team/themes/forest.json"]
}
```

The host merges results in registration order. Missing fields default to empty lists. A nonzero return skips that handler and discovery continues. Test initial startup, a reload after moving a resource, and a failed handler. [Discovery implementation](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/resources.rs)

### Commands, completions, and host actions {#actions}

The model chooses tools and users select commands from the slash menu. Send editable content to the editor for review. Avoid performing side effects inside registration functions.

| Interface | Input or response | Implementation boundary |
| --- | --- | --- |
| `register_command` | A callback receives `{"command":"/review","args":"src"}` and can return `{"kind":"message","text":"Ready"}` | The built-in terminal also supports `selector`, `editor`, and `input`. Distinguish initial requests from subsequent submissions to the same callback |
| `register_command_completions` | Given `{"argumentPrefix":"con"}`, return `{"items":[{"text":"connect"}]}` | Register the command first. Return `1` or an empty list for no suggestions so the default behavior remains available |
| `register_autocomplete_provider` | Receives `text`, `cursor`, `line`, and `linePrefix` | Cursor offsets use UTF-8 bytes. Providers run before built-in file and slash completion. Avoid blocking the editor |
| `register_flag`, `GetCliFlag` | Declare a startup flag and read its value by name | Define explicit defaults. For a service, handle startup at `SessionStart`, as in [rpi-server](./packages/rpi-server.md) |
| `GetEditorText`, `UiNotify` | Read `text` and `cursor`, or send `{"message":"Ready","notifyType":"info"}` | Allow an empty draft when no editor exists. Notification success confirms queueing only. Messages allow 4096 bytes and the queue holds 32 notices |
| `GetExecutionContext`, `IndependentRun` | Read model, thinking, and active tools. Use `start`, `poll`, `cancel`, and `dispose` for independent runs | Child work uses an independent in-memory session and may only narrow tool access. Report missing capabilities instead of launching another process to resolve other credentials |
| `register_message_renderer`, `register_markdown_transformer`, `register_entry_renderer` | Extend the display of messages, Markdown, or session entries | Check host slots individually and retain plain-text results for headless consumers |

Use `RuntimeActionId` with `call_action!` to avoid hard-coded action numbers. Ordinary event callbacks are for observation. Use `register_before_agent_start` to transform the system prompt and `register_tool_result` to transform the final tool result. The latter also receives errors. Preserve failure status. See [Providers and OAuth](./provider-authoring.md) for catalogs, streaming, and authentication callbacks.

## Local development loop

### rpi dev

Inside the extension crate directory:

```sh
rpi dev
rpi dev --release
rpi dev --no-watch
rpi dev --package rpi-todo          # multi-extension workspace
rpi dev-local                       # isolated mode
rpi dev --package rpi-todo -- --model gateway/model
```

- `rpi dev` identifies the `cdylib` via Cargo metadata, places the versioned artifact in `.rpi/extensions/.dev/` after the first build, starts the TUI, and watches source files, `build.rs`, `Cargo.toml`, and `Cargo.lock`.
- Source changes trigger automatic rebuilds and hot reload; if compilation fails, the currently loaded version is kept.
- Multi-extension workspaces require `--package` / `-P` to select one.
- `rpi dev-local` is equivalent to `rpi dev --local-only`: it loads only the current extension plus the current project's skills/prompts, without scanning global extensions or other resources, avoiding same-name command interference.
- On Windows, loaded DLLs cannot be overwritten in place; `rpi dev`'s versioned staging switches safely and cleans up on exit.

### Diagnose duplicate extensions and reloads

- **Test the current tool alone.** With a configured model, run `rpi dev-local --no-watch -- --mode rpc --no-session` in `examples/rpi-text-stats`. Follow the [tool query steps](./first-tool.md#load) to check `text_stats`. `--no-watch` disables filesystem monitoring. Manual `/reload` still rebuilds in the interactive terminal. `dev-local` also supports skills-only development when no `cdylib` is available.
- **Test two libraries together.** `dev-local` clears additional `--extension` and `--extensions-dir` paths. Use `rpi dev --no-watch -- --extension PATH` or load both libraries explicitly with ordinary `rpi --local-only` as in the [offline example](./first-tool.md#load). Standalone `--local-only` handles explicit paths differently from `dev-local`.
- **Identify the active version.** Check build success, then verify the event log and effective tools. A failed reload can leave the old version running. Use `RPI_EVENT_LOG=1 rpi dev` and run `rpi events tail` in another terminal to follow handler invocations.

### Project-local extension packages

```sh
rpi package link --path ../my-rpi-extension --package my-rpi-extension
rpi package list
rpi package unlink my-rpi-extension
```

Project packages are stored in `.rpi/packages/<name>/` with the dynamic library in `extensions/`, and can also supply `skills/`, `prompts/`, and `themes/`. They are trusted local native Rust dynamic libraries; register only trusted source code.

### Manual loading and installation

```sh
rpi --extension ./target/debug/libmy_rpi_extension.dylib
rpi --extensions-dir ./target/debug
rpi install my-rpi-extension --path .
rpi install my-rpi-extension --build
rpi install my-rpi-extension --github owner/repo --version 1.2.3
```

`--extension`, `--extensions-dir`, `--skill`, and `--prompt-template` can all be repeated; `RPI_EXTENSIONS_DIR` can also list additional directories (semicolon-separated on Windows, colon-separated on Unix).

These are separate options. The file example uses macOS naming. Substitute the actual crate, repository, and published version. Prefer `--extension` for a single test library. `--extensions-dir` scans a directory, so avoid shared build directories containing untrusted libraries.

### Choose an update or removal command

| Installation source | Update | Remove |
| --- | --- | --- |
| Project extension registered by `rpi package link` | Rebuild with `rpi extension update NAME` in the target project | `rpi package unlink NAME` |
| Global registry or prebuilt release | `rpi extension update NAME` retains the original build backend or explicit GitHub source | `rpi uninstall NAME` |
| Global development copy from `rpi install ... --path` | Rebuild and install from the trusted source directory. Automatic updates skip these copies | `rpi uninstall NAME` |

Omit the name to update all eligible extensions. The legacy `rpi package update` command still works. Use `rpi dev` to try local changes without repeatedly replacing global builds. Project links and [Agent Package](/en/packages/) ZIP releases have separate management flows.

## Resource and configuration conventions

Project resources live in `.rpi/`: `SYSTEM.md`, `APPEND_SYSTEM.md`, `settings.json`, `skills/`, `prompts/`, `themes/`, `extensions/`, `packages/`.

Custom directories can be declared in `.rpi/settings.json`:

```json
{
  "skillDirs": ["./team-skills"],
  "promptDirs": ["./prompts/shared"],
  "extensionDirs": ["./target/debug"],
  "packages": ["./packages/review-tools"]
}
```

For fixed resources, prefer conventional directories or a manifest so the installer, welcome page, and `/context` can discover them before extension code runs; use dynamic `resources_discover` only when you truly depend on the runtime environment.

Relative paths in project settings resolve from the project root. In global `~/.rpi/agent/settings.json` they resolve from the global agent directory. Configured paths precede their conventional directories. Project resources take precedence over global ones, and `.rpi` precedes `.pi`. Isolate competing names before restoring shared settings.

## Testing and release checklist

- `cargo fmt --check`, `cargo clippy --all-targets`, and `cargo test` pass.
- `rlib` unit tests cover domain logic; at least one host smoke test covers ABI registration, loading, invocation, and unloading.
- `crate-type` includes `cdylib` and exports `rpi_plugin_register`.
- `rpi dev --no-watch` compiles, loads, and registers the expected tools.
- `rpi install <crate> --build --force` succeeds in a clean environment.
- Verify supported platforms on Linux / macOS / Windows CI, and state the support matrix in the README.
- The README documents tool schemas, permission boundaries, persistent files, network access, supported platforms, and uninstall instructions.
- Use SDK macros/safe wrappers; use `unsafe` only at the ABI boundary.
- Do not claim compatibility with unverified host capabilities; document degraded behavior explicitly.

### Check the ABI with a real host {#smoke}

Run these commands from a `pi-rust` v1.4.0 checkout. The example assumes the default Cargo output directory. If `CARGO_TARGET_DIR` is set, point `RPI_PLUGIN_STUB_PATH` at the actual library inside it.

```bash
cargo build --locked -p plugin-stub
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
export RPI_PLUGIN_STUB_PATH="$PWD/target/debug/libplugin_stub.$suffix"
test -f "$RPI_PLUGIN_STUB_PATH" && cargo test --locked -p rpi-extensions --test plugin_stub_smoke -- --include-ignored --nocapture
cargo test --locked -p rpi-plugin-sdk --test safe_macros
```

Check for `smoke: loading` and verify the actual path. The message `plugin_stub cdylib not built` indicates a skipped load. A passing summary alone cannot establish that the library ran. This checks the upstream fixture. Verify your own tool with the [separate end-to-end check](./first-tool.md#run).

When asking an agent to implement an extension, have it inspect the repository SDK pin and adjacent implementations first, then implement the domain function, boundary tests, and registration layer. Ask for the actual host version, platform, commands, expected and observed results, and any untested platforms or fallback paths.

## References

[Registry and dispatch priority](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/registry.rs) · [Host tool adapter](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/tool.rs) · [Tool result retention](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/tool_result_context.rs) · [SDK callback helpers](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/callbacks.rs)

- [pi-rust extension author guide (full version)](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/docs/extensions/authoring.md)
- [Model contract for tool descriptions](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)
- [Agent project structure](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [Packaging and publishing extensions](./publishing.md)
- [How to submit for listing](/en/ecosystem/submit)
