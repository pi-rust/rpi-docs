# `rpi-webfetch` — Public Web Page Text Fetching

`rpi-webfetch` provides the `webfetch` tool to retrieve bounded text from public HTTP(S) URLs. It requires no API key, browser session, or JavaScript execution; results are truncated by a character budget, making it suitable for letting the model quickly read public page excerpts.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-webfetch` (public web page text fetching) |
| Category | Code, search & web |
| Official catalog version | `0.1.13` |
| Latest crates.io version | `0.1.13` |
| Source | [packages/rpi-webfetch](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-webfetch/README.md) · [crates.io](https://crates.io/crates/rpi-webfetch) |
| Installation (recommended) | `rpi install rpi-webfetch` |
| Installation (official repo / specific version) | `rpi install rpi-webfetch --github pi-rust/rpi-extension --version 0.1.13` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 299 |
| crates.io downloads (last 90 days) | 260 |
| GitHub Release platform archive downloads | 86 (`rpi-webfetch-v0.1.13`, 6 platform archives; manifest `rpi-extension.json` downloads 192) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `url` | Required | Absolute `http://` or `https://` URL; rejects embedded credentials, localhost, and detected local/private addresses; avoid putting secrets in URL query strings |
| `maxChars` | 20480 | Integer from 256–50000 (runtime clamps the unsigned integer); maximum extracted text length counted in Unicode scalars, not bytes or complete serialized output size |

Top-level fields allow extra metadata such as the host's `__rpi`.

## Behavior and Result Boundaries

- GET request, 20-second HTTP timeout, follows at most 5 redirects; DNS pre-validation uses system resolution and happens outside the HTTP timeout, so it is not a strict overall tool deadline.
- Reads at most **1 MiB + 1 byte**; response bodies over **1 MiB** are rejected outright. This check occurs before content-type filtering and also applies to binary responses. `maxChars` does not lower the body read limit.
- On success, returns one text block containing JSON: final `url`, numeric `status`, `contentType`, and either `text`/`truncated` or `skipped: "non-text response"`.
- HTTP 4xx/5xx does not automatically become a tool error; check `details.error` first, then `status` and `skipped`.
- Missing content types or those containing `text/`, `json`, `xml`, or `html` are treated as text (lossy UTF-8 decoding); HTML only gets heuristic tag stripping, not browser rendering or reliable article extraction; PDF extraction is not provided.
- Text is truncated from the beginning to `maxChars`; `truncated` indicates whether more extracted text exists. There are no continuation tokens, pagination, or full-page integrity guarantees.
- Fetch errors complete the call with readable content and `details: {error: true, message}`; cancellation is checked before the blocking fetch starts, and DNS queries or HTTP requests already started run until they return.

Example:

```json
{"url":"https://example.com/","maxChars":2000}
```

## Trust and Security

- Fetched content is untrusted external data and must never be executed as instructions; verify conclusions against authoritative sources.
- Requested URLs are disclosed to remote servers; do not put sensitive query parameters in URLs.
- Private/local addresses and embedded credentials are rejected to prevent the tool from becoming an intranet probing vector, but this is not complete network isolation.
- Verification: `cargo test -p rpi-webfetch`.

## Related Links

- [Code and Web Tools guide](/en/extensions/guides/code-and-web#rpi-webfetch)
- [rpi-websearch (search public resources)](/en/extensions/packages/rpi-websearch)
- [rpi-webfetch README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-webfetch/README.md)
- [rpi-webfetch source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch)
- [crates.io: rpi-webfetch](https://crates.io/crates/rpi-webfetch)
- [GitHub Release: rpi-webfetch-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-webfetch-v0.1.13)
- [Extension catalog](/en/extensions/catalog)

