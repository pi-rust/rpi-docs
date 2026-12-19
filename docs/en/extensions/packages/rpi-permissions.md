# `rpi-permissions` — Tool Permission Policy Storage

`rpi-permissions` manages Pi-compatible tool permission rules: it stores `Tool(pattern)` rules in the project's `.pi/permissions.json` or the global `~/.pi/agent/permissions.json`, and executes `list`, `check`, `grant`, and `revoke` through the `permissions` tool. Policy decisions are enforced by the host's `before_tool_call` hook.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-permissions` (Tool Permission Policy Storage) |
| Category | Tasks, Planning & Collaboration |
| Official catalog version | `0.1.13` |
| Latest crates.io version | `0.1.13` |
| Source | [packages/rpi-permissions](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permissions/README.md) · [crates.io](https://crates.io/crates/rpi-permissions) |
| Installation (recommended) | `rpi install rpi-permissions` |
| Installation (official repo / specific version) | `rpi install rpi-permissions --github pi-rust/rpi-extension --version 0.1.13` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 270 |
| crates.io downloads (last 90 days) | 242 |
| GitHub Release platform archive downloads | 22 (`rpi-permissions-v0.1.13`, 6 platform archives; manifest `rpi-extension.json` downloads 42) |
| Release published | 2026-12-04 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Tool Actions and Parameters

| Parameter | Description |
| --- | --- |
| `action` | Required: `list`, `check`, `grant`, `revoke` (the parser's legacy default when omitted is `list`, but the registered schema requires it explicitly) |
| `tool` | For `check`: native tool name, such as `Bash`, `Read`; case-insensitive, defaults to `*`; ignored by other actions |
| `value` | Required for `check` (unless `capability` is provided): literal command/path, not executed |
| `rule` | Required for `grant`/`revoke` (unless `capability`): 1–200 UTF-8 bytes after trimming; `Tool(pattern)` matches that tool, a bare pattern matches any tool; only `*` is a wildcard |
| `effect` | `allow` (default) or `deny`; `grant` first removes it from both lists by exact text match, then adds it to the target list; `grant` with `effect=deny` adds a deny rule rather than revoking; `revoke` removes the rule from both lists by exact match |
| `cwd` | Project directory; omitted/empty/relative values use the host session working directory, then fall back to the process directory |
| `capability` | Legacy fallback field: replaces `value` for check and `rule` for mutations; the primary field takes precedence when present (even if invalid) |

Example (modify policy only after explicit user authorization):

```json
{"action":"check","tool":"Bash","value":"git push origin main","cwd":"/project"}
{"action":"grant","rule":"Bash(git push *)","effect":"deny","cwd":"/project"}
{"action":"revoke","rule":"Bash(git push *)","cwd":"/project"}
{"action":"list"}
```

## Rule Reading and Evaluation Semantics

- Reads `<cwd>/.pi/permissions.json`; if it does not exist, reads `$RPI_AGENT_DIR/permissions.json` (if set), otherwise `~/.pi/agent/permissions.json` (using `USERPROFILE`, `HOME`). A missing file is treated as an empty rule set.
- `grant` and `revoke` **always write to the project file** and create any needed parent directories; if the project file does not exist, the change is based on the global fallback rules and the resulting policy is written to the project file without modifying the global file.
- `check` **evaluates deny rules first**; if there is no allow list for that tool, calls are allowed unless explicitly covered; when an allow list exists, unmatched calls are denied.
- `check` and `list` do not modify policy; `revoke` is an exact-text removal, not a wildcard bulk removal.
- The legacy `allowed` field in mutation responses only indicates `action == "grant"` and is **not a policy decision** (for example, it is also true when adding a new deny rule); use `check` to determine whether something is allowed.
- The tool only provides policy decisions; the host must hook `before_tool_call` into those decisions to intercept the target tool before execution.
- **Security**: do not use this tool to self-authorize, delete deny rules, or bypass denied operations; policy changes require explicit user authorization.

## Related Links

- [Tasks, Planning & Collaboration guide](/en/extensions/guides/agent-workflow#rpi-permissions)
- [rpi-permission-gate (interactive confirmation gate)](/en/extensions/packages/rpi-permission-gate)
- [rpi-permissions README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permissions/README.md)
- [rpi-permissions source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions)
- [crates.io: rpi-permissions](https://crates.io/crates/rpi-permissions)
- [GitHub Release: rpi-permissions-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permissions-v0.1.13)
- [Extension Catalog](/en/extensions/catalog)

