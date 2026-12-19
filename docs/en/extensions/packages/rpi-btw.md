# `rpi-btw` — Read-Only Side Question /btw

`/btw` opens a separate side chat in WorkrPi or the terminal: answers are shown as Markdown, with their own scroll buffer and follow-up input, and are not written to the main transcript. Use it to quickly ask about the current context while the main task is running without interrupting or polluting the main conversation.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-btw` (Read-Only Side Question /btw) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.5` |
| Latest version on crates.io | `0.1.5` |
| Source | [packages/rpi-btw](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-btw/README.md) · [crates.io](https://crates.io/crates/rpi-btw) |
| Install (recommended) | `rpi install rpi-btw` |
| Install (official repo / specific version) | `rpi install rpi-btw --github pi-rust/rpi-extension --version 0.1.5` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 165 |
| crates.io downloads (last 90 days) | 165 |
| GitHub Release platform archive downloads | 39 (`rpi-btw-v0.1.5`, 6 platform archives; manifest `rpi-extension.json` downloads 64) |
| Release date | 2026-12-04 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Commands and Keys

```text
/btw
/btw What assumptions does the current design make about session lifecycle?
/btw status
/btw hide
/btw show
/btw cancel
/btw new Another question
/btw clear
/btw help
```

| Command / Key | Effect |
| --- | --- |
| `/btw`, `/btw show` | Opens or restores the side chat; an empty thread shows the input box |
| `/btw <question>` or Enter in the side-chat input box | Starts or follows up; questions submitted during generation are queued |
| `PageUp` / `PageDown`, `Ctrl+Home` / `Ctrl+End` | Scrolls or jumps to the top or latest answer; preserves the current reading position when new text arrives |
| `/btw hide`, `Esc` | Hides the view while generation continues in the background |
| `/btw cancel` (Ctrl+C when the side chat is focused) | Cancels side-chat generation and the queue, keeping completed turns |
| `/btw new <question>` | Cancels and discards the current thread and starts a new thread |
| `/btw clear` | Cancels and discards the thread, queue, and view |
| `/btw status` | Shows the latest request status, queued count, and the full available answer |

Reserved commands match only their exact lowercase names; `new` accepts the question separated by whitespace. In wide terminals (full screen) the side chat opens on the right, click selects focus, and the mouse wheel scrolls the panel under the pointer; in regular mode or when columns are fewer than 100 it fills the view. Hosts without an interactive UI can still return status.

## Context and Limitations

- The side chat uses the model, Provider binding, and thinking settings at submission time (queued tasks included).
- A new thread draws in committed user/assistant text segments from the main conversation, at most **64 KiB**; follow-ups include successfully completed turns from the side-chat thread, and failed or canceled partial answers may still appear in the view.
- Side-chat requests have **no tools**, and history is kept in memory only. Normal completion of the main task does not terminate the side chat, which can continue.
- Switching or closing the session, or unloading or reloading the extension, clears side-chat state.
- Questions are 1–20,000 UTF-8 bytes after trimming leading/trailing whitespace; the host's default request timeout is 120 seconds.
- A single answer is limited to 256 KiB and 8,192 text deltas; exceeding either limit fails the request.
- Each thread runs serially with at most 8 queued questions; the most recent 16 completed turns and 1 MiB of Q&A text are retained; when older turns are trimmed the view shows `recent history only`.
- The host retains at most 16 owners and 8 running/settling workers; a canceled worker still occupies its slot until it exits.
- Requires a host with SideQuestion action 25 and `protocolVersion >= 2` (rpi 0.6.0+). `/btw help` works locally and does not probe the host.

## Related Links

- [Tasks, Planning, and Collaboration guide](/en/extensions/guides/agent-workflow#rpi-btw)
- [WorkrPi side-question usage](/en/workrpi/desktop/workspace#questions-approvals-and-error-recovery)
- [rpi-btw README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-btw/README.md)
- [rpi-btw source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw)
- [crates.io: rpi-btw](https://crates.io/crates/rpi-btw)
- [GitHub Release: rpi-btw-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-btw-v0.1.5)
- [Extension catalog](/en/extensions/catalog)

