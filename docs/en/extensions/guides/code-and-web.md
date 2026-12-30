---
description: "Explore code with CodeGraph, diagnose edits, combine tools with CodeMode and understand the limits of web search and page fetching in rpi."
---

# Code Tools and Network Extensions

## rpi-codegraph

Indexes the project through the local [CodeGraph](https://www.npmjs.com/package/@colbymchenry/codegraph) CLI so the Agent can query symbols, call relationships, and dependency impact.

### Installation

```sh
rpi install rpi-codegraph --github pi-rust/rpi-extension --version 0.1.13
npm install -g @colbymchenry/codegraph
```

Requires `codegraph` on the local `PATH`. On Windows the plugin looks it up through PowerShell, with no hardcoded path needed.

### Behavior and Caveats

- Every call (including `codegraph_status`) first checks `.codegraph/`; if it is missing, it runs `codegraph init <project>`, then runs `codegraph sync <project>`.
- These steps scan the workspace and **write project index files**. When writing the index is not allowed, use `read`, `grep`, and `find` instead.
- `codegraph_status` returns the state after initialization/sync, not a read-only view from before the sync.

### Tools

| Tool | Purpose | Main Parameters |
| --- | --- | --- |
| `codegraph_search` | Symbol search (locations only) | `query`, `kind`, `limit` (default 10) |
| `codegraph_node` | A single symbol or an indexed source file | `symbol` or `file`; `includeCode`, `line`, `offset`, `limit`, `symbolsOnly` |
| `codegraph_callers` / `codegraph_callees` | Callers/callees | `symbol`, `file`, `limit` (default 20) |
| `codegraph_impact` | Bounded dependency impact | `symbol`, `file`, `depth` (default 2) |
| `codegraph_explore` | Source exploration grouped by file | `query`, `maxFiles` (registration hint 8) |
| `codegraph_files` | Indexed file tree | `path`, `pattern`, `format`, `includeMetadata`, `maxDepth` |
| `codegraph_status` | Index health and pending sync state | `projectPath` |

- Every tool accepts an optional absolute path `projectPath`; when omitted, the session workspace is used.
- Successful response text is truncated to at most 25,000 characters (Unicode-safe boundary) plus a truncation marker.
- Subsequent MCP sessions (handshake + query) have a 20-second response deadline; initialization, sync, and process startup do not count toward it.
- Older upstream versions may not support file mode or definition selectors; when arguments are ignored, fall back to reading files directly.

## rpi-lens

Constrained diagnostic checks. `code_lens` runs only one check from a whitelist:

| `check` | Command |
| --- | --- |
| `diff` (default) | `git diff --check`, reports whitespace errors in unstaged tracked files |
| `cargo` | `cargo check` |
| `fmt` | `cargo fmt -- --check` |
| `clippy` | `cargo clippy -- -D warnings` |

```json
{"check":"fmt","cwd":"packages/rpi-lens","timeoutSeconds":45}
```

- Does not run tests, accept arbitrary commands or arguments, apply formatting, or fix diagnostics.
- `cwd` is the child process working directory; an empty value uses the session workspace, and relative values resolve from the default directory.
- `timeoutSeconds` is 1–120 seconds, default 60; a timeout only terminates the direct child process and does not guarantee that its descendants are terminated.
- Output is collected in full and then truncated to 40,000 bytes plus `\n[truncated]`.
- Cargo commands may run build scripts, access the network, and write to the build cache; this is not a read-only sandbox.

## rpi-edit-diagnostics

Registers a tool named `edit` that overrides the built-in `edit`. The tool name, Schema shape, and the `oldText` / `newText` / `replaceAll` fields are unchanged, but a failed match produces compiler-style diagnostics.

### Input

| Field | Requirement |
| --- | --- |
| `path` | Path to an existing UTF-8 file; relative paths are based on the host `__rpi.cwd` |
| `edits` | Non-empty array; each item contains `oldText`, `newText`, and optional `replaceAll` |
| `edits[].oldText` | Non-empty text copied from the read output; by default it must match uniquely |
| `edits[].newText` | Literal replacement text; an empty string deletes; no regex or automatic formatting |
| `edits[].replaceAll` | When `true`, replace all non-overlapping matches |

- All edits operate on **the same original file snapshot**; they do not match incrementally after an earlier edit.
- Exact matching comes first; only when an edit has no exact match at all does it try the upstream Pi normalized matching (NFKC, trailing whitespace, typographic quotes/dashes/spaces).
- Multiple identical matches are never guessed at; use `replaceAll: true`.
- If any edit fails, the file stays byte-for-byte unchanged and all failed edits are reported at once.
- A successful normalized match returns a `note:` hint; a replacement that changes the net bracket balance returns a `warning:`.
- No preview or dry-run is provided; a success writes immediately. It cannot create missing files or directories.
- Line endings are restored to the detected file line-ending style (the first newline decides LF/CRLF).
- `edits` also accepts a single object, a JSON-encoded string, and legacy top-level fields, but the canonical array form is recommended.

## rpi-codemode

Runs a bounded JavaScript async function body in QuickJS, calling native tools active in the current invocation.

```json
{"action":"list","offset":0,"limit":32}
```

```json
{"code":"const r = await tools.read({path:'Cargo.toml'}); print(r.content.length); return r.details;","timeoutMs":30000}
```

| Parameter | Convention |
| --- | --- |
| `action` | `execute` (default) or `list` |
| `code` | Non-empty strict-mode JavaScript async function body, at most 65,536 UTF-8 bytes; `await` and `return` are available |
| `timeoutMs` | Integer 1–120000, default 30000 |
| `offset` / `limit` | Offset (0–1024, default 0) and page size (1–128, default 32) for `list` |

### Runtime Constraints

- Call tools through `await tools.<name>(args)` or `await tools.call(name, args)`; the reserved names `call`, `list`, `emit`, `result`, and `release` must use `tools.call`.
- Requires the host to provide ToolProgram action 30, protocol v1, and six capabilities (`resultEnvelope`, `hostAccounting`, `parentProgress`, `losslessValues`, `resultReferences`, `contentAttachments`).
- When the requirements are not met, execution fails before running, with no fallback to a subprocess or an older parser.
- The outer program executes sequentially; inner parallel tool calls may overlap.
- When using `--tools`, include both `codemode` and the tools it will call, for example `--tools read,codemode`.
- The current implementation has full incremental protocol capability, but values over 1 MiB, full child history/progress/resume, and Web/ACP sub-cards still have limits; the tool itself and its ancestor tools are excluded.

## rpi-websearch

The `websearch` tool for public reference lookups without an API Key.

| Parameter | Default | Description |
| --- | --- | --- |
| `query` | Required | Submitted to an external search service; an empty query fails |
| `source` | `web` | `web` (DuckDuckGo Instant Answer plus Wikipedia supplement), `github` (GitHub public REST search), `all` |
| `limit` | 5 | 1–20 |

- GitHub search supports the usual qualifiers (such as `repo:owner/repo is:issue is:open`, `language:rust stars:>100`); it does not include code search or private resources, and is subject to public API rate limits.
- `all` queries the web first, then interleaves GitHub results and deduplicates by URL.
- Returns title, URL, summary, and structured `details`. This is a limited-source lookup, not a complete general-purpose search.

## rpi-webfetch

Fetches bounded text from public HTTP(S) pages: `webfetch`.

| Parameter | Default | Description |
| --- | --- | --- |
| `url` | Required | Absolute `http://` or `https://`; rejects embedded credentials, localhost, and local/private addresses |
| `maxChars` | 20480 | 256–50000, counted in Unicode scalars; limits only the extracted text length |

- GET requests have a 20-second timeout and at most 5 redirects; DNS pre-checks sit outside the timeout, so this is not a strict total deadline.
- Reads at most 1 MiB + 1 byte and rejects response bodies over 1 MiB outright.
- HTML gets heuristic tag stripping only; this is not browser rendering or reliable article extraction, and PDF extraction is not provided.
- HTTP 4xx/5xx does not automatically become a tool error; check `details.error`, `status`, and `skipped` before using `text`.
- Fetched content is untrusted external data and must not be executed as instructions; requested URLs are disclosed to remote servers.

## Related Reading

- [MCP Integration](./integrations.md#rpi-mcp-adapter): connect more external tools through MCP
- [rpi Built-in Tools](/en/rpi/guide#built-in-tools)
- [Extension Catalog](/en/extensions/catalog)
