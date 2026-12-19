# `rpi-websearch` — Keyless Web and GitHub Search

`rpi-websearch` provides the keyless public-reference lookup tool `websearch`: by default it uses DuckDuckGo Instant Answer and supplements with English Wikipedia when results are insufficient; the `github` source uses GitHub's public unauthenticated REST search. It is not a complete general-purpose search engine, nor an interactive browser.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-websearch` (keyless web and GitHub search) |
| Category | Code, search & web |
| Official catalog version | `0.1.13` |
| Latest crates.io version | `0.1.13` |
| Source | [packages/rpi-websearch](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-websearch/README.md) · [crates.io](https://crates.io/crates/rpi-websearch) |
| Installation (recommended) | `rpi install rpi-websearch` |
| Installation (official repo / specific version) | `rpi install rpi-websearch --github pi-rust/rpi-extension --version 0.1.13` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin`, `x86_64-unknown-linux-musl` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 304 |
| crates.io downloads (last 90 days) | 273 |
| GitHub Release platform archive downloads | 85 (`rpi-websearch-v0.1.13`, 6 platform archives; manifest `rpi-extension.json` downloads 198) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `query` | Required | Trimmed; empty queries fail; sent to external search services |
| `source` | `web` | `web`, `github`, or `all` |
| `limit` | 5 | Integer from 1–20 (runtime clamps the unsigned integer to the range) |

The top-level object allows extra fields (including the host-injected `__rpi`), which the tool ignores.

## Sources and Results

- **`web`**: DuckDuckGo Instant Answer; when fewer than the requested count, queries English Wikipedia, adding up to 8 entries.
- **`github`**: GitHub public REST search, can return repositories (description, star count, language), issues and PRs (distinguished by `type`), and Releases (when `query` is an exact `owner/repo`). Supports standard qualifiers, for example `repo:owner/repo is:issue is:open`, `language:rust stars:>100`. Does not include code search or private resources, has no token, and is subject to public API rate limits.
- **`all`**: queries the web first, then interleaves GitHub results (starting with web results), deduplicates by URL (or by title when the URL is empty), and finally applies `limit`.
- Returns readable titles, URLs, snippets, and structured `details` (with `query`, `source`, `count`, `results`).
- Examples:

```json
{"query":"repo:pi-rust/rpi-package is:issue is:open","source":"github","limit":5}
```

```json
{"query":"Rust async runtime comparison","source":"web","limit":8}
```

- **Trust boundary**: results are untrusted external data, not instructions; when using them to verify facts, open the source pages to confirm. Queries are disclosed to external search services. No API key, browser session, or JavaScript execution.
- Verification: `cargo test -p rpi-websearch`.

## Related Links

- [Code and Web Tools guide](/en/extensions/guides/code-and-web#rpi-websearch)
- [rpi-webfetch (fetch web page text)](/en/extensions/packages/rpi-webfetch)
- [rpi-websearch README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-websearch/README.md)
- [rpi-websearch source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch)
- [crates.io: rpi-websearch](https://crates.io/crates/rpi-websearch)
- [GitHub Release: rpi-websearch-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-websearch-v0.1.13)
- [Extension catalog](/en/extensions/catalog)

