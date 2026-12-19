# Task, Planning, and Collaboration Extensions

This group of extensions helps the Agent organize work: planning, goal tracking, to-dos, subagents, workflows, background tasks, approvals, and memory.

## rpi-plan-mode

Read-only planning mode: investigate requirements first, then submit a Markdown plan for review. It is **not** a task scheduler, and it does not automatically approve or execute the plan.

### Commands and Tools

```text
/plan                  # show status
/plan start            # enter planning mode
/plan <request>        # enter and submit a planning request
/plan show             # show the current or last saved plan
/plan finalize         # show whether a plan is saved (not an approval)
/plan exit             # leave planning mode
```

Model tools:

- `plan_mode_start`: optional `request`, enters planning mode.
- `plan_mode_complete`: submit a complete Markdown plan; at most 50,000 Unicode characters (after trimming leading and trailing whitespace). The plan is saved in the `plan-mode` entry of the current session branch.

The only tools allowed during planning are `read`, `bash`, `docs`, and `plan_mode_complete`. The restriction is on tool names, not shell commands: `bash` is for non-mutating inspection only and is not a read-only sandbox. After a plan is submitted, the tool set from before entering is restored.

## rpi-goal

Sets a goal for the current session branch; the Agent automatically continues after each settlement until the goal is completed, blocked, waiting for an external event, or reaches a limit.

```text
/goal Ship the release, then open the PR
/goal status
/goal pause
/goal resume
/goal stop            # complete and archive; aliases done / complete
/goal clear
/goal turns 20
/goal time 2h
/goal tokens 100k
/goal start <goal> --notes "additional context text" --tokens 100k
```

- The goal is saved in the `goal-state` entry of the session branch; switching branches does not leak it into other sessions.
- Continuation is triggered from the `AgentSettled` boundary and never injects into a turn that is already running.
- Explicit stop tools: `goal_complete`, `goal_blocked`, and `goal_wait`, all of which verify the current goal id; ordinary assistant text never completes the goal.
- `/goal pause` and hitting a limit cancel the current run through the host `Abort`.
- Budgets cover turns, wall-clock time, and cumulative Tokens, plus an auto-continuation cap and repeated no-progress protection.
- State and used counts survive continuation and compaction.
- Goal mode starts repeated paid model turns and may modify the workspace; the default limits are not a cost ceiling, so set budgets carefully.

In WorkrPi, when a session has `rpi-goal` loaded, a Goal bar appears above the input box where you can pause, resume, edit, or clear the goal.

## rpi-todo

A to-do list for the current session, suited to tracking actionable tasks rather than long-term project backlogs or orchestration DAGs.

```json
{"action":"add","text":"Fix the login test and run cargo test"}
{"action":"list","includeDone":true}
{"action":"update","id":0,"status":"completed"}
{"action":"toggle","id":1}
{"action":"clear"}
```

- Task IDs start at 0 and are stable; run `list` first to get exact IDs before acting.
- Statuses: `pending`, `in_progress`, `completed`.
- `clear` deletes all tasks (including completed ones) and resets the next ID to 0.
- State is stored in a `todo-state` custom entry of the session branch; forks and branch switches each restore their own state.
- Type `/todos` in the interactive interface to view it.

## rpi-optchat

Session-level persistent memory: records the current branch's messages and tool activity as `optchat-entry`, folded into a summary view within a 128 KB budget for the model and the user to recall.

### Tools

| Tool | Purpose |
| --- | --- |
| `zoom` | `id` plus optional `n`, `offset`, `limit`. `n=1` opens the original message (paged in 25000-character chunks); `n` as a power of two opens the summary block of `n` messages starting at `id` |
| `search` | `text` plus optional `before`; case-insensitive content search, 20 results per page from newest to oldest |

### Commands

```text
/optchat                 status: message count, view lines, bytes, type statistics
/optchat view [lines]    show the summary view (latest 40 lines by default; all up to 30000 bytes)
/optchat zoom <id> [n]   open a message or summary block
/optchat search <text>   search recorded messages
/optchat note <text>     append a persistent note
/optchat import <file> [--format claude|chatgpt|jsonl|text]
/optchat profile [name]  show or switch cross-session profiles
/optchat compact on|off  whether the model may rewrite summary lines
```

Memory is saved with the session branch: a fork follows the new branch, and restoring a session reloads it. No worker runs in the background, and the model is not called unless compaction is enabled.

## rpi-btw

Use `/btw` to ask a read-only side question without interrupting the main task and without writing the question and answer into the main conversation record.

