# `rpi-provider` — Model Provider Collection

`rpi-provider` registers multiple inference providers with a single native extension and adds browser login for the host's OpenAI Responses provider. Models and credentials remain in `models.json` and `auth.json` under their respective Provider IDs; use `/providers` to view IDs, maintainers, and protocols.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-provider` (Model Provider Collection) |
| Category | Models, Messaging & Platform Integrations |
| Official catalog version | `0.1.17` |
| Latest crates.io version | `0.1.17` |
| Source | [packages/rpi-provider](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-provider/README.md) · [crates.io](https://crates.io/crates/rpi-provider) |
| Installation (recommended) | `rpi install rpi-provider` |
| Installation (official repo / specific version) | `rpi install rpi-provider --github pi-rust/rpi-extension --version 0.1.17` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 22 |
| crates.io downloads (last 90 days) | 22 |
| GitHub Release platform archive downloads | 35 (`rpi-provider-v0.1.17`, 6 platform archives; manifest `rpi-extension.json` downloads 42) |
| Release published | 2026-12-11 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Supported Providers

| Provider ID | Built-in model catalog | Authentication |
| --- | --- | --- |
| `github-copilot` | `gpt-5-mini` | GitHub.com device authorization |
| `deepseek` | `deepseek-v4-pro`, `deepseek-flash` | `DEEPSEEK_API_KEY` or credentials provided by the host |
| `openrouter` | `openrouter/auto` | Browser authorization or `OPENROUTER_API_KEY` |
| `opencode-go` | 33 models (starting from `kimi-k3`) | OpenCode Console authorization or `OPENCODE_API_KEY` |
| `llama-cpp` | `local` | Anonymous or `LLAMA_CPP_API_KEY` |
| `proxy` | `default` | Anonymous or `PROXY_API_KEY` |
| `antigravity` | 6 models (including `antigravity-gemini-3.8-flash`) | OAuth only |
| `openai-codex` | `gpt-6.1-sol`, `gpt-6.1-terra`, `gpt-5.6-luna` | OAuth only |

`/providers` also lists `openai` (its catalog and transport come from the host itself). Antigravity OAuth requires the build or environment to provide `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` and `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET`.

## Installation and Model Selection

```sh
rpi install rpi-provider
# Or explicitly install a prebuilt archive from the official repository
rpi install rpi-provider --github pi-rust/rpi-extension
rpi --list-models
rpi auth login --provider deepseek
rpi auth check --provider deepseek --json
rpi --provider deepseek --model deepseek-flash

# Local or proxy services require a compatible server to be started first
rpi --provider openrouter --model openrouter/auto
rpi --provider llama-cpp --model local --base-url http://localhost:8080/v1
rpi --provider proxy --model default --base-url http://localhost:8080/v1
```

- Credential resolution order: `--api-key` → `auth.json` → `models.json` → provider environment variable; each credential belongs to its Provider ID, and logging in again replaces the saved credential for that ID.
- For API key providers, `rpi auth login --provider <id> --no-extensions` can use the host's manual key-entry flow.
- Use `rpi update` for prebuilt upgrades.
- **Migrating from legacy `rpi-providers`**: run `rpi uninstall rpi-providers` followed by `rpi install rpi-provider`; existing credentials and model configuration are preserved. Remove the old source link with `rpi package unlink providers`; remove the old single-provider package before linking the bundle (the host keeps the first registration for each Provider ID).
- Source link example: `cargo run -p rpi-provider --bin rpi-llama -- status` checks the local llama integration; after modifying the linked source, run `/reload` or restart; switch to another provider before removing the bundle from an active session. `/provider remove <id>` removes a Provider configuration.
- WorkrPi's "Settings → Models → Add Provider" directly integrates these providers and browser login, and nodes can install `rpi-provider` on demand.

## Related Links

- [Models, Messaging & Platform Integrations guide](/en/extensions/guides/integrations#rpi-provider)
- [rpi configuration and models](/en/rpi/configuration)
- [WorkrPi models and providers](/en/workrpi/desktop/models)
- [rpi-provider README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-provider/README.md)
- [rpi-provider source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider)
- [crates.io: rpi-provider](https://crates.io/crates/rpi-provider)
- [GitHub Release: rpi-provider-v0.1.17](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-provider-v0.1.17)
- [Extension Catalog](/en/extensions/catalog)

