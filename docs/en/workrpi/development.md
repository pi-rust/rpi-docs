# Building WorkrPi from Source

This page is for readers who want to contribute to WorkrPi development, packaging, or local verification. For everyday use, start with [Installation and Getting Started](./getting-started.md).

## Repository structure

| Module | Description |
| --- | --- |
| `apps/work-desktop` | Native desktop workbench, using a separate Cargo workspace |
| `apps/work-mobile` | Flutter mobile app (Android / iOS) |
| `apps/work-cli` | `rpi-work` command line and headless node entry point |
| `crates/client/work-client`, `work-viewmodel` | Shared client, session projection, transcript, and theme contracts |
| `crates/node/work-node-runtime`, `work-node-service`, `work-node-host` | Node data, agent execution, and authenticated transport |
| `crates/transport/work-pair-bridge` | Cross-network pairing and forwarding service |
| `crates/foundation/work-plugin-api` | Desktop plugin API |
| `docs/` | Design, architecture, guides, and acceptance records |

## Starting the desktop app

In the repository root:

```sh
# Detect rpi and open the local workspace
task desktop

# Open layout samples
task desktop -- --sample

# Connect to an existing node
task desktop -- --connect http://127.0.0.1:13031

# If Task is not installed
cargo run --locked --manifest-path apps/work-desktop/Cargo.toml
```

The authentication password is provided through the `RPI_WORK_PASSWORD` environment variable or `.env.local`.

### Platform requirements

- **macOS**: Uses `runtime_shaders` and supports Command Line Tools. Packaging reads the minimum system version and generates `dist/WorkrPi.app` with a Finder icon and ad hoc signature.
- **Ubuntu 24.04**: Requires a Vulkan driver at runtime.
- **Windows release builds**: Require the Windows SDK `fxc.exe`.
- **Linux runtime**: A Chinese-language interface requires system CJK fonts (such as `fonts-noto-cjk`).

macOS packaging example:

```sh
cargo build --manifest-path apps/work-desktop/Cargo.toml --release --locked
bash apps/work-desktop/bundle-macos.sh apps/work-desktop/target/release/work-desktop
open 'dist/WorkrPi.app'
```

Set `WORKRPI_MACOS_SIGN_IDENTITY` to use a specified keychain certificate; an invalid identity causes packaging to fail.

## Development checks

```sh
cargo fmt --manifest-path apps/work-desktop/Cargo.toml -- --check
cargo test --manifest-path apps/work-desktop/Cargo.toml
cargo clippy --manifest-path apps/work-desktop/Cargo.toml --all-targets -- -D warnings
```

Rust tests and the CLI at the workspace root:

```sh
cargo run --locked -p work-cli --bin rpi-work -- --help
cargo run --locked -p work-cli --bin rpi-work -- projects
cargo run --locked -p work-cli --bin rpi-work -- sessions
cargo run --locked -p work-cli --bin rpi-work -- watch SESSION_ID
```

## Building the mobile app

In `apps/work-mobile`:

```sh
cd apps/work-mobile
flutter pub get
flutter analyze
flutter test
flutter run -d DEVICE_ID
```

Recommended toolchain:

- Flutter 3.50.1
- Dart 3.14
- JDK 21
- Android SDK 36
- NDK 28.2.13676358
- iOS requires full Xcode, the iOS SDK, and device signing

Cross-network roaming also requires building the EasyTier Android native library first:

```sh
bash scripts/ci/build-easytier-android.sh
```

Debug builds without roaming can still connect directly. When syncing the upstream `rpi-node` connection module and Dart bindings, run:

```sh
python3 scripts/ci/sync-rpi-node.py --source ../rpi-extension --update
```

## Local data and storage

Both development builds and official installations use the WorkrPi directory under the user's home directory:

- `config/`: settings, connections, drafts, reading positions, plugins
- `data/node/`: projects, sessions, resource copies, sharing
- `runtime/`: managed rpi host versions
- `cache/updates/`: update files

For testing, you can point `RPI_WORK_HOME` to a temporary directory to isolate configuration and data. The headless regression script uses temporary directories, random loopback ports, and protocol fixtures, and does not touch production data.

## Extension and plugin development

- **WorkrPi desktop plugins**: A TAR archive + `plugin.json`, which can combine interface panels, Packages, skills, and prebuilt extensions. See [Desktop Plugin Development](/en/plugins/authoring).
- **rpi native extensions**: Written in Rust using the `rpi-plugin-sdk` ABI. See [Extension Authoring](/en/extensions/authoring).
- **Agent Packages**: Combine persistent instructions, skills, extensions, and prompt commands. See [Agent Packages](/en/packages/).

## Architecture and further documentation

The repository keeps complete design and acceptance records, suitable for understanding the implementation in depth:

- [Architecture Overview](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/overview.md)
- [Transport Architecture](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/transport.md)
- [Realtime Channel, Receipts, and Reconnect Recovery](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/realtime.md)
- [Native Resources and Source Services](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/resources.md)
- [Plugin Archive Specification](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md)
- [Development Standards](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/development-standards.zh-CN.md)
- [Builds and Platform Artifacts](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/ci-builds.zh-CN.md)
- [Documentation Navigation](https://github.com/pi-rust/rpi-work/blob/main/docs/README.zh-CN.md)

## Contribution tips

- Run format checks, relevant tests, and Clippy before committing code.
- Changes involving Web, Android, or UI should describe the verification platforms and uncovered edge cases.
- Do not commit node passwords, model keys, signing materials, or private keys to repositories.
- Historical design, review, and archived documents only reflect the state at the time; use `docs/guides/` as the authoritative usage reference.
