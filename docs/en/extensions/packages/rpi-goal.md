# `rpi-goal` — Session-Level Persistent Goal

`rpi-goal` sets a goal for the current session branch, and the Agent automatically continues after each settlement until the goal completes, becomes blocked, waits for an external event, or hits budget/safety limits. Goal state, usage, and waiting state survive reloads and context compaction.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-goal` (Session-Level Persistent Goal) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.2.8` |
| Latest version on crates.io | `0.2.8` |
| Source | [packages/rpi-goal](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-goal/README.md) · [crates.io](https://crates.io/crates/rpi-goal) |
| Install (recommended) | `rpi install rpi-goal` |
| Install (official repo / specific version) | `rpi install rpi-goal --github pi-rust/rpi-extension --version 0.2.8` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 372 |
| crates.io downloads (last 90 days) | 353 |
| GitHub Release platform archive downloads | 53 (`rpi-goal-v0.2.8`, 6 platform archives; manifest `rpi-extension.json` downloads 81) |
| Release date | 2026-12-04 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Commands

```text
/goal <objective>            start goal mode
/goal start <objective>      explicit start (can add --notes "extra note text", --tokens 100k)
/goal / /goal status         show status and budget
/goal pause                  pause continuation and cancel active runs (when the host supports Abort)
/goal resume                 resume paused, blocked, or limited goals
/goal stop                   complete and archive (aliases: done, complete)
/goal clear                  clear the goal and leftover project files
/goal turns <N>              turn budget (0 clears)
/goal time <dur>             wall-clock budget, e.g. 30m / 2h / 1h30m (0 clears)
/goal tokens <N>             token budget, e.g. 100k / 1.5m (0 clears)
/goal limit <N> [<dur>]      set turn and/or time budget together
/goal list                   list active and archived goals
/goal settings               read-only view of continuation limits
/goal help                   usage
```

`status`, `start`, `pause`, `resume`, `stop`, `done`, `complete`, `clear`, `list`, `help`, `turns`, `time`, `tokens`, `limit`, and `settings` are reserved first words; when the goal text begins with one of them, use `/goal start <objective>`. The goal is limited to 4,000 characters; reference files for longer instructions.

## Tools and States

| Tool | Purpose |
| --- | --- |
| `goal` | `start`, `update`, `pause`, `resume`, `complete`, `limit`, `show`, `list` |
| `goal_complete` | Requires the exact current `goal_id` and an evidence-based `summary`; an accepted summary is displayed as Markdown |
| `goal_blocked` | Requires the current `goal_id`, a reason, evidence, and `repeated_turns >= 3` |
| `goal_wait` | Requires the current `goal_id` and a reason; keeps the goal quietly waiting for an external event. `resume_after_ms` is a safety wake-up rather than a polling interval (values below 10000ms are clamped) |

| State | Meaning | Automatic continuation |
| --- | --- | --- |
| `active` | Advancing the goal | Yes |
| `waiting` | Waiting for an external event or deadline | No |
| `paused` | Paused by the user, an abort, or a safety limit | No |
| `blocked` | Evidence-backed repeated external blocker | No |
| `usage_limited` | Provider reported a usage/quota limit | No |
| `budget_limited` | Turn, time, or token budget exhausted | No |
| `complete` | `goal_complete` or `/goal stop` was accepted | No |

Resuming from any stopped state with `/goal resume` rotates the goal id and resets the safety epoch; resuming a waiting goal keeps its id.

## How It Works

- **One goal per session branch**: State is stored in the current branch's `goal-state` custom entry, not in project files, and does not leak to other sessions or workspaces.
- **Continues only from settlement boundaries**: `AgentSettled` wakes a single process-level worker, sending at most one continuation message per settlement boundary; no continuation is injected during active turns.
- **Explicit stop reasons**: Ordinary assistant text never completes the goal; `goal_complete`, `goal_blocked`, and `goal_wait` all validate the current goal id.
- **Stops take effect immediately**: `/goal pause` and limit-triggered stops cancel in-progress work through the host `Abort`; when the host lacks that capability it reports an explicit error and stops at the next turn boundary.
- **Stale calls are rejected**: After a replace, pause, clear, completion, or limit state change, delayed calls carrying an old goal id are rejected.
- **Child Agent isolation**: Child Agents must not manage the parent goal, and their turns do not count toward the parent goal's turns.
- Goals start repeated paid model turns and may modify the workspace; the default safety limits are not dollar-cost caps, so set budgets carefully.

## Continuation Limits and Host Verification

The continuation limits configuration file is `~/.rpi/agent/goal.json` (`RPI_CODING_AGENT_DIR` overrides the directory):

```json
{
  "continuationLimits": {
    "automaticTurns": 25,
    "noProgressTurns": 3
  }
}
```

- `automaticTurns` counts model responses during automatic goal work (including tool loops); `null` means Unlimited (the status bar shows `Unlimited`).
- `noProgressTurns` counts consecutive tool-less automatic outputs, compared using fixed-size fingerprints without storing original text; `null` disables the safeguard.
- When the file is missing, defaults are used and no file is created; an invalid file also uses defaults and is marked read-only in `/goal settings`, preventing typos from silently disabling safeguards.
- Manual edits take effect on the next session start or `/reload`; writing the file from the TUI is not supported.

**Host verification bridge** (optional): An embedding host can record external acceptance results through the hidden command surface `/goal _verify-result`, for example `{"goalId":"<16-hex>","outcome":"pass"}`, or `{"goalId":"<16-hex>","outcome":"notSatisfied","reason":"<reason not satisfied>","nextAction":"<next step instruction>"}`; `notSatisfied` requires `nextAction` and enqueues the action into the goal's pending actions, while `pass` only records the result and clears pending actions. A goal stopped by the user with `/goal stop` is not reopened.

## Related Links

- [Tasks, Planning, and Collaboration guide](/en/extensions/guides/agent-workflow#rpi-goal)
- [WorkrPi Goal bar](/en/workrpi/desktop/workspace#questions-approvals-and-error-recovery)
- [rpi-goal README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-goal/README.md)
- [rpi-goal source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal)
- [crates.io: rpi-goal](https://crates.io/crates/rpi-goal)
- [GitHub Release: rpi-goal-v0.2.8](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-goal-v0.2.8)
- [Extension catalog](/en/extensions/catalog)

