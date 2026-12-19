# `rpi-web` — Browser Workspace (Preview)

`rpi-web` is rpi's browser workspace: open projects and sessions in a browser, stream replies, answer tool approvals, and inspect files and Git diffs. It supports both a native extension entry point and a standalone executable; the current release line is the `0.2.x-preview` preview.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-web` (browser workspace (preview)) |
| Category | Terminal, UI & service entry points |
| Official catalog version | `0.2.4-preview` |
| Latest crates.io version | `0.2.0` |
| Source | [packages/rpi-web](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-web/README.md) · [crates.io](https://crates.io/crates/rpi-web) |
| Installation (recommended) | `rpi install rpi-web` |
| Installation (official repo / specific version) | `rpi install rpi-web --github pi-rust/rpi-extension --version 0.2.4-preview` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 956 |
| crates.io downloads (last 90 days) | 956 |
| GitHub Release platform archive downloads | 25 (`rpi-web-v0.2.4-preview`, 12 platform archives; manifest `rpi-extension.json` downloads 20) |
| Release published | 2026-12-15 |
| Statistics as of | 2026-12-20 |

> Version note: the latest version on crates.io is `0.2.0`, while the version currently recorded in the official catalog is `0.2.4-preview`, and the prebuilt Release (`rpi-web-v0.2.4-preview`) corresponds to the catalog version. To install a pinned version, use `--version 0.2.4-preview`; without `--github`, `rpi install rpi-web` resolves the latest stable version from crates.io.

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Key Capabilities

- **Projects and sessions**: multi-project sidebar, session search (Ctrl/Cmd+K), pinning, tags, archiving, and recent sessions; the session list shows states such as "abnormally interrupted / pending recovery".
- **Streaming conversation**: text, thinking, and tool results stream in real time; queue follow-ups while running, with edit, cancel, and "Send now" (steering); after a failure, interruption, or manual stop, a "Continue" button appears (uses native resume when `resume_pending` is present, otherwise sends a continue instruction).
- **Timeline navigation**: the small timeline on the left shows up to 10 user-question tick marks, supporting click-to-jump and drag-to-browse; questions not loaded open a read-only history window inside the main conversation (initially 48 entries, with forward/backward paging), and "Back to latest message" exits the history view.
- **Interactive cards**: question cards and permission approval cards occupy the input area directly, supporting single choice, multiple choice, free text, cancel, and submit; long context scrolls within the card with a live countdown.
- **Dedicated result cards**: the Todo card merges consecutive updates and preserves overall table progress (e.g., `6/7 completed`); the `delegate_task` sub-agent report card shows task, status, turns, and Markdown report; the `ask_user` Q&A card shows questions, options, and answers in read-only form.
- **File panel**: project file tree, changes (staged/unstaged diffs), related files (files touched by this session's `read`/`write`/`edit`, up to 200 entries); read-only preview and download.
- **Language and appearance**: English / Simplified Chinese; light/dark themes with system theme following; native/mapped tool names toggle, long command collapsing, and historical run duration (`Worked for …`) display.
- **Shared Host / local Host**: can join a macOS native Host area via `hostArea`, or configure `localHostSocket` on Unix so all Web sessions share a local Host v1 daemon.

## Installation and Launch

```sh
rpi install rpi-web
rpi --webserver=init    # Create .rpi/web.json in the current project
rpi --webserver         # Default http://127.0.0.1:3030
```

- `--webserver` is the recommended entry point in 0.1.7+, and `--web` is a compatible alias; both share `.rpi/web.json`, and the same invocation cannot pass different values to the two names.
- One-off listen overrides: `rpi --webserver --port 3031 --bind 0.0.0.0`.
- Use an explicit config: `rpi --webserver=/absolute/path/to/web.json`; help: `rpi --webserver=help`.
- When installed as a native extension, frontend assets are embedded in the library, so no Node.js or external assets directory is needed.

When used as a WorkrPi desktop attachment, select "Open Current Session in rpi-web" under "Settings → Work Collaboration → rpi-web" in WorkrPi; the desktop provides a private node connection, trusted domain, and browser login. Closing the Web UI does not stop the desktop session; to let the browser send messages, save a Web sharing password and set `RPI_WORK_WEB_ALLOW_PROMPTS=1` in a supported environment, with a 16 KiB text limit.

## Configuration Fields and Launch Options

Configuration read order: built-in defaults → `~/.rpi/agent/web.json` → the launch project's `.rpi/web.json` → command-line arguments. JSON paths are relative to the directory containing the configuration file; unknown fields or invalid JSON cause startup to fail.

| Option / field | Default | Description |
| --- | --- | --- |
| `--project` / `project` | Current directory | Default project directory; `--project PATH` looks for `.rpi/web.json` starting from that directory |
| `--add-project` / `projects` | — | Add existing project directories (repeatable) |
| `--projects-root` / `projectsRoot` | `projects/` next to the registry | Managed root directory for projects created or added in the browser |
| `--rpi-bin` / `rpiBin` | `rpi` on PATH | Native host executable; an absolute path is recommended in deployments |
| `--assets` / `assets` | Embedded frontend | External frontend directory (must contain `index.html` and a nested `assets/` directory) |
| `--bind` / `bind` | `127.0.0.1` | Listen address; `0.0.0.0` allows LAN or container access |
| `--port` / `port` | `3030` | Listen port; command line overrides config file; `0` uses a system-assigned port |
| `--registry` / `registry` | `~/.rpi-web/sessions.json` | Session index, titles, pinning, and archive state |
| `--session-dir` / `sessionDir` | Host default directory | Native conversation record directory |
| `allowedHosts` | `127.0.0.1:port, localhost:port` | Allowed Host values (including actual port, no scheme/path) |
| `hostArea` | `false` | `true` joins the native default area; a string joins the named area |
| `localHostSocket` | — | On Unix, connect to the socket of an already running rpi local Host v1 daemon; mutually exclusive with `hostArea` |

Environment variables:

| Variable | Purpose |
| --- | --- |
| `RPI_WEB_PASSWORD` | Workspace access password (independent of model API keys) |
| `RPI_WEB_ALLOWED_HOSTS` | Overrides `allowedHosts` in JSON; comma-separated Host values |
| `RPI_WORK_WEB_ALLOW_PROMPTS=1` | Allow the browser to send messages in WorkrPi attachment mode |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`, etc. | Model credentials for the native host |

Model credentials and the Web login password are two separate things: model credentials authorize model requests, while the Web password protects workspace access.

## LAN, Reverse Proxy, and Standalone Deployment

```sh
export RPI_WEB_PASSWORD='replace-with-a-long-password'
export RPI_WEB_ALLOWED_HOSTS='192.168.1.10:3030,127.0.0.1:3030,localhost:3030'
rpi-web --project /work/my-project --rpi-bin /path/to/rpi --bind 0.0.0.0 --port 3030
```

- For public access, place it behind an HTTPS reverse proxy: add the public domain to `allowedHosts`, preserve the browser Host header, set `X-Forwarded-Proto: https`, and disable SSE response buffering.
- Standalone executables are available from GitHub Releases `rpi-web-standalone-*` archives (Windows x64, Linux GNU x64/ARM64, Linux musl x64, macOS Intel/Apple Silicon). Archives include the complete `assets/`; place `rpi` alongside it or specify it with `--rpi-bin`. Prebuilt deployment does not require Rust or Node.js, and Git features require Git on the service process's PATH.
- The musl extension requires an rpi with a musl host; GNU and musl libraries are not interchangeable; each chat session runs its own native RPC subprocess.
- Environment variables are read at startup, so restart after changing them; the program does not load `.env` automatically.

## Persistence, Upgrades, and Troubleshooting

- The registry stores session IDs, titles, pinning, and archive state (a custom registry uses a sibling `.rpi-project-catalogs` directory to store project directories).
- Source files remain in each project directory; native conversation records are stored by the host in the native session directory or the location specified by `--session-dir`.
- Before upgrading, let active tasks finish, back up the registry, session directory, project and model configuration, stop the service, replace the executable and matching `assets/`, keep the project, index, session directory, and service user unchanged, then restart.
- After restarting, saved sessions may appear offline; select a session to reopen it.
- Settings use an update manifest cache of up to 30 minutes; **Check now** requests a fresh manifest, and checks after proxy changes use the new settings.

| Symptom | Check |
| --- | --- |
| `rpi --webserver` enters terminal chat | Whether `rpi-web` is installed and rpi restarted; 0.1.7+ uses `--webserver`, older versions use `--web` |
| Blank page or asset 404 | Whether `--assets` contains `index.html` and nested `assets/`, and whether the complete frontend package is updated |
| LAN access denied | Bind address, port connectivity, and the host and port in `RPI_WEB_ALLOWED_HOSTS` |
| Login succeeds but model calls fail | Model credentials are independent of the Web password; check the service user's credentials and the selected model |
| History missing | Whether the registry, native session directory, project path, and service user remained unchanged |
| Cannot add an existing folder | Directories added in the browser must be inside `--projects-root`; use `--add-project` for other directories |

## Related Links

- [UI, Services & Remote Entry Points guide](/en/extensions/guides/frontends#rpi-web)
- [WorkrPi access via browser](/en/workrpi/desktop/collaboration#accessing-from-a-browser)
- [rpi-http (API-only HTTP/SSE)](/en/extensions/packages/rpi-http)
- [rpi-web README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-web/README.md)
- [rpi-web source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web)
- [crates.io: rpi-web](https://crates.io/crates/rpi-web)
- [GitHub Release: rpi-web-v0.2.4-preview](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-web-v0.2.4-preview)
- [Extension catalog](/en/extensions/catalog)

