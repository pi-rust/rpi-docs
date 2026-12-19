# `rpi-ask-user` — Interactive Questions

`rpi-ask-user` provides the `ask_user` tool for workflows that need an explicit user decision: it can ask a single question or up to 3 sequential questions, supports options, multiple selection, free text, and confirmation, and returns structured answers.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-ask-user` (Interactive Questions) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.14` |
| Latest version on crates.io | `0.1.14` |
| Source | [packages/rpi-ask-user](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ask-user/README.md) · [crates.io](https://crates.io/crates/rpi-ask-user) |
| Install (recommended) | `rpi install rpi-ask-user` |
| Install (official repo / specific version) | `rpi install rpi-ask-user --github pi-rust/rpi-extension --version 0.1.14` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 334 |
| crates.io downloads (last 90 days) | 285 |
| GitHub Release platform archive downloads | 72 (`rpi-ask-user-v0.1.14`, 6 platform archives; manifest `rpi-extension.json` downloads 157) |
| Release date | 2026-12-07 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Parameters and Defaults

| Parameter | Default / Description |
| --- | --- |
| `type` | `question` (default) or `confirm` |
| `question` | In question mode, 1–500 characters after trimming leading/trailing whitespace; provides fallback text for batch items; in confirm mode, fallback for `summary` |
| `questions` | Optional batch array of 1–3 objects, shown in order; each item can use its own `question`/`prompt`, then fall back to the top level |
| `options` | Optional array: up to 5 options, or up to 6 when `allowMultiple` is true; excess is rejected; omitted/empty means free text. Top-level options are **not** inherited by batch items |
| `id` | Optional answer identifier (defaults to `q1` for a single question, and by index `q1`/`q2`/`q3` for a batch); top-level id is not inherited |
| `context`, `header` | Optional background and heading; batch items fall back to top-level values |
| `allowMultiple` | Defaults to `false`; allows multiple selections |
| `allowFreeform` | Defaults to `true`; keeps a free-text answer beside each card; set to `false` only when the options are exhaustive and a choice from them is required |
| `allowComment` | Defaults to `false`; allows adding an extra comment beside a selection |
| `displayMode` | `overlay` or `inline`; the host decides when omitted |
| `timeout` | Positive integer seconds per question; **do not set it for open-ended input questions**, let the user look things up or paste on their own. Use only for short selections/confirmations, giving at least 300 seconds |
| `suggest` | Optional input suggestion/placeholder text, not a selected answer |
| `summary` | Non-empty confirmation text in confirm mode (falls back to `question`) |

Batch items inherit `header`, `context`, `allowMultiple`, `allowFreeform`, `allowComment`, `displayMode`, `timeout`, and `suggest`; options and id are not inherited. Option objects use `title` and an optional `description`.

## Interaction, Results, and Compatibility

- When the host exposes rpi UI runtime actions, the tool sends a unique `requestId`/`toolCallId`, returns `Pending`, and waits for the interactive UI answer before returning `Done`; free text uses an input editor, and options use a selector; a timeout or cancellation closes the pending UI request.
- The tool result contains only a readable answer summary and structured `details.answers`, not the transport JSON.
- A timeout ends the entire batch with an error, and previously answered content does not appear in the completed tool result; set a timeout only when a short selection truly needs it.
- When the host has no interactive UI, it returns the explicit error `ask_user requires an interactive UI`.
- It also provides an `/ask_user` command (for hosts that expose a command selector): it accepts plain question text or JSON, for example `/ask_user {"question":"Which target?","options":["Linux","Windows"]}`; it renders only the first question in a batch and reports the submitted value in the command message. Use the tool when sequential dialogue and structured answers are needed.
- Use it only when a user decision is missing; do not infer answers, and do not treat a UI request as approval. It requires real user input and cannot be run unattended.
- Verification: `cargo test -p rpi-ask-user`.

## Related Links

- [Tasks, Planning, and Collaboration guide](/en/extensions/guides/agent-workflow#rpi-ask-user)
- [WorkrPi question cards and approvals](/en/workrpi/desktop/workspace#questions-approvals-and-error-recovery)
- [rpi-ask-user README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ask-user/README.md)
- [rpi-ask-user source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user)
- [crates.io: rpi-ask-user](https://crates.io/crates/rpi-ask-user)
- [GitHub Release: rpi-ask-user-v0.1.14](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ask-user-v0.1.14)
- [Extension catalog](/en/extensions/catalog)

