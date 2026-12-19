# `rpi-codemode` — Code Mode (Restricted JavaScript Orchestration Tool)

`rpi-codemode` executes a bounded JavaScript async function body against the tool catalog of the current call: QuickJS runs inside the extension and calls native tools through the host ToolProgram bridge, using code to compose multi-step exploration, parallel reads, and structured summaries.

## Basic Information

| Item | Content |
| --- | --- |
| Extension name | `rpi-codemode` (Code Mode (Restricted JavaScript Orchestration Tool)) |
| Category | Code, Search & Web |
| Official catalog version | `0.1.21` |
| Latest version on crates.io | `0.1.21` |
| Source | [packages/rpi-codemode](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codemode/README.md) · [crates.io](https://crates.io/crates/rpi-codemode) |
| Install (recommended) | `rpi install rpi-codemode` |
| Install (official repo / specific version) | `rpi install rpi-codemode --github pi-rust/rpi-extension --version 0.1.21` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Total crates.io downloads | 127 |
| crates.io downloads (last 90 days) | 127 |
| GitHub Release platform archive downloads | 34 (`rpi-codemode-v0.1.21`, 6 platform archives; manifest `rpi-extension.json` downloads 43) |
| Release date | 2026-12-13 |
| Statistics date | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage evolve. For real-time data, visit the crates.io page or GitHub Release page linked above.

## Parameters and Actions

| Parameter | Convention |
| --- | --- |
| `action` | `execute` (default) or `list` |
| `code` | Non-empty strict-mode JavaScript async function body; can use `await` and `return`; at most 65,536 UTF-8 bytes |
| `timeoutMs` | Strict integer 1–120000, default 30000; execution timing includes tool catalog discovery |
| `offset` | `list` offset 0–1024, default 0 |
| `limit` | `list` page size 1–128, default 32 |

`list` returns `{protocolVersion:1, capabilities:{...}, tools:[{name, description, parameters}], nextOffset}`: the catalog covers the tools effective for the current call, excluding itself and ancestor tools; `nextOffset` being `null` marks the end.

## Guest API and Execution Model

```js
const [a, b] = await Promise.all([
  tools.read({ path: 'Cargo.toml' }),
  tools.read({ path: 'packages/rpi-codemode/Cargo.toml' })
]);
return { a: a.content, b: b.content };
```

- `await tools.<name>(args)` or `await tools.call(name, args)` invokes a native tool; arguments must be a JSON object. Use `tools.call` when the name collides with helper functions (`call`, `list`, `emit`, `result`, `release`).
- `tools.list()` returns a fresh JSON copy of the current frozen catalog; during each execution the catalog follows host batch boundaries and is frozen.
- `tools.result(nativeResultOrErrorResult)` selects exactly one native result (including its authoritative `isError`) without injecting a Code Mode summary; `tools.emit(...)` selects inline text/image blocks or large receipts; `tools.release(nativeResult)` releases a large receipt.
- `print` and `console.log/info/warn/error` share a 256-entry / 64 KiB UTF-8 budget per program; exceeding it fails the program. Non-string values are serialized as JSON and may throw.
- The environment provides no filesystem, network, process, `require`, timers, module loader, or environment variables; capability comes only through activated native tools.
- At most 8 independent calls may run concurrently; batch when there are more. Do not perform conflicting writes in parallel.

## Result Envelope and Size Bounds

- Ordinary inline results use the `{"$rpiToolResult":1, "isError":false, "result":{...}, "terminate":false}` envelope: `result` contains `content` and `details` (status, result, error, logs, calls, durationMs, terminate, isError), and there is also a top-level `terminate`; the `...` in examples stands for expansion of the actual fields.
- The final envelope is limited to **1 MiB** (including framework overhead); exceeding it compresses into a Done error envelope rather than truncating into success.
- Non-terminal native results ≤1 MiB are materialized as mutable guest objects; results >1 MiB become frozen lazy receipts (identified by a private WeakMap source), and the first field inspection reads in chunks and parses and deep-freezes them within a 32 MiB guest heap.
- Terminal sub-results attach the original receipt regardless of size, and cancel and release other calls before JS resumes.
- Inline generated/sent/small exact results are limited to **128 blocks / 1 MiB**, with an additional independent 1 MiB final envelope limit.
- `tools.result(...)` and `tools.emit(...)` allow only one consistent selection; duplicate, forged, or conflicting selections fail, and the error remains sticky even if caught by `try/catch`.

## Host Requirements and Compatibility

- Requires a host providing ToolProgram action **30** and protocol v1, with six capabilities set to integer 1: `resultEnvelope`, `hostAccounting`, `parentProgress`, `losslessValues`, `resultReferences`, `contentAttachments`.
- A missing host, version mismatch, or missing capability fails before guest execution or returning `list`; there is no fallback to direct calls, subprocesses, or older parsers.
- The bridge authenticates using the per-call `runtimeHandle` and `runtimeKey` injected by the host; registration sets `x-rpi-execution-mode: sequential` and `x-rpi-result-envelope: 1`, and the outer program requires sequential admission.
- When using `--tools`, include both `codemode` and the tools it will call, for example `--tools read,codemode`.
- Protocol and envelope smoke verification has been completed on macOS arm64 and Windows native hosts; values over 1 MiB, full sub-history/progress/resume, Web/ACP sub-cards, and similar areas still have known limitations.

## Related Links

- [Code Tools and Web guide](/en/extensions/guides/code-and-web#rpi-codemode)
- [Extension Authoring guide (host capability detection)](/en/extensions/authoring)
- [rpi-workflow (versioned workflows)](/en/extensions/packages/rpi-workflow)
- [rpi-codemode README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codemode/README.md)
- [rpi-codemode source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode)
- [crates.io: rpi-codemode](https://crates.io/crates/rpi-codemode)
- [GitHub Release: rpi-codemode-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codemode-v0.1.21)
- [Extension catalog](/en/extensions/catalog)

