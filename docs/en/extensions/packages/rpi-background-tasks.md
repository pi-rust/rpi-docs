# `rpi-background-tasks` — Background Command Tasks

`rpi-background-tasks` lets long commands (development servers, watchers, large builds, full test suites) keep running after the tool call returns: `background` starts one and immediately returns a job ID, while `jobs` lists, reads recent output from, or stops tasks.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-background-tasks` (Background Command Tasks) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.6` |
| Latest version on crates.io | `0.1.6` |
| Source | [packages/rpi-background-tasks](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-background-tasks/README.md) · [crates.io](https://crates.io/crates/rpi-background-tasks) |
| Install (recommended) | `rpi install rpi-background-tasks` |
| Install (official repo / specific version) | `rpi install rpi-background-tasks --github pi-rust/rpi-extension --version 0.1.6` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 72 |
| crates.io downloads (last 90 days) | 54 |
| GitHub Release platform archive downloads | 34 (`rpi-background-tasks-v0.1.6`, 6 platform archives; manifest `rpi-extension.json` downloads 39) |
| Release date | 2026-12-04 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Tools and Parameters

| Tool | Parameters | Behavior |
| --- | --- | --- |
| `background` | `{command, label?}` | Starts the command and **returns immediately** (never waits for the process), returning the job id and pid |
| `jobs` | `{action:"list"|"tail"|"kill", jobId?, lines?, includeDone?}` | Lists all tasks and their status, reads the latest output of a task, or stops a running task |

```json
{"command":"npm run dev","label":"dev server"}
{"action":"list"}
{"action":"tail","jobId":0,"lines":40}
{"action":"kill","jobId":0}
```

Example `background` return:

```text
Started background job 0 (pid 90788) — label: dev server
Command: npm run dev
This call returned immediately; the process is still running.
Use the `jobs` tool with action=tail, jobId=0 to read its output; action=list for all jobs; action=kill to stop it.
```

In the terminal, `/jobs` opens the current session's task inspector.

## Session Ownership and State Semantics

- **A task is owned by the session that created it**: The `__rpi.sessionId` injected by the host on each plugin tool call is recorded when the task is created and never changes.
- `jobs` list/tail/kill only sees the caller's own tasks. Forked or cloned sessions are different sessions: they inherit the conversation but not background work, and cannot view or stop the parent session's tasks.
- Persisted `background-tasks` snapshots are written per session and list only that session's tasks; one session's records never include another session's commands or pids.
- When the host does not provide a session ID, the tool fails instead of falling back to project level (avoiding all sessions in the same directory sharing tasks). Accessing another session's job id returns `job <id> belongs to another session`, distinguishing it from a nonexistent ID.
- Job IDs increase monotonically within the host process, starting at 0 and remaining globally unique; they are not guaranteed to be consecutive per session.
- Each task is always in a well-defined state vocabulary (running, exited, failed, canceled, etc.; see the state and snapshot contract in the package README); during execution it is subject to session lifecycle and host exit cleanup constraints.
- See the package README for verification and platform behavior (process-tree ownership, session identity); local build: `cargo build --locked -p rpi-background-tasks`.

## Related Links

- [Tasks, Planning, and Collaboration guide](/en/extensions/guides/agent-workflow#rpi-background-tasks)
- [rpi-todo (session to-do list)](/en/extensions/packages/rpi-todo)
- [rpi-background-tasks README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-background-tasks/README.md)
- [rpi-background-tasks source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks)
- [crates.io: rpi-background-tasks](https://crates.io/crates/rpi-background-tasks)
- [GitHub Release: rpi-background-tasks-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-background-tasks-v0.1.6)
- [Extension catalog](/en/extensions/catalog)

