# Extension lifecycle and event hooks

> This reference targets [rpi v1.4.0 and its matching SDK](https://github.com/bigfish1913/pi-rust/tree/v1.4.0). Event identifiers, callback signatures, and optional host features refer to that version.

For a walkthrough of why a model might run twice, see [the rpi runtime lifecycle](/en/rpi/lifecycle). This page covers when native extensions receive events, how to read payloads, which callbacks can affect host behavior, and when to release resources.

| Goal | Entry point |
| --- | --- |
| Check prerequisites and prevent startup if they are missing | `BeforeTuiStart` with `EVENT_HANDLER_ABORT` |
| Start and stop a service per session | `SessionStart` and `SessionShutdown`, as in [rpi-server](/en/extensions/packages/rpi-server) |
| Count model requests or inspect a new prompt | `BeforeProviderRequest`, `AfterProviderResponse`, `BeforeAgentStart` |
| Approve a single tool call | `ToolCall`, covered under [tool approval](#tools) |
| Count turns and clear a busy indicator | Count `TurnEndPayload` events and use `AgentSettled` to confirm termination on the main lane |
| Reclaim workers and registration state after reload | `begin` and `finish` via `register_plugin_lifecycle` |

## Loading, registration, and session startup {#startup}

1. The host discovers dynamic libraries from its resource configuration, checks the application binary interface (ABI), and calls `rpi_plugin_register`. Define the entry point with `export_plugin!`. Check optional `PluginApi` fields and every registration result. Return an error if a required capability is missing.
2. Subscribe with `register_event_handler` during registration. Use `register_resources_discover` to return skill, prompt, and theme paths. The host merges those results during startup or reload.
3. The built-in interactive terminal calls `BeforeTuiStart` before initialization and `SessionStart` when the UI and key handler are ready. A session can host multiple runs. Normal closure triggers `SessionShutdown`.

| Entry point | Lifecycle coverage |
| --- | --- |
| `rpi --native-tui` | The built-in interactive path follows the three stages above. A startup veto skips normal session entry. Ensure you can still release allocated resources |
| `rpi --mode rpc`, `rpi --server` | The native headless path also invokes `BeforeTuiStart` and `SessionStart`. The former does not imply a visible terminal. `rpi-server` opens its listener on the latter |
| `rpi --console` | Runs interactive startup checks and exit cleanup. Avoid depending on the `SessionStart` emitted when the built-in TUI becomes ready |
| `rpi --connect` | The client skips local extension loading. Load the extension on the server running the agent to observe tool and model events |
| `rpi -p`, `rpi --mode json -p` | Native batch paths execute prompts directly and skip the three interactive startup and shutdown hooks above. The former prints a final reply and the latter streams JSON events |
| Standalone frontends, shared hosts, or embedded programs | Check what the host dispatches. A direct `rpi-agent` integration can consume `AgentEvent` without loading native extensions |

## All 38 SDK event tags {#tags}

`EventTag` defines the tags an extension can recognize. The table groups them by use case. Numeric order does not determine delivery order. Actual coverage depends on the host, version, and mode.

| Scope | Event tags | Handling guidance |
| --- | --- | --- |
| Startup and sessions | `BeforeTuiStart`, `SessionStart`, `SessionShutdown` | Empty notifications for startup checks, initialization, and cleanup |
| Session changes | `SessionBeforeSwitch`, `SessionBeforeFork` | Sent before creating, importing, switching, or forking. The operation may still be cancelled |
| Session tree | `SessionBeforeTree`, `SessionTree` | Before navigation and after a successful branch change. Refresh branch caches on the latter |
| Compaction | `SessionBeforeCompact`, `SessionCompact` | Before compaction and after committing a compaction entry. Failed or uncommitted operations omit the success notification |
| New prompts and models | `BeforeAgentStart`, `BeforeProviderRequest`, `BeforeProviderHeaders`, `AfterProviderResponse` | Read available JSON with `data_text()`. Select only necessary fields and redact sensitive data |
| Agent loops and runs | `AgentStart`, `AgentEnd`, `AgentSettled` | The first two cover one loop. The last comes from main-lane run termination. All three have empty payloads |
| Turns | `TurnStart`, `TurnEnd`, `TurnEndPayload` | Subscribe to `TurnEndPayload` separately for statistics. Avoid double counting |
| Messages | `MessageStart`, `MessageUpdate`, `MessageEnd` | Use `message_text()`. Updates carry model stream events. Accumulate deltas on the client |
| Tool calls | `ToolExecutionStart`, `ToolCall`, `ToolExecutionUpdate`, `ToolExecutionEnd` | Use `tool_call()` for the first three and `tool_result()` for the last. Correlate by call ID |
| Interaction | `Input`, `EditorChange`, `UiPromptStart`, `UiPromptEnd`, `ModelSelect` | Key routing, editor changes, opening and closing dialogs, and model selection. `EditorChange` includes only `chars` and `empty`, keeping draft text private |
| Host-dependent support | `ProjectTrust`, `ResourcesDiscover`, `SessionInfoChanged`, `Context`, `ThinkingLevelSelect`, `ToolResult`, `UserBash` | The SDK declares these tags. Standard paths do not guarantee delivery of each one. Use dedicated registration APIs for resource discovery and result transforms |

Session tree notifications on the current native paths carry no business data. Interactive and corresponding RPC operations have before and after notifications for tree navigation and compaction. Startup with `--fork` and extension runtime actions for switching, forking, or navigating may follow other paths. Query `GetSessionBranch` when available to retrieve the current branch.

### New prompts, model requests, and turn payloads {#provider}

On the model request path, the host identifies a new user prompt and emits `BeforeAgentStart` before the first `BeforeProviderRequest` for that prompt. Tool turns can trigger multiple requests for the same prompt. The name `BeforeAgentStart` does not guarantee delivery before the underlying loop's `AgentStart`.

- `BeforeAgentStart` can include `prompt`, `imageCount`, `systemPrompt`, `sessionId`, and `host`. To change the system prompt for this run, use the return channel of `register_before_agent_start`.
- `BeforeProviderRequest` and `BeforeProviderHeaders` may contain credentials, headers, and complete messages. Log only necessary fields such as model name, timing, and counts. `AfterProviderResponse` carries the final assistant message.
- Callbacks borrow `StablePluginEvent`. Use the SDK's `EventView` to select fields by tag and copy data you need before returning. Never free host strings or assume that an empty payload parses as JSON.

`TurnEnd` carries no payload. Hosts supporting `TurnEndPayload` send a separate event shaped like the following example. Older hosts may send only the former.

```json
{"outcome":"stop","stopReason":"toolUse","toolResultCount":1,"pendingMessages":0}
```

This turn produced one tool result with zero queued messages. The model may still continue. When `outcome` is `stop`, `stopReason` can be `stop`, `toolUse`, or `length`. The other outcomes are `aborted` and `error`. For the final run outcome, see [run states](/en/rpi/lifecycle#outcomes). `RetryScheduled` is a core `AgentEvent` with no corresponding extension tag.

## Callback results and wait limits {#veto}

| Dispatch path | Result | Wait per handler |
| --- | --- | --- |
| `BeforeTuiStart` | The first `EVENT_HANDLER_ABORT` stops dispatch for this stage. Native startup exits with code `3` | 5 seconds |
| `SessionStart` and session tree lifecycle notifications | A veto is advisory. The host continues the operation | 10 seconds on the asynchronous lifecycle path |
| `SessionShutdown` | A veto cannot prevent closure | 15 seconds on the asynchronous lifecycle path |
| `ToolCall` approval | Only `EVENT_HANDLER_CONTINUE` allows execution. Vetoes, errors, or timeouts block the call | 600 seconds to allow for a human decision |
| `Input` key routing | `EVENT_HANDLER_CLAIMED` consumes the key. `EVENT_HANDLER_CONTINUE` passes it on | Return promptly |
| Ordinary observation such as message events | `EVENT_HANDLER_ERROR` records an error. `EVENT_HANDLER_ABORT` cannot cancel a run here | The asynchronous lifecycle budgets above do not apply |

After a lifecycle timeout, the host may continue while a blocking worker still runs. Set deadlines on network and file operations. Do not let a panic cross the ABI boundary.

## Tool approval and invocation {#tools}

`ToolExecutionStart` means the host began processing a call. Validation or `ToolCall` approval can still block execution. Use the approval path to control side effects such as file writes. Use `register_tool_result` to change the result the model will see. To display the final result, subscribe to `ToolExecutionEnd` and inspect `is_error`.

| Tool path | Lifetime of a valid invocation handle |
| --- | --- |
| Success or failure | `execute` returns a handle. The host calls non-blocking `poll` repeatedly and calls `destroy` once after a final result or error |
| Cancellation | When the host observes cancellation, it calls `cancel` and then `destroy`. Workers must stop promptly and avoid accessing freed state |
| Approval denied | The tool body does not run. An error `ToolExecutionEnd` may still arrive |

`poll` returns a `StepResult`. `Pending` can carry progress and schedules further polling. `Done` carries the final result and `Err` an error string. If cancellation is observed when a poll returns, the driver can still cancel even after a successful poll. `destroy` must safely release the handle.

When both extension and host approval are active, the extension's `ToolCall` check runs first. Only permitted calls reach the host gate. Result transforms must also handle errors. Avoid logging raw arguments or results containing secrets, file contents, or user data. See the [tool adapter](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/tool.rs).

Keep per-call state on the invocation handle. Tools may overlap, so synchronize access to shared registration resources. See [tool context and parameters](/en/extensions/authoring#tool-lifecycle).

## Try an observer extension {#example}

With Rust 1.88 or later, run `cargo new --lib --edition 2021 lifecycle-observer` in the parent of your [v1.4.0 checkout](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) named `pi-rust`. Enter the generated project. Keep `[package]` in `Cargo.toml` and replace the original `[dependencies]` section with the following lines.

```toml
[lib]
crate-type = ["cdylib"]

[dependencies]
rpi-plugin-sdk = { path = "../pi-rust/crates/rpi-plugin-sdk" }
```

Replace `src/lib.rs` with the following code. The handler simply returns continue and lets the host record invocations. This keeps prompts and credentials out of the handler log and avoids writing debug text to RPC stdout.

<<< @/snippets/lifecycle-observer.rs

Use Bash on a machine with a configured model. The `stop` command closes the native RPC loop without sending a model request. With Cargo's default output directory, the library suffix is `.dylib` on macOS and `.so` on Linux. On Windows the file is `lifecycle_observer.dll`.

```bash
cargo build
plugin=target/debug/liblifecycle_observer.dylib
if [ "$(uname -s)" = Linux ]; then plugin=target/debug/liblifecycle_observer.so; fi
export RPI_EVENT_LOG=1
export RPI_EVENT_LOG_PATH="$PWD/events.jsonl"
printf '%s\n' '{"id":"exit","type":"stop"}' | rpi --local-only --extension "$plugin" --mode rpc
rpi events path
rpi events tail
```

Check the most recent run. Expect `BeforeTuiStart`, `SessionStart`, and `SessionShutdown` in that order, with `result` set to `Continue`. There is no `AgentStart` because no prompt was submitted. Stop following the log with `Ctrl+C`. To observe turns, run `rpi --local-only --extension "$plugin" --native-tui` with the same extension, submit a question, then exit.

The journal records handler invocations for registered events on the relevant dispatch paths. Check `plugin`, `event`, `result`, and `duration_ms` first. Then check for load failures, platform restrictions, timeouts, or a mode that skips dispatch. Run `unset RPI_EVENT_LOG RPI_EVENT_LOG_PATH` after testing to restore the defaults.

### Interpret the event journal {#diagnosis}

An example record from the observer, with the timestamp omitted and duration shown for illustration, looks like this.

```json
{"event":"SessionStart","plugin":"liblifecycle_observer","result":"Continue","duration_ms":0}
```

`duration_ms` measures the handler invocation. It excludes the model's subsequent generation time. `Continue` indicates that the handler returned normally. Check the actual service or tool result separately.

| Symptom | Diagnosis and next check |
| --- | --- |
| `TurnEnd` is missing but `TurnEndPayload` appears | The example subscribes only to the payload tag. These are separate subscriptions |
| `BeforeAgentStart` appears once across several provider calls | The model bridge identifies a new user prompt by timestamp. Count requests with `BeforeProviderRequest` and turns with `TurnEndPayload` |
| `AgentEnd` repeats before one `AgentSettled` | Check the [retry trace](/en/rpi/lifecycle#wire) and run ID before reporting a duplicate completion |
| The model produced a tool call but no file changed | Check argument validation, approval results, the `is_error` flag, and the final result. A start event alone does not establish execution |
| A `Timeout` is followed by background activity | A timed-out blocking callback may outlive the wait. Add cancellation checks and a deadline to the worker |
| Events disappear after a reload | Check registration results for the new instance, platform filters, and the active host. An old registration may already be closing |

## Registration and unloading {#unload}

Session closure, `/new`, `/reload`, changes detected by `rpi dev`, and an entry point returning an error after partial registration can all trigger cleanup. Use `SessionShutdown` for session work. For libraries with active workers or callbacks, check for the optional ABI v4 slot `register_plugin_lifecycle`.

1. **Register.** Pass extension-owned context to `register_plugin_lifecycle`. Start workers only after successful installation. Reclaim context on failure. The host owns `api.user_data`.
2. **`begin`.** Refuse new work and tell current tasks to exit. Make this idempotent and non-blocking. Avoid joining threads or calling back into the host.
3. **`finish`.** After tools, dispatchers, and active calls release their keepalive references, the host invokes this hook on a cleanup thread. Join workers, free the context, and return `0`. If safe shutdown cannot be confirmed, retain any context still in use and return a nonzero value. The host retains the library and its host callback context until process exit.

In a shared host, cleanup of an old registration can overlap a new registration. Release only resources owned by this registration. The library can remain loaded after the last session closes.

[Event definitions](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/lib.rs) · [Translation and dispatch](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/translate.rs) · [Model hooks](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/provider_hooks.rs) · [Session and settlement](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/session.rs) · [Cleanup contract](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/docs/extensions/lifecycle.md)
