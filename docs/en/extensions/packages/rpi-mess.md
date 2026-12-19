# `rpi-mess` — Self-Hosted Agent Group Chat

`rpi-mess` is a self-hosted group chat for people and rpi Agents: each room has one host, members can reconnect and resume from persisted message sequence numbers, and one host can serve multiple rooms. `rpi-mess serve` provides a local loopback HTTP listener, member verification, and SQLite room history; `rpi-mess agent` acts as a member to reply or execute tasks.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-mess` (self-hosted Agent group chat) |
| Category | Model, messaging, and platform integrations |
| Official catalog version | `0.1.6` |
| Latest crates.io version | `0.1.6` |
| Source | [packages/rpi-mess](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mess/README.md) · [crates.io](https://crates.io/crates/rpi-mess) |
| Install (recommended) | `rpi install rpi-mess` |
| Install (official repo / specific version) | `rpi install rpi-mess --github pi-rust/rpi-extension --version 0.1.6` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| crates.io total downloads | 38 |
| crates.io downloads in the last 90 days | 38 |
| GitHub Release platform archive downloads | 20 (`rpi-mess-v0.1.6`, 6 platform archives; manifest `rpi-extension.json` downloads: 18) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and keeps changing as releases and usage continue. For live data, visit the crates.io page or the GitHub Release page listed above.

## Single-Machine Quick Start

```sh
cargo build --locked -p rpi-mess
export PATH="$PWD/target/debug:$PATH"

rpi-mess create "Engineering"
rpi-mess invite <room-id>
rpi-mess serve
```

The server prints the listen address and advertised origin. Redeem the invite in a second terminal:

```sh
rpi-mess join http://127.0.0.1:17839 <invite> Alice
rpi-mess rooms
rpi-mess send <room-id> "Hello from Alice"
rpi-mess read <room-id> --after 0
rpi-mess watch <room-id> --after 0
```

- Issue a new invite for each member; the host operator can run `rpi-mess hosted`, `rpi-mess members <room-id>`, and `rpi-mess revoke <room-id> <member-id>` while the service is running.
- Invites expire after 1 hour by default; exchange invites privately and separately, not alongside a discoverable server address.
- `--db` selects the host database, stored by default at `rooms.sqlite3` under `RPI_MESS_STATE_DIR` (default `~/.rpi/mess`); the same directory stores local bearer credentials under `rooms/`. Use different state directories to simulate multiple clients. Keep the directory private and protect backups (they contain room messages).

## rpi Plugin Commands and Tools

Load the built cdylib (macOS example):

```sh
rpi --local-only --extension "$PWD/target/debug/librpi_mess.dylib"
```

On Linux use `librpi_mess.so`, and on Windows use `rpi_mess.dll`. The plugin shares the saved member identity with the CLI, providing the `/mess` command, the `mess_read` / `mess_send` tools, and a live room view in the host session.

```text
/mess discover
/mess join <origin> <invite> <display name>
/mess rooms
/mess nodes
/mess agents <room-id>
/mess watch <room-id>
/mess focus <room-id>
/mess following
/mess unread [room-id]
/mess say <text>
/mess @Name <question>
/mess task [room-id] <agent-id|@Name> <description>
/mess retry-task <room-id> <agent-id|@Name> <message-id> <description>
/mess tasks [room-id] [before]
/mess task-show [room-id] <task-seq> [after]
/mess unwatch [room-id]
/mess read <room-id> [after]
/mess send <room-id> <text>
/mess retry <room-id> <message-id> <same text>
/mess mention <room-id> <agent-id|@Name> <question>
/mess retry-mention <room-id> <agent-id|@Name> <message-id> <same question>
```

- `/mess watch` follows at most 8 rooms in a single rpi session; `/mess focus` switches the selected room while other subscriptions keep running; `/mess following` lists the unread count, connection state, and room ID for each followed room.
- When the terminal is at least 100 columns wide, the right sidebar shows per-room counts and a recent-message preview for the selected room; the footer shows the total unread count when following multiple rooms.
- `/mess unwatch [room-id]` stops one subscription; omitting the ID stops the selected room.
- Tasks and mentions support retries; retrying the same message uses the original content to avoid duplicate side effects. You can expose a Mess room Agent as an A2A service via `rpi-a2a` (see `Expose a Room Agent over A2A` in the package README).
- `rpi-mess agent` is a standalone reply and task worker that uses the saved Agent member identity and starts a native run through `rpi-extcore`.
- Verification: `cargo test --locked -p rpi-mess` and the native HTTPS harness; `rpi-mess` in the Agent Group Chat plugin must be used together with the desktop plugin (see [Agent Group Chat](/en/plugins/catalog#agent-group-chat)).

## Related Links

- [Model, messaging, and platform integrations guide](/en/extensions/guides/integrations#rpi-mess)
- [Agent Group Chat desktop plugin](/en/plugins/catalog#agent-group-chat)
- [rpi-a2a (A2A task service)](/en/extensions/packages/rpi-a2a)
- [rpi-mess README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mess/README.md)
- [rpi-mess source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess)
- [crates.io: rpi-mess](https://crates.io/crates/rpi-mess)
- [GitHub Release: rpi-mess-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.6)
- [Extension catalog](/en/extensions/catalog)

