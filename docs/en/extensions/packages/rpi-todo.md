# `rpi-todo` — Session Todo List

`rpi-todo` provides a Pi-compatible todo list for the current session: the model uses the `todo` tool to track pending, in-progress, and completed tasks, and users can use `/todos` to view the state of the same branch. State is saved in the session branch, and fork and branch switches restore separately.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-todo` (session todo list) |
| Category | Tasks, planning & collaboration |
| Official catalog version | `0.3.7` |
| Latest crates.io version | `0.3.7` |
| Source | [packages/rpi-todo](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-todo/README.md) · [crates.io](https://crates.io/crates/rpi-todo) |
| Installation (recommended) | `rpi install rpi-todo` |
| Installation (official repo / specific version) | `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 407 |
| crates.io downloads (last 90 days) | 338 |
| GitHub Release platform archive downloads | 82 (`rpi-todo-v0.3.7`, 6 platform archives; manifest `rpi-extension.json` downloads 118) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Tool Actions and Parameters

```text
todo: list | add | update | toggle | clear
```

| Parameter | Default / requirement | Description |
| --- | --- | --- |
| `action` | Default `list` | `list`, `add`, `update`, `toggle`, `clear` |
| `text` | Required for `add` | Must be non-empty after trimming whitespace; ignored by other actions |
| `id` | Required for `update` / `toggle` | Unsigned 64-bit integer; use the stable ID returned by `list` / `add` |
| `status` | Required for `update` | `pending`, `in_progress`, `completed` |
| `includeDone` | Default `false` | Only affects the text output of `list`; the result `details` always includes all tasks |

Example:

```json
{"action":"add","text":"Fix the login test and run cargo test"}
{"action":"list","includeDone":true}
{"action":"update","id":0,"status":"in_progress"}
{"action":"toggle","id":1}
{"action":"clear"}
```

- IDs start at **0** and are stable; after removing or restoring a session, an ID does not necessarily equal the array position, so run `list` before operating.
- When the target state is known, prefer `update`; `toggle` flips the completed state and clears `in_progress`.
- `clear` deletes all tasks (including completed ones) and resets the next ID to 0.
- Each successful mutation appends a `todo-state` custom entry before publishing the in-memory state and confirms a non-empty `entryId`; listing, no-op updates, empty clears, and invalid input do not append.
- On restore, only the latest `todo-state` snapshot on the current branch is queried (`filtered: true`, `limit: 1`), without reading the full conversation record. If restore fails or the append confirmation is ambiguous, reads and writes are blocked until the session reloads.
- Suitable for executable work tracking; it should not replace project-level long-term backlogs, orchestration DAGs, or design approvals.

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-todo)
- [rpi-plan-mode](/en/extensions/packages/rpi-plan-mode)
- [rpi-todo README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-todo/README.md)
- [rpi-todo source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo)
- [crates.io: rpi-todo](https://crates.io/crates/rpi-todo)
- [GitHub Release: rpi-todo-v0.3.7](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-todo-v0.3.7)
- [Extension catalog](/en/extensions/catalog)

