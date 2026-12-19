# `rpi-plan-mode` — Read-Only Plan Mode

`rpi-plan-mode` adds a CodeX-like plan mode to rpi: first explore requirements read-only, then submit a reviewable Markdown implementation plan, without modifying code during planning. It is a design/approval workflow, not a task scheduler, sub-agent dispatcher, or execution orchestration DAG.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-plan-mode` (Read-Only Plan Mode) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.2.6` |
| Latest crates.io version | `0.2.6` |
| Source | [packages/rpi-plan-mode](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-plan-mode/README.md) · [crates.io](https://crates.io/crates/rpi-plan-mode) |
| Installation (recommended) | `rpi install rpi-plan-mode` |
| Installation (official repo / specific version) | `rpi install rpi-plan-mode --github pi-rust/rpi-extension --version 0.2.6` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 245 |
| crates.io downloads (last 90 days) | 245 |
| GitHub Release platform archive downloads | 47 (`rpi-plan-mode-v0.2.6`, 6 platform archives; manifest `rpi-extension.json` downloads 132) |
| Release published | 2026-12-04 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Commands and Tools

| Command | Effect |
| --- | --- |
| `/plan` | Show current status |
| `/plan start` | Enter plan mode |
| `/plan <request>` | Enter plan mode and submit a planning request |
| `/plan show` | View the current or last saved plan |
| `/plan finalize` | Report whether a plan is saved (does not imply approval or execution) |
| `/plan exit` | Leave plan mode |

| Tool | Description |
| --- | --- |
| `plan_mode_start` | Optional string `request` (trimmed; empty counts as no request). The model may enter plan mode on its own for complex tasks; entering again while active keeps it active and does not reset the plan |
| `plan_mode_complete` | Required string `plan`, valid only while plan mode is active; after trimming it is limited to 50,000 Unicode characters (not bytes); submitting saves the plan, exits plan mode, and restores the previous tool set |

Example:

```json
{"plan":"1. Investigate the existing implementation and tests\n2. Modify src/foo.rs and add unit tests\n3. Run cargo test and clippy"}
```

## Behavior During Planning

- While active, the exact tool allowlist is **`read`, `bash`, `docs`, `plan_mode_complete`**. This restricts tool names, not shell commands: `bash` should be used only for non-modifying inspection and is **not a read-only sandbox**.
- The model should not edit files or implement changes during planning; it should write the scope, affected files, concrete implementation steps, settled decisions, risks, and verification/acceptance checks into a complete Markdown design.
- Submitting a plan does not grant user approval or start implementation; user confirmation required by the workflow still applies.
- The plan is saved in a `plan-mode` custom entry on the current session branch; the session branch is the source of truth, and forking, tree navigation, and resume restore the corresponding plan state.
- Result details include the full Markdown plan and a structured outline; the extension recognizes `[DONE:1]` markers and checkbox forms (such as `- [x] 2. Run tests`) as progress display metadata—they are not scheduling nodes.
- Entering from an inactive state via `/plan start` or `plan_mode_start` clears the previous in-memory plan; entering again while active does not reset it. `/plan show` views the current or last completed plan.

**Scope boundaries**: Use `rpi-todo` for routine task tracking; use `rpi-orchestrator` or `rpi-workflow` for multi-task dependencies and parallel execution. WorkrPi's planning approval workflow also uses this extension (for example, the `rpi-devflow` package).

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-plan-mode)
- [rpi-devflow workflow](/en/packages/rpi-devflow)
- [rpi-orchestrator (execution DAG)](/en/extensions/packages/rpi-orchestrator)
- [rpi-plan-mode README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-plan-mode/README.md)
- [rpi-plan-mode source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode)
- [crates.io: rpi-plan-mode](https://crates.io/crates/rpi-plan-mode)
- [GitHub Release: rpi-plan-mode-v0.2.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-plan-mode-v0.2.6)
- [Extension Catalog](/en/extensions/catalog)

