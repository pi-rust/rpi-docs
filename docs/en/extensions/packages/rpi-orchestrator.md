# `rpi-orchestrator` — Subprocess Delegation and Task Graph Orchestration

`rpi-orchestrator` provides three tools: `subagent`, `plan`, and `dispatch`. It starts independent `rpi -p` subprocesses to execute tasks, maintains a task-dependency DAG within the session, and dispatches concurrently in ready waves. Unlike `rpi-subagents`'s host in-memory child sessions, it is also distinct from `rpi-plan-mode`'s read-only design workflow.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-orchestrator` (Subprocess Delegation and Task Graph Orchestration) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.21` |
| Latest crates.io version | `0.1.21` |
| Source | [packages/rpi-orchestrator](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-orchestrator/README.md) · [crates.io](https://crates.io/crates/rpi-orchestrator) |
| Installation (recommended) | `rpi install rpi-orchestrator` |
| Installation (official repo / specific version) | `rpi install rpi-orchestrator --github pi-rust/rpi-extension --version 0.1.21` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 292 |
| crates.io downloads (last 90 days) | 292 |
| GitHub Release platform archive downloads | 36 (`rpi-orchestrator-v0.1.21`, 6 platform archives; manifest `rpi-extension.json` downloads 81) |
| Release published | 2026-12-05 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## The Three Tools

**`subagent`**: Runs a bounded task in a new `rpi -p` subprocess and returns bounded output. It does not copy the parent conversation; it shares the workspace and creates no worktree or sandbox.

| Parameter | Required | Default | Range |
| --- | --- | --- | --- |
| `task` | Yes | — | Non-whitespace, max 20,000 UTF-8 bytes by default (`RPI_SUBAGENT_MAX_TASK_BYTES` configurable) |
| `role` | No | `worker` | Recorded only; currently does not change behavior |
| `provider` | No | Parent binding (best-effort inheritance) | Non-empty override passed as `--provider`; also disables inheritance of both provider and model |
| `model` | No | Parent binding (best-effort inheritance) | Non-empty override passed as `--model`; also disables inheritance of both |
| `maxTurns` | No | 8 | 1–32 |
| `timeoutSeconds` | No | 300 | 10–1800 |

```json
{"task":"Review packages/rpi-lens for bugs","role":"reviewer","maxTurns":6,"timeoutSeconds":120}
```

**`plan`**: Maintains a session-level in-memory task graph, isolated by the session identity provided by the host (switching sessions starts with an empty graph; old hosts or temporary sessions share a fallback graph).

| Action | Parameters | Effect |
| --- | --- | --- |
| `set` | `nodes` (non-empty JSON array) | Replace the graph, validating IDs, dependencies, and acyclicity |
| `update` | `addNodes` / `removeIds` / `setDeps` / `reset` | Atomically add, remove, modify dependencies, and reset in that order |
| `show` | — | Render the current graph |

Node fields: `id`, `task` (both required and trimmed), `deps?`, `role?`, `provider?`, `model?`, `maxTurns?`, `timeoutSeconds?`, `expectFile?`, `verify?`. `deps` defaults to `[]`; dependencies must exist and be acyclic; there is no hard limit on the number of nodes.

**`dispatch`**: Called once per ready wave; nodes are scheduled only after their dependencies complete. `expectFile` verifies file existence, and `verify` runs a focused verification command. A node should be marked complete only when concrete evidence passes; exit code 0 (including reaching the turn limit) does not mean acceptance passed.

## Limitations and Design Notes

- Each `subagent` node is a separate subprocess; tasks must include the absolute workspace path, allowed files, constraints, deliverables, and acceptance checks.
- Parallel tasks share workspace files: you must assign non-overlapping write ownership and check the results yourself.
- If a child process exits successfully but has no final text, the tool explicitly reports the missing text; check the generated artifacts or other deliverables.
- `plan` is an **execution DAG**, not the read-only design and user-approval workflow of `plan_mode_start` / `plan_mode_complete`; first confirm the approach with plan mode, then use it to dispatch approved work.
- When old host versions lack the session identity field, they share a fallback graph instead of refusing; `plan`/`dispatch` results carry the graph in `details` for inspection.
- See the package README, `DESIGN.md`, and `ARCHITECTURE.md` for verification and design documentation.

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-orchestrator)
- [rpi-subagents (host in-memory child sessions)](/en/extensions/packages/rpi-subagents)
- [rpi-plan-mode (read-only planning)](/en/extensions/packages/rpi-plan-mode)
- [rpi-orchestrator README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-orchestrator/README.md)
- [rpi-orchestrator source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator)
- [crates.io: rpi-orchestrator](https://crates.io/crates/rpi-orchestrator)
- [GitHub Release: rpi-orchestrator-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-orchestrator-v0.1.21)
- [Extension Catalog](/en/extensions/catalog)

