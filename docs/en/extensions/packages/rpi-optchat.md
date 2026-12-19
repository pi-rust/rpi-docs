# `rpi-optchat` — Persistent Session Memory

`rpi-optchat` ports the OptChat memory model: it records the current session branch's messages and tool activity as an append-only log, folds it into a bounded summary view, and provides `zoom` and `search` tools plus the `/optchat` command for reviewing history. Memory is stored with the session branch and requires no background worker.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-optchat` (Persistent Session Memory) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.5` |
| Latest crates.io version | `0.1.5` |
| Source | [packages/rpi-optchat](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-optchat/README.md) · [crates.io](https://crates.io/crates/rpi-optchat) |
| Installation (recommended) | `rpi install rpi-optchat` |
| Installation (official repo / specific version) | `rpi install rpi-optchat --github pi-rust/rpi-extension --version 0.1.5` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 33 |
| crates.io downloads (last 90 days) | 33 |
| GitHub Release platform archive downloads | 26 (`rpi-optchat-v0.1.5`, 6 platform archives; manifest `rpi-extension.json` downloads 39) |
| Release published | 2026-12-08 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Memory Model and Storage

- Messages and tool activity on the current branch are recorded through `AppendEntry` as `optchat-entry` custom entries.
- The log is folded into a summary tree, and the view stays within a **128 KB** budget; summary lines may be rewritten by the model (`/optchat compact on`), otherwise it falls back to extractive truncation.
- The view structure is saved as an `optchat-view` entry, so resuming a session shows the same lines instead of re-folding the log.
- Memory is mirrored to profile-isolated project storage `.rpi/optchat/<profile>.jsonl`, which other sessions can attach to; importing Claude Code, ChatGPT, JSONL, and plain-text history is supported.
- Storage is the session branch itself: forks follow the new branch, discarding a branch discards its memory, and resuming a session reloads it. There is no background worker or persistent scheduler state; the model is not called unless model compaction is enabled.
- A short pointer line must be appended to the system prompt in `register_before_agent_start` so the model knows the memory exists.
- Requires the host to support `GetSessionBranch` returning `filtered: true` and `AppendEntry` accepting `{"customType","data"}`; if the host cannot filter branches, it refuses to read rather than treating it as full memory.

## Tools and Commands

| Tool | Purpose |
| --- | --- |
| `zoom` | `id` plus optional `n`, `offset`, and `limit`. `n=1` opens the original message in the log (paginated at 25,000 characters); larger powers of two open the `n`-message summary block starting at `id` (`id` must be a multiple of `n`), split into two halves |
| `search` | `text` plus optional `before`; case-insensitive search in the current session log, newest to oldest, 20 results per page; `before: id` continues searching for earlier matches |

```text
/optchat                 Status: message count, view lines, bytes, type counts
/optchat view [lines]    Show the summary view (newest to oldest, default 40 lines)
/optchat view all        Show the full view (up to 30,000 bytes)
/optchat zoom <id> [n]   Open a message or message block
/optchat search <text>   Search by content
/optchat note <text>     Append a persistent note
/optchat import <file> [--format claude|chatgpt|jsonl|text]
/optchat profile [name]  Show or switch the cross-session profile
/optchat compact on|off  Whether to allow the model to rewrite summary lines
```

- Both tools only read the current session branch and return text plus `details.kind = "optchat"`.
- The user commands `/optchat view`, `/optchat zoom`, and `/optchat search` share the same memory as the tools; internal entries use `{"display":false}` to avoid duplicate display in TUIs that support rendering.

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-optchat)
- [rpi-btw (read-only side question)](/en/extensions/packages/rpi-btw)
- [rpi-optchat README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-optchat/README.md)
- [rpi-optchat source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat)
- [crates.io: rpi-optchat](https://crates.io/crates/rpi-optchat)
- [GitHub Release: rpi-optchat-v0.1.5](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-optchat-v0.1.5)
- [Extension Catalog](/en/extensions/catalog)

