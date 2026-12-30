---
description: "Follow an rpi session through turns, tool calls, retries and cancellation. Learn when to wait for agent_settled in an RPC client."
---

# The rpi runtime lifecycle

> This reference follows native execution in [rpi v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0). Examples and source links target that version. Terminals, RPC clients, and plugins observe different event sets.

**One session can contain many runs, and a run can span several turns.** Suppose you ask rpi to write a file. The model requests `write` on the first turn and explains the result on the second. You can ask a follow-up question in the same session.

```text
Session
├─ Run 1 · Write a file
│  ├─ Turn 1 · Model → write → result
│  └─ Turn 2 · Model → final reply
└─ Run 2 · Ask about the file
   └─ Turn 1 · Model → explanation
```

| Question | Where to look |
| --- | --- |
| Which resources load at startup, and where do tools run? | [Startup and sessions](#startup) |
| Why does one prompt produce multiple start and end events? | [Two-turn trace](#trace) and [event reference](#events) |
| Can a script report success after `response`? | [Output modes and retry trace](#wire) |
| Why is the agent still running after a tool finishes? | [Tools, queues, and the next turn](#tools) |
| When can I report completion, failure, or cancellation? | [Run outcomes and retries](#outcomes) |
| How do I subscribe, block a tool, or clean up an extension? | [Extension lifecycle and event hooks](/en/extensions/lifecycle) |

## Startup and sessions {#startup}

This walkthrough assumes a local rpi session with persistence enabled. Library users can create an `rpi-agent` directly and add `rpi-harness` for sessions, queues, and persistence as needed.

| Stage | What rpi does | What you control |
| --- | --- | --- |
| Select an entry point | Parse arguments and choose interactive, one-shot, or native RPC mode | Use `rpi`, `rpi -p "question"`, or `rpi --mode rpc`. `rpi --connect` enters the [remote client](/en/extensions/guides/remote) early. The agent lifecycle takes place on the server |
| Resolve the environment | Use the working directory, project trust, and configuration to resolve models, credentials, and resources | Choose a provider, model, and tools with `--provider`, `--model`, and `--tools`. See [configuration](/en/rpi/configuration) |
| Open a session | Create a new session or rebuild context from the active branch of an existing one | Use `--continue` for the latest session, `--resume` for the picker, `--session` for a specific session, or `--fork` to branch |
| Prepare execution | Load extensions and combine tools, skills, prompts, and context files | See [resource management](/en/rpi/resources) for project and global selection. `--no-extensions` skips native extension loading |
| Accept work | Wait for terminal input or RPC commands, or process a one-shot prompt | Startup hooks vary by entry point. See [host coverage](/en/extensions/lifecycle#startup) |

These stages describe responsibilities. A shared host can reuse loaded resources and switch sessions within one process. Use `--no-session` for temporary work. The in-memory session cannot be reopened after exit.

## From one prompt to two model responses {#trace}

This trace comes from running the offline tool example directly with `rpi-agent`. The scripted model first calls `write`, then reports the result. Consecutive `message_update` events are grouped.

| Step | What happens | Observed events |
| --- | --- | --- |
| 1 | The agent starts processing input and enters the first turn | `agent_start` → `turn_start` |
| 2 | The user message enters the transcript | `message_start` → `message_end` |
| 3 | The model streams an assistant message containing arguments for `write` | `message_start` → multiple `message_update` events → `message_end` |
| 4 | The agent handles the tool call and receives a result | `tool_execution_start` → `tool_execution_end` |
| 5 | The tool result enters context as a message and the first turn ends | `message_start` → `message_end` → `turn_end` |
| 6 | The second turn uses the result to generate a reply | `turn_start` → `message_start` → multiple `message_update` events → `message_end` |
| 7 | No more tools or queued messages remain, so the loop ends | `turn_end` → `agent_end` |

That gives **one agent loop, two turns, four messages, and one tool call**. The harness can persist a user prompt before entering the loop, so plugins may miss step 2. To read a new prompt, see [`BeforeAgentStart`](/en/extensions/lifecycle#provider).

### Reproduce the trace offline

Run these examples from the [pi-rust v1.4.0 checkout](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) root. Building requires the Rust toolchain and dependencies. The local `FauxProvider` supplies model responses without a model key.

```sh
cargo run --locked -p minimal
cargo run --locked -p tools-example
```

`minimal` produces two messages and checks for `AgentEnd`. `tools-example` writes `out.txt` in a temporary directory, verifies its contents, cleans up, and produces four messages. The examples print summaries. To see individual events, replace the loop that drains the queue in `examples/tools/src/main.rs` with the following code, or run the [complete SDK example](/en/rpi/sdk#agent-events).

```rust
while let Ok(event) = rx.try_recv() {
    println!("{}", event.type_tag());
}
```

## Agent loop events {#events}

`rpi-agent` broadcasts `AgentEvent` values to in-process subscribers. The second column shows the strings returned by `type_tag()`. Native RPC converts fields for its wire format. Extensions receive notifications through a separate [`EventTag` interface](/en/extensions/lifecycle#tags).

| Rust event | Event name | How to use it |
| --- | --- | --- |
| `AgentStart` | `agent_start` | Initialize output and timing for this loop |
| `TurnStart` | `turn_start` | Reset the tool count for the next assistant response |
| `MessageStart` | `message_start` | Check the role to distinguish user, assistant, tool result, and custom messages |
| `MessageUpdate` | `message_update` | Render assistant text, thinking, or tool argument deltas. Rust subscribers also receive a partial message snapshot |
| `MessageEnd` | `message_end` | Reconcile the display against the complete message. The assistant may still request tools |
| `ToolExecutionStart` | `tool_execution_start` | Track the call ID, name, and arguments. Validation or approval may still reject the call |
| `ToolExecutionUpdate` | `tool_execution_update` | Render optional partial results. Short tools may produce none |
| `ToolExecutionEnd` | `tool_execution_end` | Match the final result by `tool_call_id` and inspect `is_error` |
| `TurnEnd` | `turn_end` | Read the assistant message, tool results in source order, and queue depth in `pending_messages` |
| `RetryScheduled` | `retry_scheduled` | Inspect `attempt`, `max_retries`, `delay_ms`, and the error |
| `AgentEnd` | `agent_end` | Read the messages produced by this loop. With the harness, also inspect the outer run outcome |

Call `agent.subscribe()` before submitting a prompt. Consume events concurrently for long runs. The broadcast buffer is finite. `Lagged` means you missed events and should refresh state. Session history stores messages and session records, so it cannot reproduce every streaming update.

## Output modes and completion signals {#wire}

The same prompt has different completion signals across interfaces. This table covers native `v1.4.0` entry points. Identify the event stream your client consumes first.

| Entry point | What you receive | How to check completion |
| --- | --- | --- |
| `rpi -p "question"` | Primarily a final reply for simple scripts | Wait for process exit and check the exit code and error output |
| `rpi --mode json -p "question"` | One JSON object per line, including `run_start`, model events, and tool events | Correlate `lane`, `runId`, `outcome`, and `leafId` on `run_end` and read the final `result`. Suspension omits `run_end`, so check `result.outcome` and process status too |
| `rpi --mode rpc` | `ready`, command `response`, session events, and agent events | For a `prompt` that starts execution, check admission first, then wait for its `agent_settled`. Inspect `outcome`, `error`, and `aborted`. Read `finalText`, `pendingResume`, and `reclaimed` as needed |
| `rpi-server` | Outer JSON-RPC requests and `method: "event"` notifications | Subscribe first. Route by `params.subscriptionId` and handle `params.event` as native RPC. See [the remote protocol](/en/extensions/packages/rpi-server#events) |
| Native extension | Notifications including `AgentEnd` and `AgentSettled` | `AgentSettled` comes from the main lane's `RunEndEvent` and carries no payload. The RPC `outcome` field is unavailable on this notification |

### Trace one RPC prompt

With a configured model, run `rpi --mode rpc`, wait for `ready`, and write one line to standard input. This example consumes model quota.

```json
{"id":"demo-1","type":"prompt","message":"Reply with OK."}
```

1. On `type: "response"` with `id: "demo-1"`, inspect `success`. Handle rejection immediately. `accepted: true` confirms admission only. If the response says `disposition: "queued"`, keep `entryId` and `queue`. Multiple queued messages may share an execution.
2. For this directly started execution, match `agent_settled` by `requestId: "demo-1"`. `executionId` identifies an execution and `runId` the underlying run. Both can be null. An outcome of `suspended` still requires deferred handling. Queries such as `get_state` need only their command response.
3. When finished, send `{"id":"exit","type":"stop"}` to exit. Sending `stop` immediately after `prompt` can interrupt the task.

### Observed retry sequence

A local OpenAI-compatible test server returned HTTP 503 with `overloaded` on its first request and a normal response on the second. The test used `maxRetries` of `1` and `baseDelayMs` of `10`. This is the observed `--mode json -p` sequence with message and turn events omitted.

```text
run_start
  agent_start → agent_end
  retry_scheduled
  agent_start → agent_end
run_end (completed)
result (completed)
```

This one run produced two `agent_end` events. The same test in RPC mode emitted one `agent_settled`, and the observer extension received one `AgentSettled`. Counting completions at `agent_end` would double-count the task. Separate receivers consume these streams, so correlate by identifiers and state across streams. See the [native output implementation](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/modes.rs).

## Tools, queues, and the next turn {#tools}

1. The model generates a tool call. rpi resolves the tool, prepares and validates its arguments, then runs applicable [tool approval hooks](/en/extensions/lifecycle#tools). If output hits the length limit, truncated calls receive error results without running the tools.
2. A tool can report progress. Its final result enters context as a separate message. Parallel tools may emit `ToolExecutionEnd` in completion order while result messages follow the original call order. Match by call ID to avoid assigning results to the wrong tool.
3. After a tool returns, the model usually reads the result and decides what to do next. It can correct arguments or explain a failure after a tool error. Check the outer outcome to determine whether the run succeeded.

### Messages arriving during a run {#queues}

`SendMessageOptions` in `rpi-harness` uses `deliverAs` to select delivery timing. The table uses JSON field values. Terminal bindings and RPC commands have their own parameter names.

| Delivery | When the model sees the message | Example |
| --- | --- | --- |
| `steer` | Before the next model call that can accept steering. An active tool continues running | Add “only check production” while the agent searches for configuration |
| `followUp` | After the current tools and steering messages drain | Ask for an explanation once the configuration is written |
| `nextTurn` | Wait for a new explicit prompt. Takes precedence over `triggerTurn` | Attach reference material for the next question |

`deliverAs` defaults to `steer`. Omitting `triggerTurn` appends context while idle and uses the chosen delivery mode while running. Explicit `false` never triggers a new model turn. `TurnEnd.pending_messages` counts messages still in the steering and follow-up queues at that instant. An empty queue alone cannot establish completion.

## Run outcomes, retries, and cancellation {#outcomes}

`rpi-harness` organizes execution into lanes within a session. The main lane is called `main`. `RunStartEvent` carries `lane` and `run_id`. A run can span retries, so use both fields to correlate start and end.

| Outcome | Meaning | Caller action |
| --- | --- | --- |
| `Completed` | The run finished normally | Display the result and verify the requested deliverables |
| `Aborted` | The user or host cancelled the run | Stop waiting and check files or requests already sent. Cancellation does not undo side effects |
| `Failed` | The run ended with an error | Inspect errors and retries, then check side effects before resubmitting |
| `Suspended` | The run is open, waiting on a deferred provider response | Keep the returned `deferred` handle and continue with `resume`. Avoid submitting the original prompt again |

The first three outcomes emit `RunEndEvent` with `lane`, `run_id`, `outcome`, and the current branch's `leaf_id`. Suspension emits no `RunEndEvent`. The harness can schedule backoff and another attempt after a retryable error. An attempt's `AgentEnd` can precede the final run outcome. rpi translates `RunEndEvent` on `main` into the extension notification `AgentSettled`, which carries no success or failure details.

### Distinguish submission errors, suspension, and completion {#settlement}

Handle the outer `HarnessResult` from `prompt_text(...).await` first. An outer `Err` indicates a submission or execution-path error such as a busy lane or a failed write. There is no `RunResult` to inspect in that case. An outer `Ok` returns `run_id` and `HarnessRunOutcome`. Check the outcome separately.

| Harness event | Fields | What it establishes |
| --- | --- | --- |
| `run_start` | `lane`, `run_id` | Run startup has begun. This notification precedes the `operation_started` write, so it cannot prove persistence |
| `compaction_progress` | `lane`, `manual`, `active` | `manual` marks explicit compaction. A transition of `active` to false only ends the phase. Check the result or committed entry for success |
| `run_end` | `lane`, `run_id`, `outcome`, `leaf_id` | Normal terminal processing has committed `operation_finished`. The lane remains occupied during the callback. Submit the next run after the current operation returns |

- **Read the result.** `get_result(&run_id)` retrieves a terminal result from session records. `Ok(None)` only means that no terminal result is available. It cannot establish that an ID is still active. `Failed` may lack both `final_entry_id` and `final_message`. Preserve the structured error.
- **Request cancellation.** `request_abort(&run_id)` returning `true` confirms delivery to the matching active run. Wait for the outcome to confirm `Aborted`. Use `inspect_execution(&tool_call_id)` to look up a tool call and any saved result.
- **Resume a suspension.** Pass the latest `deferred.id` or current suspended message entry ID to `resume`. If it suspends again, retain the replacement handle. When a poll returns pending tool calls, the harness may continue under a new run ID. Use the actual `run_id` returned.

See [Harness subscriptions and result lookup](/en/rpi/sdk#harness-events) and [model retry settings](/en/rpi/configuration#retry).

## Compaction, recovery, and shutdown {#session}

- **Compaction.** The harness can check the context budget after saving a new prompt and before calling the model. It can also check after tool results arrive. Use `/compact` to request a summary early. Compaction retains a summary and recent messages while keeping original history in the session tree. See [compaction settings](/en/rpi/configuration#context-compaction).
- **Recovery and branching.** `rpi --continue` continues the latest session, `rpi --resume` opens the picker, and `rpi --fork` creates a session from a selected source. After an interruption, rely on committed records. Check files, jobs, and remote state before resuming because a tool may already have produced side effects.
- **Exit.** An interactive session can accept new input after a run ends. At session shutdown the host tells extensions to release session resources. Extension reload, session closure, and library unloading have separate cleanup points. See [registration and unloading](/en/extensions/lifecycle#unload).

### What `resume 1 of 3` means {#recovery}

When reopening a session, the harness checks unfinished operations on `main` and repairs records. An interruption during retry backoff, a prompt with no output yet, or a branch still awaiting a response to tool results or queued messages can leave a pending continuation. The built-in interactive terminal tries it at startup when there is no initial prompt and a continuation is pending. Native RPC clients can send `resume_pending`.

`Continuing the run that was interrupted (resume 1 of 3).` marks the first continuation in one interruption chain. `resumedFrom` identifies the chain origin and `resumeAttempt` records the count. The limit is three continuations per chain. A continuation can consume model quota and execute tools. A final check refuses direct continuation if the branch ends in an assistant message. `--resume` selects a previous session, `resume_pending` continues interrupted work, and `resume` polls a suspended request.

### Did the tool run before the crash? {#replay}

The persistence path commits the assistant message containing tool calls before recording `tool_started`, allowing recovery to identify a particular call. A process can stop after an external operation takes effect but before the result is recorded. A start record alone cannot prove that a file changed or a request arrived.

| Evidence on recovery | Recovery policy |
| --- | --- |
| A matching result was persisted | Use the committed result and avoid a duplicate invocation |
| No result and both the original record and current tool declare `ToolReplay::Safe` | Replay is possible only if the tool is available and the recovery path permits it. Reopening an existing session with a pre-call approval hook does not bypass approval to rerun tools |
| No result and either side declares `Never`, the tool is unavailable, or safety was never declared | The default is `Never`. Recovery marks the outcome unknown. Check file changes, remote job IDs, or receipts before deciding whether to retry manually |

[Recovery tests](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/tests/harness_run_e2e.rs) cover interrupted streams, crashes during backoff, repeated reopening, and tool replay. [Deferred settlement tests](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/tests/deferred_settlement.rs) cover repeated polling and terminal notifications.

## Source references

[Agent loop](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/agent_loop.rs) · [AgentEvent definitions](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/events.rs) · [Run outcomes and events](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/events.rs) · [Sessions and recovery](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/agent_harness.rs) · [Remote event handling](/en/extensions/packages/rpi-server#events)
