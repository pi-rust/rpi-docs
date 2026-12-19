# `rpi-tui` — Terminal Frontend

`rpi-tui` is the recommended terminal frontend for driving native `rpi --mode rpc` sessions. It handles the editor, input loop, completion, and rendering, while the Agent, tools, permissions, and conversation records remain owned by the native RPC host, sharing `rpi-extcore`'s session and event services with Web and ACP.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-tui` (terminal frontend) |
| Category | Terminal, UI & service entry points |
| Official catalog version | `0.24.4` |
| Latest crates.io version | `1.4.0` |
| Source | [packages/rpi-tui](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-tui/README.md) · [crates.io](https://crates.io/crates/rpi-tui) |
| Installation (recommended) | `rpi install rpi-tui` |
| Installation (official repo / specific version) | `rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4` |
| Official build platforms | 5: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 3,216 |
| crates.io downloads (last 90 days) | 2,866 |
| GitHub Release platform archive downloads | 60 (`rpi-tui-v0.24.4`, 5 platform archives; manifest `rpi-extension.json` downloads 69) |
| Release published | 2026-12-15 |
| Statistics as of | 2026-12-20 |

> Version note: the latest version on crates.io is `1.4.0`, while the version currently recorded in the official catalog is `0.24.4`; the prebuilt Release (`rpi-tui-v0.24.4`) corresponds to the catalog version. To install a pinned version, use `--version 0.24.4`; without `--github`, `rpi install rpi-tui` resolves the latest stable version from crates.io.

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Key Capabilities

- **Recommended interactive interface**: after installing once, run `rpi` in a project directory to use `rpi-tui`; `rpi --native-tui` falls back to the built-in interface for a single launch.
- **Session resume and selection**: `--resume` opens the session picker for the current project, with Tab switching between the project and all workspaces; within an active session, `/session` and `/resume ID` switch sessions.
- **Forking and naming**: `/clone` copies the current branch, `/fork ID` creates a new session from a specified entry; `/name TITLE` names the current session, and `--fork` together with `--fork-entry` and `--fork-position at|before` precisely controls the branch boundary.
- **Message queue and draft recovery**: while running, Enter sends steering and Alt+Enter sends a follow-up; `/queue` views pending messages, and `/dequeue` retrieves drafts without interrupting the current run. Switching sessions or cancelling a run preserves unsent drafts and images.
- **Attachments and `@FILE`**: startup arguments support file references such as `@notes.md`, attaching UTF-8 text and images to the first turn; pasted images and GIF/WebP preservation are supported (when the host declares `gif-webp-v1`).
- **Model and thinking level**: `Ctrl+L` opens the model picker; `/model` (alias `/m`) and `/thinking` (alias `/think`) adjust the model and thinking level.
- **Editing experience**: `Ctrl+G` edits the draft with `RPI_EXTERNAL_EDITOR`, `VISUAL`, or `EDITOR`; `Ctrl+Shift+F` or `/find QUERY` searches the currently loaded conversation; `/hotkeys` shows the active shortcuts, and `/hotkeys extended` lists extension shortcuts.
- **Terminal and scripting capabilities**: supports both regular (terminal scrollback) and fullscreen TUI modes; `--tui-footer` controls footer display (`full`, `context`, `hidden`, `auto`); on Unix, `Ctrl+Z` hands the terminal back to the shell, and `fg` returns to the original session and draft.
- **Shared host and remote**: on Unix, connect to a local Host via `--host-socket`; on macOS, connect to a native Host area via `--host-area`; `--connect HOST:PORT` runs a single session as a TCP client of `rpi-server`.
- **Precise resource selection**: standalone `rpi-tui` supports `--resource-config FILE` and `--session-id ID --resource-transition FILE`, with the host validating the exact startup configuration and resource transition.

## Launch Methods and Common Options

```sh
# Install and launch
rpi install rpi-tui
rpi

# Run from source (requires a configured model and rpi)
cargo build --locked --manifest-path packages/rpi-tui/Cargo.toml
./target/debug/rpi-tui --rpi /path/to/rpi
```

| Option | Description |
| --- | --- |
| `--rpi PATH` | Specify the native `rpi` executable; defaults to `rpi` on PATH |
| `--resume` | Select a saved session for the current project |
| `--continue` | Open the most recent session with content (or the most recent empty session if none) |
| `--session-id ID` | Open the specified native session (may be outside the TUI index) |
| `--session-dir DIR` | Override the native conversation record directory |
| `--registry PATH` | Override the TUI session index (default `~/.rpi-tui/sessions.json`; one writer per index) |
| `--session` / `--fork` | Accept a native ID, unique prefix or filename fragment, or native conversation file path |
| `--fork-entry ID`, `--fork-position at` | Fork before/after the specified message |
| `--name TITLE`, `--no-session`, `--mini` | Name the initial session / use an in-memory session and temporary index |
| `--tui-mode regular|fullscreen` | Choose terminal scrollback or default fullscreen mode |
| `--timeout`, `--stream-idle-timeout` | Total model request deadline and response byte interval |
| `--thinking`, `--system-prompt`, `--append-system-prompt`, `--base-url` | Startup configuration passed to the local RPC subprocess |
| `--tui-footer full|context|hidden|auto` | Control footer contents |
| `--host-socket PATH`, `--host-area NAME`, `--connect HOST:PORT` | Connect to a local Host, macOS Host area, or `rpi-server` client |
| `--resource-config FILE`, `--session-id ID --resource-transition FILE` | Use precise resource selection or resource transition when running standalone |

When loaded as a native extension:

```sh
rpi --extension /path/to/librpi_tui_extension.dylib --tui
rpi --extension /path/to/librpi_tui_extension.dylib --tui=resume
```

The plugin form supports `--tui=resume`, `--tui=help`, and `--tui-screen=regular`, reuses the `rpi` executable that loaded it, and passes model, provider, session directory, and resource discovery arguments to the RPC subprocess.

## Common Commands and Shortcuts

| Command / shortcut | Action |
| --- | --- |
| `/session`, `/resume ID` | Open the session picker / open a session of the current project by full ID |
| `/new`, `/clear` | Create a new session while preserving the original conversation record; system messages and configuration are retained according to the current storage mode |
| `/clone`, `/fork ID` | Copy the current branch / fork a new session from a specified entry |
| `/name TITLE` | Name the current session |
| `/model`, `/thinking` (`/m`, `/think`) | Switch model / thinking level |
| `/queue`, `/dequeue` | View pending messages / retrieve pending drafts without interrupting the current run |
| `/find QUERY` | Search the currently loaded conversation record |
| `/hotkeys [extended]` | Show active shortcuts or extension shortcuts |
| `/abort`, `Esc` | Cancel the current run and restore unconsumed prompts and attachments |
| Enter / Alt+Enter | Submit a message / send directly during the current run (steering and follow-up per host capabilities) |
| `Ctrl+L` | Open the model picker panel |
| `Ctrl+G` | Edit the current draft in an external editor |
| `Ctrl+Shift+F` | Search the loaded conversation record |
| `Ctrl+Z` | On Unix, hand the terminal back to the shell; `fg` returns to the original session |

## Installation and Runtime Notes

- Use a host version that supports workspace handoff; the official smoke tests use the matching version of the `rpi` source.
- The extension entry point and the standalone binary share the same frontend implementation; local sessions use the startup appearance, editor padding, and completion line-count settings from the project's trusted `.rpi/settings.json`.
- Startup prompts are sent in argument order: for example, `rpi-tui @notes.md "Review the notes" "List the next steps"` sends two consecutive requests; `Esc` cancels the current run and discards startup prompts that have not yet been sent.
- The terminal logo uses colored terminal cells in Apple Terminal, iTerm2, SSH, and Mosh to avoid gaps between block characters.

## Limitations and Compatibility

- **Single-writer index**: the default TUI session index allows only one writer; another local window can use a private temporary index, and its conversation can still be discovered in native storage.
- **Prompt limits**: ordered RPC prompts typically support 32 KiB of text and 4 images; local hosts declaring `promptImageBatch: "v1"` can accept up to 63 small images. Limits per image are 1 MiB, 2 MiB total, 2000 pixels per side, and 16 million total pixels. Older hosts and remote sessions retain the 4-image limit.
- **`--mini` limitations**: uses an in-memory native session and temporary index, with a read-only session picker; the host disallows import, fork, and export.
- **Remote sessions**: `--connect` uses the server's startup settings; the client requests session cleanup on exit, and the server may retain the session if the connection is lost.
- **Precise resource mode**: supported only by standalone `rpi-tui`; the native policy reserves precise startup for RPC subprocesses and refuses to load plugins that take exclusive stdio in a precise resource profile.
- If the frontend index cannot be opened, automatic startup preserves the index and falls back to the built-in terminal without damaging existing sessions.

## Related Links

- [WorkrPi Terminal and ACP guide](/en/extensions/guides/frontends#rpi-tui)
- [rpi terminal usage guide](/en/rpi/guide)
- [rpi-server and remote connections](/en/extensions/packages/rpi-server)
- [rpi resource management (install and update)](/en/rpi/resources)
- [rpi-tui README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-tui/README.md)
- [rpi-tui source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui)
- [crates.io: rpi-tui](https://crates.io/crates/rpi-tui)
- [GitHub Release: rpi-tui-v0.24.4](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-tui-v0.24.4)
- [Extension catalog](/en/extensions/catalog)