```text
/btw
/btw What assumptions does the current design make about the session lifecycle?
/btw status
/btw hide
/btw show
/btw cancel
/btw new Another question
/btw clear
```

- A side chat uses the model, Provider binding, and thinking settings in effect at submission time; a new thread carries at most 64 KiB of committed main-conversation text.
- Side chat requests have no tools, and history is kept in memory only.
- On a wide terminal in fullscreen, the sidebar appears on the right; on a narrow terminal or in regular mode it fills the view.
- 1–20,000 UTF-8 bytes per question; default timeout 120 seconds; at most 256 KiB / 8192 text deltas per answer; the queue holds up to 8 questions and keeps 16 completed turns.
- Requires a host that supports the SideQuestion protocol (rpi 0.6.0+).

## rpi-ask-user

An interactive question tool for when an explicit decision from the user is needed.

```json
{
  "question": "Which deployment target?",
  "options": ["staging", "production"],
  "header": "Deployment"
}
```

- Supports a single question or `questions[]` (1–3 sequential questions).
- `type` is `question` (default) or `confirm`.
- Question text (trimmed) is 1–500 characters; up to 5 options, or 6 for multiple choice.
- `allowMultiple` defaults to `false`; `allowFreeform` defaults to `true`; option objects use `title` and an optional `description`.
- `timeout` is a positive whole number of seconds per question; **do not set `timeout` on open-ended questions**, or they may time out and fail without an answer. Short choices that really need a limit should get at least 300 seconds.
- Requires an interactive UI; hosts without a UI return an explicit error. Submitted answers are displayed as read-only question-and-answer cards.

## rpi-permissions

Stores and checks tool-call permission rules.

```json
{"action":"check","tool":"Bash","value":"git push origin main","cwd":"/project"}
{"action":"grant","rule":"Bash(git push *)","effect":"deny","cwd":"/project"}
{"action":"revoke","rule":"Bash(git push *)","cwd":"/project"}
{"action":"list"}
```

- Rules use the form `Tool(pattern)`, where only `*` is a wildcard.
- Reads `<cwd>/.pi/permissions.json`, otherwise `$RPI_AGENT_DIR/permissions.json`, otherwise `~/.pi/agent/permissions.json`.
- `grant` / `revoke` always write to the project file; when the project file does not exist, a local policy is written based on the global rules, without modifying the global file.
- `deny` takes precedence; if a tool has an allow list, calls that do not match are rejected.
- The tool only provides policy decisions; the host must enforce them through the `before_tool_call` hook. Do not use this tool to get around an operation that was denied.

## rpi-permission-gate

Requests confirmation through the host UI before `bash`, `write`, and `edit` run, and blocks the call when it is denied.

```sh
rpi --permission-gate          # or set RPI_PERMISSION_GATE=1
rpi --permission-gate --bypass # skip for this run only
```

- Off by default, so headless clients that cannot answer a UI prompt do not hang.
- No UI, a failed dialog, or a timeout is treated as a denial (fail closed).
- `rpi-acp` enables it for child sessions by default; `--bypass` takes precedence over `--permission-gate` and the environment variable.
- Only intercepts these three tools; "remember my choice" and project-level allow lists are not supported yet.

## rpi-subagents

Host-managed subagents. `delegate_task` creates an independent in-memory child session inside the current host rather than starting a child process or a Git worktree.

```json
{
  "task": "Review packages/rpi-subagents/README.md against src/lib.rs. Read-only, do not modify files. Report inconsistencies, paths, and suggested fixes; acceptance: every exposed parameter has been checked.",
  "role": "reviewer",
  "maxTurns": 8,
  "timeoutSeconds": 300
}
```

- The child session inherits the parent session's currently effective model/Provider binding, thinking level, prompts and resources, tools, working directory, and approval hooks.
- The child task does not copy the parent conversation history and must be self-contained: objective, context, paths, allowed scope, acceptance checks, and expected report.
- `role` is only a label; it does not select a predefined Agent or permissions.
- Subagents cannot delegate further; `task` is limited to 20,000 UTF-8 bytes by default (`RPI_SUBAGENT_MAX_TASK_BYTES` adjusts it).
- `maxTurns` defaults to 8 (0–32; 0 means unlimited and requires host support); `timeoutSeconds` defaults to 300 (10–1800).
- Progress callbacks carry accumulated text snapshots; the final report includes `kind: "rpi-delegation"`. When you receive `turnLimited`, verify whether the result is complete.
- Child and parent sessions share a workspace; this is not a filesystem sandbox. Parallel tasks must be assigned non-overlapping write scopes.

