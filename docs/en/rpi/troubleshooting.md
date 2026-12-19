# Troubleshooting

## Model Not Found or API Errors

1. Run `rpi auth check` to confirm the credential source.
2. Check that `models.json`, environment variables, and `baseUrl` are correct.
3. Use `--provider` and the full `provider/model` to rule out same-name model ambiguity.
4. API errors retain the diagnostic text returned by the provider; check the endpoint, authentication headers, model ID, and protocol (`anthropic-messages` / `openai-completions`) in order.
5. For gateway compatibility issues, see the `compat` fields: `thinkingFormat`, `requiresReasoningContent`, `supportsReasoningEffort`, `requiresThinkingAsText`.

```sh
rpi auth check --provider gateway --json
rpi --model gateway/your-model-id -p "ping"
```

## Streaming Responses Stall or Time Out

- Increase or disable the idle timeout:

```sh
rpi --timeout 600 --stream-idle-timeout 0 -p "reproduce the issue"
```

- Or set `"streamIdleTimeout": 300` in `settings.json` (0 disables it).
- `--timeout` limits the total duration of the entire request, while `--stream-idle-timeout` limits only the byte interval after a response starts.

## Extension Fails to Load

- Confirm the Rust plugin is a `cdylib` and matches the current platform and architecture.
- Temporarily point to a local build directory with `--extensions-dir target/debug`.
- Keep the full error output from the host, and check whether the extension's declared SDK ABI and host capabilities are supported.
- Prebuilt installation fails immediately when the manifest is missing, the platform is missing, or verification fails, and does not fall back to building from source; use `rpi install NAME --build` explicitly when you need source builds.

```sh
rpi --extensions-dir target/debug -p 'echo "hi"'
rpi install my-extension --path ../my-rpi-extension --force
```

## Extension Event Handlers Not Firing or Startup Aborted

```sh
export RPI_EVENT_LOG=1
rpi
rpi events tail
```

- Logs are written to `~/.rpi/logs/events.jsonl` by default and can be overridden with `RPI_EVENT_LOG_PATH`.
- Check whether each handler invocation's `result` is `Continue`, `Error`, `Abort`, `Panic`, or `Timeout`.
- If an extension returns a veto (`EVENT_HANDLER_ABORT`) during the `BeforeTuiStart` phase, the CLI aborts startup with exit code `3` and prints the reason.

## Resources Do Not Appear on the Welcome Page

- Confirm the files are in the project `.rpi/` (or the compatible `.pi/`) or the global `~/.rpi/agent/`.
- Same-name resources conflict: check whether the project `.rpi` overrides global resources.
- Use `rpi --debug-system-prompt` to view the final system prompt, skills, and resource counts.
- Use `/context` in the interactive interface to view the resource list actually loaded.
- If global resources are installed but not selected, check whether `--package-only` / `--project-only` or exact resource mode is in use.

## Skill or Resource Updates Do Not Take Effect

- Resource changes only affect subsequent launches and do not modify running sessions.
- Run `/reload` in the interactive interface to refresh skills, prompts, and themes; in normal mode, the current skill files are read on every invocation.
- If a host holds the same data directory, exit WorkrPi or the headless node first, then run `rpi install` or `rpi package update`.
- If a transaction is incomplete, run:

```sh
rpi package recover --scope project
rpi package recover --scope global
```

## Cannot Connect in Remote Mode

- Confirm the server is running: `rpi --server --port <port>`, and note the token printed at startup.
- The client token matches the server: `--token` or `RPI_SERVER_TOKEN`.
- By default it only listens on `127.0.0.1`; cross-machine access requires an explicit `--bind` and allowing it through the firewall.
- The client should be a real terminal (TTY); `--connect` fails in non-interactive environments.
- In remote mode, `/tree`, `/fork`, `/switch`, `/export`, `/name`, and `/reload` are unavailable; this is expected behavior.

## Session Restore and Fork Issues

- `--session <id|path>` only accepts files inside the configured session directory; `--fork` can read files outside the directory.
- Lookup by name prefers an exact session ID match; prefixes must be unique, otherwise pass the exact path.
- `--mini` uses an in-memory session and does not save the session, so it cannot be restored, exported, or forked.
- Session directory precedence: `--session-dir` → `sessionDir` in `settings.json` → `RPI_CODING_AGENT_SESSION_DIR` → `<cwd>/.rpi/sessions`.

## Diagnostic Switches

Enable these only temporarily while troubleshooting:

```sh
RPI_AGENT_DIAGNOSTICS=1 RPI_FRAME_DIAGNOSTICS=1 \
  rpi -p "reproduce the issue" 2>rpi-diagnostics.log
```

| Variable | Output |
| --- | --- |
| `RPI_AGENT_DIAGNOSTICS` | Context, request, tool, and session append latency |
| `RPI_FRAME_DIAGNOSTICS` | Persistent frame batching, flush barriers, and write failures |
| `RPI_EVENT_LOG` | Extension event handling log |

Diagnostics do not change the JSONL format and are not uploaded to remote services.

## Version and Documentation

- Check the current version: `rpi --version`.
- Upgrade the CLI: `rpi update`; when installed via Homebrew, use `brew upgrade rpi`.
- When the online documentation differs from the installed version, treat the Git tag for that version and the in-repository documentation as authoritative.
