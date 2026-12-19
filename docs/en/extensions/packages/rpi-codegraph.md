# `rpi-codegraph` — CodeGraph Code Index Queries

`rpi-codegraph` indexes and synchronizes projects through the local CodeGraph CLI, letting the model query symbols, call relationships, dependency impact, source exploration, and index status with 8 `codegraph_*` tools. Every call automatically initializes and syncs the index.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-codegraph` (CodeGraph Code Index Queries) |
| Category | Code, Search & Web |
| Official catalog version | `0.1.13` |
| Latest version on crates.io | `0.1.13` |
| Source | [packages/rpi-codegraph](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codegraph/README.md) · [crates.io](https://crates.io/crates/rpi-codegraph) |
| Install (recommended) | `rpi install rpi-codegraph` |
| Install (official repo / specific version) | `rpi install rpi-codegraph --github pi-rust/rpi-extension --version 0.1.13` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 271 |
| crates.io downloads (last 90 days) | 250 |
| GitHub Release platform archive downloads | 37 (`rpi-codegraph-v0.1.13`, 6 platform archives; manifest `rpi-extension.json` downloads 51) |
| Release date | 2026-12-04 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Prerequisites and Installation

```sh
rpi install rpi-codegraph
npm install -g @colbymchenry/codegraph
```

- Requires the upstream `codegraph` CLI on the local `PATH`; on Windows the plugin looks it up through PowerShell, so npm and Scoop installations need no hardcoded path.
- Requires an accessible project directory; the plugin can initialize a new index.
- **Index-write notice**: Every call (including `codegraph_status`) first checks `.codegraph/`; if absent, it runs `codegraph init <project>`, then runs `codegraph sync <project>`. When index files must not be written, use `read`, `grep`, and `find` instead.

## The Eight Tools

| Tool | Purpose | Main parameters |
| --- | --- | --- |
| `codegraph_search` | Symbol search (locations only) | `query`; `kind` (optional); `limit` defaults to 10 |
| `codegraph_node` | A single symbol or an indexed source file | `symbol` or `file`; `includeCode` defaults to false; `line` for disambiguation; file mode uses `offset`, `limit`, `symbolsOnly` |
| `codegraph_callers` / `codegraph_callees` | Callers / callees | `symbol`; `file` for disambiguation; `limit` defaults to 20 |
| `codegraph_impact` | Bounded dependency impact | `symbol`; `file`; `depth` defaults to 2 |
| `codegraph_explore` | Returns source grouped by file | `query`; `maxFiles` registered hint 8 (upstream default may differ) |
| `codegraph_files` | Indexed file tree | `path`; `pattern`; `format` tree/flat/grouped; `includeMetadata` defaults to true; `maxDepth` |
| `codegraph_status` | Index health after initialization/sync | `projectPath` only |

All tools accept an optional absolute `projectPath`; when omitted or empty it uses the session workspace, then falls back to the process working directory.

## Result Bounds and Examples

- Successful response text is truncated at Unicode-safe boundaries to at most **25,000 characters** plus a truncation marker (it may end early at a newline).
- Follow-up MCP sessions (handshake + query) have a **20-second** response deadline; CLI discovery, automatic init/sync, and process startup do not count toward that deadline.
- Parameters are forwarded verbatim to upstream CodeGraph; defaults and clamping behavior depend on the installed upstream version, and older versions may not support file mode or definition selectors.
- Examples:

```json
{"symbol":"Scheduler","file":"src/","limit":20}
```

```json
{"query":"how sessions are stored","maxFiles":12}
```

```json
{"symbol":"OlderStruct"}
```

- Result bounds only limit the context returned to the model; they do not represent upper bounds on indexing work, process memory, or completeness.
- Verification: `cargo test -p rpi-codegraph`; more complete parameter and metadata regression tests are in the package README.

## Related Links

- [Code Tools and Web guide](/en/extensions/guides/code-and-web#rpi-codegraph)
- [Upstream CodeGraph (npm)](https://www.npmjs.com/package/@colbymchenry/codegraph)
- [rpi-codegraph README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codegraph/README.md)
- [rpi-codegraph source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph)
- [crates.io: rpi-codegraph](https://crates.io/crates/rpi-codegraph)
- [GitHub Release: rpi-codegraph-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codegraph-v0.1.13)
- [Extension catalog](/en/extensions/catalog)

