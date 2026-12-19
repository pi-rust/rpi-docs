# `rpi-lens` — Code Diagnostics Check

`rpi-lens` provides the bounded diagnostic tool `code_lens`, which runs only one whitelisted check: `git diff --check`, `cargo check`, `cargo fmt -- --check`, or `cargo clippy -- -D warnings`. It does not run tests, accept arbitrary commands or arguments, apply formatting, or fix diagnostics.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-lens` (code diagnostics check) |
| Category | Code, search, and networking |
| Official catalog version | `0.1.20` |
| Latest crates.io version | `0.1.20` |
| Source | [packages/rpi-lens](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-lens/README.md) · [crates.io](https://crates.io/crates/rpi-lens) |
| Install (recommended) | `rpi install rpi-lens` |
| Install (official repo / specific version) | `rpi install rpi-lens --github pi-rust/rpi-extension --version 0.1.20` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 368 |
| crates.io downloads in the last 90 days | 350 |
| GitHub Release platform archive downloads | 27 (`rpi-lens-v0.1.20`, 6 platform archives; manifest `rpi-extension.json` downloads: 51) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Parameters and Checks

| Parameter | Default | Convention |
| --- | --- | --- |
| `check` | `diff` | One of `diff`, `cargo`, `fmt`, `clippy` |
| `cwd` | Session workspace (falls back to process directory) | Child process working directory; an empty value uses the default, and relative paths resolve from the default directory |
| `timeoutSeconds` | 60 | Integer 1–120; non-integer/invalid values fall back to 60 |

| `check` | Command | Description |
| --- | --- | --- |
| `diff` | `git diff --check` | Checks unstaged tracked files for whitespace errors; does not check staged files, untracked files, or the full diff |
| `cargo` | `cargo check` | Requires a Cargo project |
| `fmt` | `cargo fmt -- --check` | Requires the rustfmt component to be installed |
| `clippy` | `cargo clippy -- -D warnings` | Requires the clippy component to be installed |

Example (check formatting of a specific Cargo directory from the repository root):

```json
{"check":"fmt","cwd":"packages/rpi-lens","timeoutSeconds":45}
```

`{}` is equivalent to checking `diff` with a 60-second timeout.

## Result Format and Limits

- Successful output text starts with `check=<selector> exit=<code>`, followed by stdout and then stderr. Non-zero exit codes still return normal diagnostic output.
- When the process has no numeric exit code, report `exit=-1`; failures while starting, waiting, collecting, or timing out return a tool error.
- Output is fully buffered and then truncated to **40,000 bytes** plus `\n[truncated]`, preserving complete UTF-8 characters; this limit does not constrain how much output or memory the child process produces.
- The 120-second timeout only terminates and waits for the direct child process and does not guarantee termination of its descendants; cancellation is checked only before execution and does not interrupt a synchronously running command.
- Output pipes are collected only after the wait ends, so a child process that produces a lot of output may fill the pipe and time out; the collection phase does not count toward the wait timeout, so this is not a hard end-to-end deadline or a process-tree cleanup guarantee.
- Cargo commands may run build scripts, access the network, and write build/cache artifacts; this is not a read-only sandbox.
- Verification: `cargo test -p rpi-lens`.

## Related Links

- [Code tools and networking guide](/en/extensions/guides/code-and-web#rpi-lens)
- [WorkrPi project test plugin](/en/plugins/catalog#project-runner)
- [rpi-lens README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-lens/README.md)
- [rpi-lens source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens)
- [crates.io: rpi-lens](https://crates.io/crates/rpi-lens)
- [GitHub Release: rpi-lens-v0.1.20](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-lens-v0.1.20)
- [Extension catalog](/en/extensions/catalog)

