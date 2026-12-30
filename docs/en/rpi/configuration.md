---
title: "Configure rpi Models, Credentials and Projects"
description: "Find rpi configuration files, set provider credentials, add custom model endpoints and check which project, global and environment settings apply."
---

# Configuration and Models

## Configuration File Locations

The default configuration directory for rpi is `~/.rpi/agent/` (`%USERPROFILE%\.rpi\agent\` on Windows). Set `RPI_CODING_AGENT_DIR` to use a different absolute path.

| File | Purpose |
| --- | --- |
| `models.json` | Custom providers, models, pricing, and compatibility parameters |
| `auth.json` | Credential records written by `rpi auth login` |
| `settings.json` | Global settings: tools, compaction, theme, session directory, keybindings, and more |
| `SYSTEM.md`, `APPEND_SYSTEM.md` | System prompt and appended prompt |
| `skills/`, `prompts/`, `themes/`, `extensions/` | Global resource directories |
| `packages.json` and `packages/NAME/` | Installed Agent Packages and resource snapshots |

Project-level configuration lives in `<project>/.rpi/`: `settings.json`, `SYSTEM.md`, `APPEND_SYSTEM.md`, `skills/`, `prompts/`, `themes/`, `extensions/`, `sessions/`, and `packages/`. Project resources take precedence over global ones when they share a name.

## Models and Credentials

### Credential Precedence

When multiple sources are present:

1. `--api-key`
2. `~/.rpi/agent/auth.json` (written by `rpi auth login`)
3. The `apiKey` of the matching provider in `models.json`
4. Environment variables

Common environment variables:

| Provider | Variable |
| --- | --- |
| Anthropic | `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN` |
| OpenAI-compatible | `OPENAI_API_KEY` |
| Anthropic-compatible gateway | `ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` |

`rpi auth check` only validates configuration and does not make network requests:

```sh
rpi auth check
rpi auth check --provider gateway --json
rpi auth login
rpi auth logout
```

### Custom Providers

Define providers in `models.json`:

```jsonc
{
  "providers": {
    "gateway": {
      "api": "anthropic-messages",
      "baseUrl": "https://gateway.example.com",
      "apiKey": "sk-gateway-secret",
      "models": [
        { "id": "custom-claude", "name": "Custom Claude" }
      ]
    },
    "openai-gateway": {
      "api": "openai-completions",
      "baseUrl": "https://api.example.com/v1",
      "apiKey": "$OPENAI_GATEWAY_KEY",
      "models": [
        { "id": "custom-model", "name": "Custom Model" }
      ]
    }
  }
}
```

- `api` specifies the protocol, for example `anthropic-messages` or `openai-completions` (and `openai-responses`).
- `apiKey` can be a literal value or use the `$ENV` form.
- A model entry can configure a name, reasoning capability, input types, context window, maximum output, and pricing.
- Restart rpi after modifying `models.json`.

### Model Pricing and Tiered Pricing

`cost` is expressed in **USD per million tokens**:

```json
{
  "id": "custom-model",
  "cost": {
    "input": 2,
    "output": 8,
    "cacheRead": 0.2,
    "cacheWrite": 2.5
  }
}
```

`cost.tiers` defines tiered pricing. Each entry contains the same four price fields plus an `inputTokensAbove` threshold; when the combined input and cache token count exceeds a threshold, the price for the highest exceeded threshold applies. Custom models without a `cost` configuration are priced at zero.

### Selecting a Model

```sh
rpi --model gateway/custom-claude -p "hello"
rpi --model openai-gateway/custom-model -p "hello"
rpi --provider gateway --model custom-claude -p "hello"
rpi --list-models
```

When `--model` is not passed, rpi prefers models that are already authenticated: if standard Anthropic credentials exist, it uses the built-in default model; if only a custom gateway is authenticated, it selects the first available model from that gateway.

Thinking level is set with `--thinking <level>` or toggled in the TUI; it supports the standard levels (`off` through `max`) as well as native levels declared by the model.

### openai-completions Compatibility Options

Set these in the `compat` object of a model entry:

```json
{
  "id": "custom-model",
  "compat": {
    "thinkingFormat": "deepseek",
    "requiresReasoningContent": true,
    "supportsReasoningEffort": false,
    "requiresThinkingAsText": false
  }
}
```

| Field | Purpose |
| --- | --- |
| `thinkingFormat` | `"openai"` (default) or `"deepseek"` (additionally sends `thinking: {"type":"enabled"|"disabled"}`) |
| `requiresReasoningContent` | Replays assistant reasoning into `reasoning_content` (including the empty string). The alias `requiresReasoningContentOnAssistantMessages` still works, but the rpi spelling takes precedence |
| `supportsReasoningEffort` | When set to `false`, `reasoning_effort` is not sent |
| `requiresThinkingAsText` | Places thinking in regular text content |

Unknown fields or invalid values produce warnings; an invalid `compat` object is ignored.

## The `settings.json` Settings File

`settings.json` accepts standard JSON. Common fields:

| Field | Description |
| --- | --- |
| `defaultTools` / `default_tools` | Tools enabled by default when `--tools` is not specified |
| `compaction` | Context compaction configuration, see below |
| `streamIdleTimeout` | Maximum seconds to wait between streaming response bytes; defaults to 300, 0 disables |
| `sessionDir` | Session directory; takes precedence over the environment variable |
| `skillDirs`, `promptDirs`, `extensionDirs` | Additional resource directories (relative paths are resolved against the project root or the agent directory) |
| `theme` | Default theme name or theme file path |
| `keybindings` | Custom keybindings, for example `"tui.altScreen.bottom": "ctrl+end"` |
| `quietStartup` | When set to `true`, hides the startup resource inventory |
| `collapseChangelog` | When set to `true`, shows a brief update notice |
| `enableSkillCommands` | When set to `false`, hides `/skill:` completions |
| `lastRpiChangelogVersion` | Last read changelog version, maintained by rpi |

### Context Compaction

Context compaction is managed by `rpi-harness`: older messages are summarized, recent messages keep their original text, and the raw history is still preserved in the session tree.

```json
{
  "compaction": {
    "enabled": true,
    "reserveTokens": 16384,
    "keepRecentTokens": 20000,
    "modelOverrides": {
      "anthropic/claude-opus-4-6": {
        "reserveTokens": 40000,
        "keepRecentTokens": 60000
      },
      "openai/gpt-5-mini": {
        "reserveTokens": 8000
      }
    }
  }
}
```

| Option | Default | Purpose |
| --- | --- | --- |
| `enabled` | `true` | Whether automatic threshold checks are enabled |
| `reserveTokens` | `16384` | Headroom before the context window limit at which compaction triggers (at least 2) |
| `keepRecentTokens` | `20000` | Approximate budget for recent messages kept when splitting (may be 0) |

- Trigger condition: `context_tokens > context_window - reserve_tokens` (equality does not trigger).
- Keys in `modelOverrides` exactly match `provider/modelId`; omitted or invalid fields fall back to the base values.
- Automatic compaction is checked before a run starts and after tool results return; manual compaction can be triggered from the interface or via `compact_core` and accepts additional summarization instructions.
- Summary generation uses the current model and a separate system prompt, with no tools. The summary includes goals, constraints, progress, key decisions, next steps, critical context, and lists of files that were read or modified.
- Compacted context = latest summary + retained tail verbatim + new messages added after compaction.
- When summarization fails: a failure before the run ends the run; a failure during the run keeps the original context and continues.
- No automatic checks are performed when the model window is 0.

## Prompts and Context Files

- System prompt files: `SYSTEM.md`, `APPEND_SYSTEM.md` (project takes precedence over global).
- Project context files: `AGENTS.md`, `CLAUDE.md`.
- Use `--system-prompt <text or file>` to replace the default system prompt, and `--append-system-prompt <text>` to append one (repeatable).
- `--debug-system-prompt` prints each section of the resolved system prompt to stderr, so you can confirm what actually loaded.
- `--no-context-files`, `--no-skills`, and `--no-prompt-templates` skip the corresponding discovery process.

## Network, Timeouts, and Retries

```sh
rpi --timeout 600 --stream-idle-timeout 300 -p "reproduce the issue"
```

- `--timeout` limits the entire LLM request (including streaming responses); defaults to 600 seconds.
- `--stream-idle-timeout` limits the silence between response body bytes after a response starts; defaults to 300 seconds. Any non-empty data chunk (including SSE keepalive and partial frames) resets the timer; set to 0 to disable.
- A stream stall produces a retryable error, and the retry policy decides whether to retry; a healthy stream may run longer than the idle timeout but never beyond the overall deadline.
- HTTP error responses retain at most 16 KiB of body for diagnostics; if the body stalls, the original status and the text received so far are reported.
- `httpIdleTimeout` only affects the idle connection pool, not responses in progress.

### Model request retries {#retry}

Configure `retry` in `settings.json`. The following values are the [v1.4.0 harness defaults](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/types.rs). Override only the fields you need.

```json
{
  "retry": {
    "enabled": true,
    "maxRetries": 10,
    "baseDelayMs": 2000,
    "maxAgentDelayMs": 60000
  }
}
```

- `maxRetries` excludes the first attempt. An ordinary run can make up to 11 attempts when retries are enabled and every error qualifies. `enabled: false` or `maxRetries: 0` disables this retry layer.
- The wait before retry `n` is `min(baseDelayMs × 2^(n-1), maxAgentDelayMs)`. The default waits are 2, 4, 8, 16, 32, and 60 seconds, then at most 60 seconds per wait. The cap applies to each delay. Cancellation or a stop at the turn boundary can prevent the next attempt.
- The assistant message must end with `error` and qualify as transient. Interrupted streams can qualify. Exhausted quotas, billing errors, or expired tokens requiring reauthentication need corrective action. When continuing tool calls from a deferred response, the host avoids retrying the batch of tools already processed.
- `retry.provider` is a compatibility field. rpi does not use it to enable an additional provider SDK retry loop. Model retries and [interrupted run continuations](/en/rpi/lifecycle#recovery) have separate counters.

[Settings resolution](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/settings.rs) · [Error classification](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/compaction/compaction.rs) · [Backoff and cancellation](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/agent_harness.rs)

## Diagnostics and Event Logs

```sh
RPI_AGENT_DIAGNOSTICS=1 RPI_FRAME_DIAGNOSTICS=1 \
  rpi -p "reproduce the issue" 2>rpi-diagnostics.log
```

| Variable | Purpose |
| --- | --- |
| `RPI_AGENT_DIAGNOSTICS` | Prints latency information for context, requests, tools, and session appends |
| `RPI_FRAME_DIAGNOSTICS` | Prints persistent frame batching, flush barriers, and write errors |
| `RPI_EVENT_LOG=1` | Logs all extension event handler invocations |
| `RPI_EVENT_LOG_PATH` | Overrides the event log path; defaults to `~/.rpi/logs/events.jsonl` |
| `RPI_CODING_AGENT_DIR` | Specifies the agent configuration directory |
| `RPI_CODING_AGENT_SESSION_DIR` | Specifies the session directory |
| `RPI_POWERSHELL_PATH` | Specifies the PowerShell executable on Windows |

Diagnostics are written to stderr and do not change the JSONL format; they are disabled when the variable is unset or `0`. The extension event log can be viewed with `rpi events tail`.

## Configuration Troubleshooting Order

1. Use `rpi auth check` to confirm the credential source.
2. Use `--provider` and the full `provider/model` to rule out same-name model ambiguity.
3. For custom gateways, check `baseUrl`, protocol, model ID, and `compat` first.
4. Use `--debug-system-prompt` to check whether prompts, skills, and resources loaded as expected.
5. Enable diagnostic variables only when you need protocol details, and avoid writing logs permanently.
