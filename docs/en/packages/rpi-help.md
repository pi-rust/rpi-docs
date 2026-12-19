# rpi-help Ecosystem Help Assistant

`rpi-help` answers questions about using, developing, publishing, and troubleshooting the rpi ecosystem:

- rpi and the SDK
- Native extensions (rpi-extension)
- Agent Packages and Skills
- WorkrPi desktop and mobile
- Nodes and desktop plugins

The package stores official docs, skill documentation, the tool catalog, the plugin manifest, and a source index pinned to fixed commits, so it can be consulted offline. At runtime it uses the host's `read`, `docs`, and `bash` tools; the distribution is a universal ZIP and is not tied to any specific platform.

## Installation and Running

Install from local source in the repository root and start it (when starting, switch to the workspace you actually want to inspect):

```sh
rpi package install rpi-help --path "$PWD/packages/rpi-help" --scope global --version 0.1.0
rpi run package rpi-help
```

`rpi run package` provides JSONL RPC. Clients can ask questions directly in chat or invoke a command in the package:

```text
/rpi-help {"question":"Where does WorkrPi manage desktop plugins?"}
```

Try it with the repository's terminal client:

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"How do I check whether an extension has been loaded by a session?"}'
```

In WorkrPi, select the primary package `rpi-help` in Resource Configuration, then start a new conversation and ask questions.

## Package Contents

```text
packages/rpi-help/
├── rpi-package.json              # Agent manifest: instructions, tools, and commands
├── rpi-package.catalog.json      # Website catalog listing info
├── instructions/SYSTEM.md        # Persistent instructions
├── commands/rpi-help.md          # /rpi-help prompt template
└── skills/rpi-help/
    ├── SKILL.md
    └── references/
        ├── SOURCES.md            # Source and reference index
        ├── HELP.md               # Help material
        └── TOOLS.md              # Tool catalog
```

| Setting | Contents |
| --- | --- |
| Tools | `read`, `docs`, `bash` |
| Command | `rpi-help` (`question` string argument, empty by default) |
| Version | `0.1.0` |

## Maintaining the Reference Material

The package contains snapshots of the upstream repositories. Update steps:

1. Update `origin/main` in the upstream checkouts.
2. Run the sync script, which reads Git objects and updates `references/upstream` and each repository index:

```sh
python3 scripts/sync_help_reference.py --workspace /path/to/rpi-projects
```

The build uses the snapshots already saved in the repository directly. For the reference inventory, see [SOURCES.md](https://github.com/pi-rust/rpi-package/blob/main/packages/rpi-help/skills/rpi-help/references/SOURCES.md).

## Building and Publishing

```sh
python3 scripts/build_package.py rpi-help --out dist/rpi-help
```

Pushing the `rpi-help-v0.1.0` tag triggers a public release. After release, install by package name:

```sh
rpi package install rpi-help
```
