# `rpi-edit-diagnostics` — Edit Tool with Diagnostics

`rpi-edit-diagnostics` registers an `edit` tool of the same name, overriding the built-in implementation. The tool name, schema shape, and `oldText` / `newText` / `replaceAll` fields stay unchanged, but on a failed match it reports like a compiler: the nearest actual text, precise differences, and line numbers, instead of guessing a location and rewriting directly.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-edit-diagnostics` (Edit Tool with Diagnostics) |
| Category | Code, Search & Web |
| Official catalog version | `0.1.6` |
| Latest version on crates.io | `0.1.6` |
| Source | [packages/rpi-edit-diagnostics](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-edit-diagnostics/README.md) · [crates.io](https://crates.io/crates/rpi-edit-diagnostics) |
| Install (recommended) | `rpi install rpi-edit-diagnostics` |
| Install (official repo / specific version) | `rpi install rpi-edit-diagnostics --github pi-rust/rpi-extension --version 0.1.6` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 134 |
| crates.io downloads (last 90 days) | 134 |
| GitHub Release platform archive downloads | 27 (`rpi-edit-diagnostics-v0.1.6`, 6 platform archives; manifest `rpi-extension.json` downloads 39) |
| Release date | 2026-12-04 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Parameters

| Field | Requirement / Default | Description |
| --- | --- | --- |
| `path` | Required | Non-empty path to an existing UTF-8 file; relative paths resolve against the host `__rpi.cwd` |
| `edits` | Required | Non-empty array of replacements; all edits are based on the same original snapshot, nearby changes should be merged, and edits must not overlap |
| `edits[].oldText` | Required | Non-empty text copied from the read result (keep whitespace, remove line numbers and truncation markers); must match uniquely by default |
| `edits[].newText` | Required | Literal replacement text; `""` means delete; no regex expansion or automatic formatting |
| `edits[].replaceAll` | Default `false` | Explicitly replaces all non-overlapping occurrences within the selected match view |

- Compatible with a single edit object, JSON-encoded arrays/objects, and the legacy top-level `oldText`/`newText`/`replaceAll`, but the canonical array form is recommended.
- Each edit must actually change at least one parsed range, otherwise it fails as a no-op.

## Match Contract and Write Behavior

- **Exact first, then normalized**: first match exactly against the original text; only when that edit has no exact match does it use the upstream Pi normalization layer (NFKC, trim trailing whitespace per line, typographic quotes/dashes/spaces). Different indentation, escapes, or different intermediate lines are not tolerated.
- Normalized matching replaces only the matched bytes and maps them back to the original text; if the match boundaries fall inside the NFKC expansion of a single character (such as half of `ﬁ`), the line is rewritten according to the normalized text.
- When the same `oldText` occurs multiple times, it does not guess; use `replaceAll: true`. Exact matches take priority: even with `replaceAll` enabled, it does not simultaneously replace both the exact and the canonically equivalent groups of occurrences.
- If any edit fails, **the file remains byte-for-byte unchanged**, and all failed edits are reported together.
- On a successful write:
  - if `oldText` matched only after normalization, append a `note:` hint;
  - if the replacement changes the net balance of `{}`, `()`, or `[]` for that edit, append a `warning:` (only a net character count, not syntax parsing).
- After newline normalization, restore the file's detected LF/CRLF style (the first newline decides; use LF when there is no newline).
- The file is written immediately after reading, with no preview or dry-run and no syntax/type checking; missing files or directories cannot be created. Cancellation is checked only before execution and does not interrupt the synchronous read/match/write pipeline.

## Failure Reports and Limitations

On a failed match the tool does not modify the file and instead returns structured diagnostics:

- The line number and range of the nearest actual text;
- The precise difference (extra/missing/different characters);
- The original snippet ready to copy for the next attempt.
- Bracket warnings are hints only and do not mean the code is valid or parses.
- An IO failure during a non-atomic hard-link write is not guaranteed to roll back.
- After installation it overrides `edit`, so all sessions calling that tool use the new matching and diagnostics behavior; uninstalling restores the built-in implementation.
- Verification and attribution: `cargo test --locked -p rpi-edit-diagnostics`; candidate search logic is adapted from pi-semantic-edit (MIT, see `NOTICE` in the package).

## Related Links

- [Code Tools and Web guide](/en/extensions/guides/code-and-web#rpi-edit-diagnostics)
- [rpi built-in tools documentation](/en/rpi/guide#built-in-tools)
- [rpi-edit-diagnostics README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-edit-diagnostics/README.md)
- [rpi-edit-diagnostics source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics)
- [crates.io: rpi-edit-diagnostics](https://crates.io/crates/rpi-edit-diagnostics)
- [GitHub Release: rpi-edit-diagnostics-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-edit-diagnostics-v0.1.6)
- [Extension catalog](/en/extensions/catalog)

