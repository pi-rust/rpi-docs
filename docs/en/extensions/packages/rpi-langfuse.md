# `rpi-langfuse` — Langfuse Tracing and Prompt Management

`rpi-langfuse` reports native rpi session, model, tool, turn, and compaction observations to Langfuse via OTLP over HTTP JSON (with the Langfuse v4 ingestion version header), and provides the `langfuse_score`, `langfuse_prompt`, and `langfuse_trace` tools to read and write the same Langfuse project.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-langfuse` (Langfuse tracing and prompt management) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.4.11` |
| Latest crates.io version | `0.4.11` |
| Source | [packages/rpi-langfuse](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-langfuse/README.md) · [crates.io](https://crates.io/crates/rpi-langfuse) |
| Install (recommended) | `rpi install rpi-langfuse` |
| Install (official repo / specific version) | `rpi install rpi-langfuse --github pi-rust/rpi-extension --version 0.4.11` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 366 |
| crates.io downloads in the last 90 days | 366 |
| GitHub Release platform archive downloads | 19 (`rpi-langfuse-v0.4.11`, 6 platform archives; manifest `rpi-extension.json` downloads: 36) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Installation and Configuration

```sh
rpi install rpi-langfuse --github pi-rust/rpi-extension
export LANGFUSE_PUBLIC_KEY='<public-key>'
export LANGFUSE_SECRET_KEY='<secret-key>'
export LANGFUSE_BASE_URL=https://cloud.langfuse.com   # Optional, defaults to the official cloud
```

- You can also write `baseUrl`, `publicKey`, and `secretKey` directly into `.rpi/langfuse.json` or `~/.rpi/agent/langfuse.json`; `RPI_LANGFUSE_CONFIG` can specify an absolute-path config file.
- **Environment variables take precedence over config files**.
- `LANGFUSE_TRACING_ENABLED=false` disables tracing config loading and manual tools.
- For self-hosted instances, set the actual `baseUrl` (for example `https://langfuse.example.com`); requests use HTTPS, and loopback HTTP is available for local testing.

## Tools Available to the Model

| Tool | Purpose |
| --- | --- |
| `langfuse_score` | Create a score for a `traceId` (optional `observationId`), or list one page of scores |
| `langfuse_prompt` | Read a prompt by name, or create a version with `isActive: true`; the `list` action also requires `name` |
| `langfuse_trace` | Read the observations of a single trace, or one page of root-level observations; `get` requires `id` and requests at most 200 observations |

- Each tool call makes only **one** HTTP request and does not paginate automatically.
- Trace queries use a query-safe trace ID, for example:

```json
{"action":"get","id":"trace-123"}
```

- For timed-out score or prompt writes, check remote state before retrying to avoid duplicate writes.
- Sessions reported through `rpi-langfuse` keep the native session ID, so WorkrPi's "Session Trace" plugin (`session-trace`) can read the same Langfuse project for correlation.
- **Privacy**: Traces may contain prompts, model outputs, and tool data; point the exporter at the correct Langfuse project, keep credentials in environment variables or private config files, and review trace contents before sharing.
- Verification: `cargo test --locked -p rpi-langfuse`; for complete Chinese parameter details and troubleshooting, see the package README.zh-CN.md.

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-langfuse)
- [WorkrPi Session Trace plugin](/en/plugins/catalog#session-trace)
- [rpi-langfuse README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-langfuse/README.md)
- [rpi-langfuse source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse)
- [crates.io: rpi-langfuse](https://crates.io/crates/rpi-langfuse)
- [GitHub Release: rpi-langfuse-v0.4.11](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-langfuse-v0.4.11)
- [Extension catalog](/en/extensions/catalog)