## rpi-orchestrator

Provides subprocess-oriented delegation and a session-level task graph. Tools: `subagent`, `plan`, `dispatch`.

- `subagent`: starts one `rpi -p` child process and returns bounded output. Parameters: `task` (required, at most 20,000 bytes by default), `role`, `provider`, `model`, `maxTurns` (default 8, 1–32), `timeoutSeconds` (default 300, 10–1800). It does not inherit the parent conversation; it shares the workspace; it is not a sandbox.
- `plan`: maintains the in-session DAG. `set` replaces the graph, `update` modifies nodes/dependencies/resets, `show` displays it. Node fields: `id`, `task`, `deps`, `role`, `provider`, `model`, `maxTurns`, `timeoutSeconds`, `expectFile`, `verify`.
- `dispatch`: runs ready nodes concurrently in the current ready wave; `expectFile` verifies that a file exists, and `verify` runs a focused acceptance command. Work should only be marked complete when these checks pass.

Note: this is an execution DAG, not the design-approval flow of `plan_mode_start` / `plan_mode_complete`. Confirm the approach in planning mode first, then use the orchestrator to schedule the approved work. Shared files are not isolated, so parallel nodes must write to non-overlapping regions.

## rpi-workflow

Create, revise, check, and run reusable project workflows. Each workflow calls ordinary rpi tools in sequence.

```json
{"action":"create","id":"follow-up","template":{"schemaVersion":1,"id":"todo/follow-up","version":1,"definition":{"description":"Add an item to Todo and mark it in progress.","steps":[{"id":"list","tool":"todo","arguments":{"action":"list"}},{"id":"add","tool":"todo","arguments":{"action":"add","text":{"$input":"/text"}}},{"id":"mark","tool":"todo","arguments":{"action":"update","id":{"$step":{"id":"list","pointer":"/nextId"}},"status":"in_progress"}}]}}}
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
{"action":"status","id":"follow-up"}
```

| Action | Effect |
| --- | --- |
| `create` | Create from `definition` or `template`, saved as revision 1 |
| `update` | Save a new revision with optimistic concurrency via `expectedRevision` |
| `list` / `get` | List workflows / read a given revision |
| `check` | Check inputs, reference rules, argument sizes, and active tool names without executing steps |
| `run` | Pin the selected revision and execute, returning status and the structured output of the last step |
| `status` | Read the latest checkpoint for this workflow on the current session branch |

- Definitions are saved in `.rpi/workflows/`; revision files are immutable, and older revisions can still be used with `get`/`check`/`run`.
- Arguments can reference workflow input with `{"$input":"/text"}`, or a previous step's output with `{"$step":{"id":"list","pointer":"/nextId"}}` (JSON Pointer).
- Checkpoints are saved on the session branch: written before each dispatch and after the host confirms the result. When `outcome_unconfirmed` occurs, the next run requires the user to reconcile and provide `acknowledgeRunId`.
- Limits: at most 32 steps; 64 KiB each for the definition, input, and resolved arguments; 256 KiB total for structured results; 30 seconds by default, 120 seconds maximum.
- Requires host support for ToolProgram v1 and filtered session entry writes.

## rpi-background-tasks

Lets long-running commands (dev servers, watchers, large builds, full test suites) keep running after the tool call returns.

```json
{"command":"npm run dev","label":"dev server"}
{"action":"list"}
{"action":"tail","jobId":0,"lines":40}
{"action":"kill","jobId":0}
```

- `background` returns a job ID and pid immediately; `jobs` provides `list`, `tail`, and `kill`.
- Job IDs increase monotonically within the host process starting at 0, but are not guaranteed to be consecutive.
- Jobs belong to the session that started them; forked or cloned sessions cannot see or stop the original jobs.
- The host must provide a session ID, otherwise the call fails immediately. In the terminal, use `/jobs` to open the job inspector.

## Source-only Extensions

### rpi-intercom

Edit, inspect, and merge changes from multiple workers in separate Git worktrees, resume workers, and connect with Mess peers. Not in the distribution catalog; must be built from source.

### rpi-host

A shared Host for explicit configuration: provides a `host` tool for queries, submissions/receipts, and protected lifecycle control. No subprocess fallback; must be built from source.

## Related Reading

- [Remote Mode](/en/rpi/remote): `rpi-server` and `--server` / `--connect`
- [Agent Packages](/en/packages/): `rpi-devflow` combines planning, delegation, and acceptance into a complete development workflow
- [Extension Catalog](/en/extensions/catalog)
