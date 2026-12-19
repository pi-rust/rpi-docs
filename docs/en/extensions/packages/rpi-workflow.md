# `rpi-workflow` — Versioned Project Workflows

`rpi-workflow` lets projects create, revise, check, and run reusable workflows: definitions are stored under the project's `.rpi/workflows/`, and each revision is immutable; workflows invoke ordinary rpi tools in sequence, supporting input references, previous-step output references, checkpoints, and explicit interruption recovery.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-workflow` (versioned project workflows) |
| Category | Tasks, planning & collaboration |
| Official catalog version | `0.1.1` |
| Latest crates.io version | `0.1.1` |
| Source | [packages/rpi-workflow](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-workflow/README.md) · [crates.io](https://crates.io/crates/rpi-workflow) |
| Installation (recommended) | `rpi install rpi-workflow` |
| Installation (official repo / specific version) | `rpi install rpi-workflow --github pi-rust/rpi-extension --version 0.1.1` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 16 |
| crates.io downloads (last 90 days) | 16 |
| GitHub Release platform archive downloads | 28 (`rpi-workflow-v0.1.1`, 6 platform archives; manifest `rpi-extension.json` downloads 35) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Workflow Tool

| Action | Parameters | Result |
| --- | --- | --- |
| `create` | `id` and `definition` or `template` | Saves and returns revision 1 |
| `update` | `id`, `expectedRevision`, `definition` | Saves a new revision if the expected revision is the current version (optimistic concurrency) |
| `list` | Optional `after`, `limit` | Returns IDs and latest revision numbers; use `nextAfter` to continue paging |
| `get` | `id`, optional `revision` | Reads the specified revision, latest by default |
| `check` | `id`, optional `revision`, `input` | Returns `healthy` and step diagnostics; checks reference rules, inputs, provable parameter sizes, and active tool names without executing steps |
| `run` | `id`, optional `revision`, `input`, `timeoutMs`, `acknowledgeRunId` | Pins the revision at launch; returns run status and, on success, exposes the last step's structured `details` as `output` |
| `status` | `id` | Returns the latest checkpoint for this workflow on the current session branch |

Examples (using the Todo template):

```json
{"action":"create","id":"follow-up","template":{ }}
```

```json
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
```

```json
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
```

- A template is a `{schemaVersion:1, id:"namespace/name", version:positive integer, definition}` object; a new definition records the template ID and version and can evolve independently afterward. Step implementations are ordinary tools registered by the host.
- Reference syntax: `{"$input":"/text"}` references any input part; `{"$step":{"id":"list","pointer":"/nextId"}}` references a previous step's structured `details` (JSON Pointer, `""` selects the whole value). References are embedded in objects or arrays as JSON values.
- Tool names, parameter keys, and step order are fixed by the definition; do not put secrets in reusable templates and definitions.
- Files live in the host workspace's `.rpi/workflows/`; revision files are immutable to tools, `update` checks the expected revision and publishes the next file without overwriting concurrent writers; old revisions remain available to `get`/`check`/`run`.
- Requires host support for ToolProgram v1 and filtered, conditional session entry writes.

## Checkpoints, Recovery, and Limits

- Run state belongs to the current session branch. Protected checkpoints are written before each dispatch and after the host confirms each result; `status` returns the pinned definition revision, run ID, completed step IDs, and any unconfirmed steps.
- `outcome_unconfirmed` means the step may have already produced side effects: the next `run` of that workflow on the branch requires the user to provide the exact `acknowledgeRunId` after reviewing the unresolved impact, and then starts a fresh run from step 1.
- `between_steps` contains only confirmed results; `failed`, `stopped`, and `completed` describe confirmed terminal states. Any new run starts from step 1.
- At most **32 sequential steps**; definitions, inputs, and resolved step parameters each have a **64 KiB** encoded limit; structured step results retain at most **256 KiB** total; default run deadline is 30 seconds, maximum 120 seconds.
- Cancellation or timeout before the host launches the call is recorded as stopped (when the write succeeds); once the host launch call is attempted, an interruption may leave a step result unconfirmed, and recovery must explicitly start a new run.
- Verification: `cargo test --locked -p rpi-workflow`, Clippy, and `packages/rpi-workflow/tests/native_workflow_smoke.py` using a real native extension (template creation, read-only checks, cross-extension execution, revision updates, branch switching, and checkpoint recovery after process restart).

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-workflow)
- [rpi-todo (common workflow step tool)](/en/extensions/packages/rpi-todo)
- [rpi-orchestrator (parallel task graphs)](/en/extensions/packages/rpi-orchestrator)
- [rpi-workflow README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-workflow/README.md)
- [rpi-workflow source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow)
- [crates.io: rpi-workflow](https://crates.io/crates/rpi-workflow)
- [GitHub Release: rpi-workflow-v0.1.1](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-workflow-v0.1.1)
- [Extension catalog](/en/extensions/catalog)

