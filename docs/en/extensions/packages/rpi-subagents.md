# `rpi-subagents` — Host-Managed Sub-Agent Delegation

`rpi-subagents` registers the `delegate_task` tool and uses the host's `IndependentRun` capability to create managed in-memory child sessions **within the current host process**, streaming progress and delivering a structured report on completion. It is not a subprocess tool and creates no worktree or filesystem sandbox.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-subagents` (Host-Managed Sub-Agent Delegation) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.21` |
| Latest crates.io version | `0.1.21` |
| Source | [packages/rpi-subagents](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-subagents/README.md) · [crates.io](https://crates.io/crates/rpi-subagents) |
| Installation (recommended) | `rpi install rpi-subagents` |
| Installation (official repo / specific version) | `rpi install rpi-subagents --github pi-rust/rpi-extension --version 0.1.21` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 400 |
| crates.io downloads (last 90 days) | 383 |
| GitHub Release platform archive downloads | 70 (`rpi-subagents-v0.1.21`, 6 platform archives; manifest `rpi-extension.json` downloads 181) |
| Release published | 2026-12-04 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## How Delegation Works

- Child sessions inherit the parent session's currently effective model/provider bindings (including private authentication and endpoints), thinking level, prompts and resources, active project tools, working directory, and approval hooks; switching models and explicitly loaded providers require no rebuilding of CLI arguments.
- Subtasks **do not copy the parent conversation history** and must be self-contained: goal, necessary context and paths, allowed scope, constraints, acceptance checks, and expected report.
- `role` is only a label; it does not select a predefined agent, prompt, tools, or permissions.
- Sub-agents cannot delegate further; the `sessionId` returned by the host identifies the child conversation record, while shared extension tools remain owned by the parent session.
- Permission requests and `ask_user` go directly to the parent UI mailbox; when there is no interactive consumer, they remain explicit denials/errors rather than being allowed by default.
- Parallel subtasks share the workspace and extension state: assign non-overlapping write scopes first; this is not an OS security sandbox.

## Parameters, Limits, and Reports

| Parameter | Default and Range |
| --- | --- |
| `task` | The only required model field; a non-whitespace string, 20,000 UTF-8 bytes max by default. Raw text (including surrounding whitespace) is forwarded verbatim. `RPI_SUBAGENT_MAX_TASK_BYTES` (1–1,048,576) can adjust the limit before startup |
| `role` | Defaults to `worker` when omitted or non-string; 1–200 UTF-8 bytes after trimming; empty/whitespace-only is rejected |
| `maxTurns` | Defaults to 8, clamped to 0–32; 0 disables the turn guard and requires the host to accept unlimited child turns; `RPI_SUBAGENT_MAX_TURNS=0` can pin the unlimited policy, while 1–32 pins a finite budget |
| `timeoutSeconds` | Defaults to 300, clamped to 10–1800; total wall-clock budget for the subtask, including model generation, tool execution, and waiting |

Example:

```json
{
  "task": "Review packages/rpi-subagents/README.md and compare with src/lib.rs. Read-only; do not modify files. Check parameter defaults and host-managed vs. subprocess wording. Report inconsistencies, paths, and suggested fixes; acceptance: every exposed parameter has been checked.",
  "role": "reviewer",
  "maxTurns": 8,
  "timeoutSeconds": 300
}
```

- Progress callbacks carry **cumulative text snapshots** rather than individual child deltas, so consumers should replace the displayed text; a single poll is merged into at most one snapshot; when deltas are saved, text across turns is preserved and no cumulative copy is kept in the queue.
- Partial tool results include `details: {kind:"rpi-delegation-progress", progressPercent}`; the percentage is estimated from elapsed time and the child timeout (starting at 1 and reaching at most 95) and is not completion progress.
- The final report has `kind: "rpi-delegation"` and, on success, `progressPercent: 100`.
- Both the report and `turnLimited` must be checked; `status: "completed"` or exit code 0 does not mean acceptance passed, and the caller still needs to inspect actual artifacts and run acceptance checks.
- The host and extension must support the corresponding protocol together; old hosts explicitly require an upgrade and do not fall back to a default-configured subprocess.
- Verification: `cargo test -p rpi-subagents`.

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-subagents)
- [rpi-orchestrator (subprocesses and task graphs)](/en/extensions/packages/rpi-orchestrator)
- [rpi-devflow (workflow package that uses delegate_task)](/en/packages/rpi-devflow)
- [rpi-subagents README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-subagents/README.md)
- [rpi-subagents source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents)
- [crates.io: rpi-subagents](https://crates.io/crates/rpi-subagents)
- [GitHub Release: rpi-subagents-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-subagents-v0.1.21)
- [Extension Catalog](/en/extensions/catalog)

