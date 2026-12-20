# Extension Authoring Guide

rpi extensions are native Rust dynamic libraries (`cdylib`) that register tools, event handlers, resource discovery, providers, renderers, or UI components with the host through a stable C ABI (`rpi-plugin-sdk`). The host (`rpi` CLI / WorkrPi node) is responsible for loading, lifecycle, and permission boundaries.

This page is a practical guide for writing official or third-party extensions; for complete ABI details, refer to the [pi-rust extension author guide](https://github.com/bigfish1913/pi-rust/blob/main/docs/extensions/authoring.md) and the examples in the repository.

## Choose the reuse layer first

| Requirement | Dependency |
| --- | --- |
| Add a tool or command to `rpi` | Only `rpi-plugin-sdk` is needed |
| Shared sessions, workspaces, RPC, and event replay for Web / ACP / remote adapters | Additionally use `rpi-extcore` (a regular Rust library, not a plugin entry point) |

Do not link `rpi-extensions`, `rpi-cli`, or harness-private modules into a plugin; those belong to the host. The `rpi-extension` workspace currently pins `rpi-plugin-sdk = "=0.31.0"` and requires Rust 1.88 or newer. Extensions should follow the SDK version the host actually provides.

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
rpi-plugin-sdk = "0.31.0"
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

The host calls the unified entry point `rpi_plugin_register`. Minimal example:

```rust
rpi_plugin_sdk::export_plugin!(|api| {
    if let Some(declare) = api.declare {
        let status = declare(rpi_plugin_sdk::StbStringRef::from_str(
            r#"{"priority":60,"platforms":["linux","macos","windows"]}"#,
        ));
        if status != 0 {
            return status;
        }
    }
    let Some(register_tool) = api.register_tool else {
        return -1;
    };
    // Build the StableToolSchema and the execute/poll/cancel/destroy function table, then register
    let _ = register_tool;
    0
});
```

Rules:

- **Capability detection**: call only capabilities the host explicitly provides, checking whether the corresponding slot of `PluginApi` is `Some`. When a capability is missing, return a clear error or degrade — do not panic or rely on undefined semantics.
- **Declaration**: `declare` supports `priority` (lower runs earlier) and `platforms`.
- **ABI check**: check `abi_version` and `struct_size` before registering; on incompatibility, return a non-zero status and the host reports a load failure.
- **Shared image** (optional): when `rpi --host` supports shared plugin images, the cache lives in `local-host-v1/plugin-images-v1/`, so updating a plugin does not affect running sessions.
- **You can write plugins without `unsafe`**: prefer the SDK's safe macros and callback wrappers, and use `unsafe` only at the ABI boundary.

## Tool lifecycle

The normal path is `execute → poll → destroy`. Only the cancellation path calls `cancel` before destruction. See [tool approval and invocation](/en/extensions/lifecycle#tools).

- `execute` starts the work and returns a handle/state without blocking.
- `poll` reports progress, partial results, or the final result in a non-blocking way.
- Put long-running work on a thread or task; the cancellation flag must be able to end the work within a bounded time.
- Use explicit synchronization for shared mutable data; keep registration context and per-call handle state separate.
- When an individual tool fails, return a structured error rather than taking down the whole host.

### Host context

After parsing model parameters, the host injects reserved `__rpi` context (session ID, cwd, runtime handle, and so on). Extensions should:

- tolerate extra top-level fields, but never declare `__rpi` or host handles as model parameters;
- use the session/run identifiers injected by the host instead of assuming a global singleton;
- set limits on paths, URLs, commands, counts, and output sizes.

### Tool descriptions and schemas

Tool metadata is a public contract; a README does not automatically become model context:

- **description**: purpose, when to choose this tool over similar ones, prerequisites, externally visible side effects, and result limits.
- **parameter schema**: canonical names, nested structures, action-dependent requirements, defaults, ranges, and units; state explicitly whether the limits apply to result count, characters, bytes, request time, or total time.
- Keep optional fields optional; use parameter descriptions to explain action-dependent required fields (provider adapters may drop `if`/`then`).
- Give arrays concrete `items` and objects concrete `properties`; inline nested structures and avoid `$ref`/`$defs` (some Gemini converters do not resolve references).
- Do not put "accepted but deprecated" parse aliases into the model schema either; the schema should steer toward stable, predictable calls.
- Use the same constant/JSON file for schema tests and registration; do not maintain a test-only copy.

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

### Project-local extension packages

```sh
rpi package link --path ../my-rpi-extension --package my-rpi-extension
rpi package list
rpi package unlink my-rpi-extension
```

Project packages are stored in `.rpi/packages/<name>/` with the dynamic library in `extensions/`, and can also supply `skills/`, `prompts/`, and `themes/`. They are trusted local native Rust dynamic libraries; register only trusted source code.

### Manual loading and installation

```sh
rpi --extension ./target/debug/my_extension.dylib
rpi --extensions-dir ./target/debug
rpi install my-extension --path . --force
rpi install my-extension --build --force
rpi install my-rpi-extension --github owner/repo --version 1.2.3
```

`--extension`, `--extensions-dir`, `--skill`, and `--prompt-template` can all be repeated; `RPI_EXTENSIONS_DIR` can also list additional directories (semicolon-separated on Windows, colon-separated on Unix).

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

## References

- [pi-rust extension author guide (full version)](https://github.com/bigfish1913/pi-rust/blob/main/docs/extensions/authoring.md)
- [Model contract for tool descriptions](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)
- [Agent project structure](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [Packaging and publishing extensions](./publishing.md)
- [How to submit for listing](/en/ecosystem/submit)
