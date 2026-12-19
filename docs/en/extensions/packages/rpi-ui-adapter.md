# `rpi-ui-adapter` — Open WebUI Adapter

`rpi-ui-adapter` connects rpi to an existing Open WebUI instance: it installs a managed Pipe, bridges events to ACP, and launches an ACP process for native rpi sessions. The documented integration version is Open WebUI 0.12.2.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-ui-adapter` (Open WebUI adapter) |
| Category | Terminal, UI & service entry points |
| Official catalog version | `0.1.6` |
| Latest crates.io version | `0.1.6` |
| Source | [packages/rpi-ui-adapter](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ui-adapter/README.md) · [crates.io](https://crates.io/crates/rpi-ui-adapter) |
| Installation (recommended) | `rpi install rpi-ui-adapter` |
| Installation (official repo / specific version) | `rpi install rpi-ui-adapter --github pi-rust/rpi-extension --version 0.1.6` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 154 |
| crates.io downloads (last 90 days) | 154 |
| GitHub Release platform archive downloads | 18 (`rpi-ui-adapter-v0.1.6`, 6 platform archives; manifest `rpi-extension.json` downloads 29) |
| Release published | 2026-12-04 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Key Capabilities

- **Managed Pipe**: on first run, installs or updates a managed Pipe named rpi in Open WebUI; an unmanaged Function with the same name is preserved.
- **Event bridging**: converts ACP events into streaming text, thinking, and expandable tool result cards in Open WebUI.
- **Session reuse**: reuses a saved ACP session when the user, chat, and session prefix match; on edit or retry, can start a new session based on the visible text history. Both Open WebUI's session index and rpi's ACP history must be retained to preserve reopen behavior.
- **Permission mode**: defaults to `ask`, mapping real ACP permission requests to confirmation dialogs; `deny` cancels requests; `bypass` selects the allow option.
- **Text-only chat**: the adapter currently handles text chat and does not provide other multimodal interfaces.

## Installation and Configuration

```sh
rpi install rpi-acp --github pi-rust/rpi-extension
rpi install rpi-ui-adapter --github pi-rust/rpi-extension
rpi --webui=openwebui
```

On first run in a project directory, it creates `.rpi/webui/openwebui.json` and exits if configuration is missing. Fill in the Open WebUI instance URL and provide an admin token via an environment variable (or configure `tokenEnv`):

```json
{
  "url": "http://127.0.0.1:8080",
  "tokenEnv": "OPENWEBUI_TOKEN"
}
```

```sh
export OPENWEBUI_TOKEN='<open-webui admin token>'
rpi --webui=openwebui
```

- Installing or updating the managed Pipe requires administrator privileges.
- Subsequent launches with the same settings can reuse `.rpi/webui/.state/openwebui.json`.
- `url` is the address rpi uses to access Open WebUI; `adapter.url` is the address the Open WebUI backend uses to access rpi. When Open WebUI runs in Docker, set `adapter.url` to an address reachable from the container.
- `adapter.bind` defaults to `127.0.0.1:5234`; when using a wildcard bind (such as `0.0.0.0`), you must explicitly provide a reachable `adapter.url`.

## Configuration Fields and Limitations

| Field | Description |
| --- | --- |
| `url` | Address rpi uses to access Open WebUI |
| `tokenEnv` | Name of the environment variable holding the admin token |
| `adapter.bind` | ACP bridge listen address; default `127.0.0.1:5234` |
| `adapter.url` | Address the Open WebUI backend uses to reach the rpi adapter |
| `permissions` | `ask` (default), `deny`, or `bypass` |

- Requires native rpi with a configured model and `rpi-acp` installed as well.
- Permission settings only affect permission requests initiated by the Agent; client capabilities still depend on the Open WebUI and adapter versions.
- Testing: `cargo test --locked -p rpi-ui-adapter`; see the package's Chinese README for Docker and full configuration examples.

## Related Links

- [UI and Services guide](/en/extensions/guides/frontends#rpi-ui-adapter)
- [rpi-acp (ACP protocol and sessions)](/en/extensions/packages/rpi-acp)
- [rpi-ui-adapter README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ui-adapter/README.md)
- [rpi-ui-adapter source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter)
- [crates.io: rpi-ui-adapter](https://crates.io/crates/rpi-ui-adapter)
- [GitHub Release: rpi-ui-adapter-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ui-adapter-v0.1.6)
- [Extension catalog](/en/extensions/catalog)

