---
title: "Install and Manage rpi Resources"
description: "Install, import and remove native extensions, skills and Agent Packages. Compare project and global scopes and check what a session actually loaded."
---

# Resource Management

Resources in rpi include extensions, Agent Packages, skills, prompt templates, and themes. This page explains how to install, import, update, and remove them.

## Resource Locations

| Scope | Root Directory | Contents |
| --- | --- | --- |
| Project | `<project>/.rpi/` | `extensions/`, `packages/NAME/`, `skills/NAME`, `prompts/`, `themes/`, `packages.json` |
| Global | `~/.rpi/agent/` (or `RPI_CODING_AGENT_DIR`) | Same structure as project level |

- Project resources take precedence when a project resource and a global resource share a name.
- Snapshots produced by `rpi import` and `rpi install` are **immutable copies**.
- Resource changes only affect subsequent launches; they do not modify running sessions or already selected resources.
- Each scope has a `.resource-lease` OS advisory lock: hosts hold a shared read lease, and modifying operations hold an exclusive lock. If a local host (desktop or headless node) already uses the same data directory, exit that host before installing or updating.

## Installing Published Extensions

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

Restart rpi and enter `/todos`. See the [extension catalog](/en/extensions/catalog) for other install commands.

`rpi install NAME` recognizes both published Agent Packages and Rust extensions:

- When releases match on both sides, use `--kind extension` or `--kind package` to specify one.
- `--build`, `--path`, `--github`, `--cdn`, and `--force` go directly to the Rust extension installation flow.
- If the target version is already installed, it prompts and skips; reinstalling the same version or downgrading requires `--force`.

### Prebuilt Installation Flow

1. `--github` selects the repository directly. Otherwise the installer normally resolves the version and `repository` via crates.io. Prebuilt `rpi-tui` installs default to the official extension repository.
2. `--version` pins an exact release. Automatic selection considers stable releases, so specify preview versions explicitly.
3. Read `rpi-extension.json` from the `<package-name>-v<version>` release.
4. Match the prebuilt artifact for the current target triple and verify:
   - Archive size and SHA-256
   - SHA-256 of the extracted library file
   - Platform architecture
   - Declared SDK ABI
5. Write to the global extensions directory and record version, repository, target platform, source commit, SDK ABI, and checksums.

When creating a release, upload the archives for the declared platforms first and the manifest last. A missing manifest, missing platform, or failed verification fails installation immediately, without automatically compiling or selecting another version.

Installed dynamic libraries live in `~/.rpi/agent/extensions` (or the directory specified by `RPI_CODING_AGENT_DIR`) and load on the next rpi start.

### Specifying a Repository and Version

```sh
rpi install my-extension --github owner/repo --version 1.2.3
rpi install my-extension --github https://github.com/owner/repo
```

An explicit repository does not depend on crates.io; when the version is omitted, it only considers `<package-name>-v<version>` tags in that repository and selects the latest stable version, rather than the repository's global latest release. Later `--force` reinstalls and updates preserve the source.

The extension catalog repository has moved to `pi-rust/rpi-extension` (formerly `pi-rust/rpi-package`). Installations from the old source can still be upgraded; version discovery follows the migration and rewrites the source, while old versions and their CDN prefixes remain available.

### Runtime Sidecar Files

Some extensions ship runtime files alongside the library file, such as the Node worker process `runtime/main.mjs`:

- A `runtime-assets.json` at the archive root lists the path, size, and SHA-256 of each file.
- The installer verifies all content in memory first, then writes it transactionally together with the library file.
- Paths must be relative plain ASCII paths and must not contain `..`, hidden components, `node_modules`, native library extensions, or Windows device names.
- Individual files ≤ 128 MiB, total expanded size ≤ 256 MiB, and archive entries ≤ 128.
- Upgrades replace these files; uninstalling cleans up directories that become empty as a result.
- Before publishing an extension with sidecar files, upgrade rpi first: older rpi versions will install only the library file without rejecting the package.

### Building from Source

```sh
rpi install rpi-todo --build --version 0.3.7
rpi install my-extension --path ../my-rpi-extension --force
```

When local development changes code without bumping the version, reinstall with `--force`.

## Developing Extensions

In the extension project directory:

```sh
rpi dev
rpi dev --package my-extension    # multi-extension workspace
rpi dev-local                     # isolated mode: does not load global extensions, debugs only the current extension
```

`rpi dev` automatically detects the Cargo `cdylib`, compiles it on first run, and loads versioned artifacts from `.rpi/extensions/.dev`. Source changes trigger recompilation and hot reload; a manual `/reload` also recompiles first. A failed build keeps the currently loaded version.

### Project-Local Extension Packages

Pin an extension to a project (located in `.rpi/packages/<name>/`):

```sh
rpi package link --path ../my-extension --package my-extension
rpi package list
rpi package unlink my-extension
```

Project packages are trusted local Rust dynamic libraries, not npm / Node Pi packages. Global installation still uses `rpi install`. See the [extension authoring guide](/en/extensions/authoring) for the full template.

## Updating and Uninstalling Extensions

Update one extension with `rpi extension update rpi-todo`. Append `--cdn https://assets.bigfisharc.cn` to use the official mirror. To uninstall, run `rpi uninstall rpi-todo`.

- `rpi extension update` covers project-linked extensions and global registry / prebuilt extensions.
- `--cdn` only affects prebuilt archives; the manifest is still fetched from GitHub, and it does not affect project-linked or Cargo-built extensions.
- Updates preserve the original Cargo build backend or explicit GitHub source; global development extensions installed via `--path` are not included in automatic updates.
- The older `rpi package update [name]` command remains compatible, but `rpi extension update` is recommended.

## Installing Skills

### Installing from the Official Skill Library

```sh
rpi install rust-borrow-triage --kind skill --version 0.1.7 --scope project
rpi skill inspect rust-borrow-triage --scope project
```

The [v0.1.7 collection](https://github.com/pi-rust/rpi-skills/releases/tag/v0.1.7) aligns manifest, archive and package names. Named installs work with rpi 1.4.0 and 1.5.0. The older v0.1.5 manifests lack the `rpi-skills-` prefix, triggering `invalid Skill index entry`. Import a local directory if you need that exact release.

`--version` selects the collection release. Omitting `--scope project` installs globally. In that case inspect with `--scope global`.

See [skill installation and ZIP verification](/en/skills/#installing-skills).

### Importing Local Skills

```sh
rpi import skill my-skill --path ./my-skill --scope project
```

`--path` points to a directory containing `SKILL.md`. For a global import use `--scope global`.

## Installing Agent Packages

```sh
rpi package install rpi-help --version 0.1.0
```

Manage published package snapshots:

- Update with `rpi package update rpi-help --scope global`.
- Remove with `rpi package uninstall rpi-help --scope global`.
- Check the installed package and version.

```sh
rpi package inspect rpi-help --scope global
rpi package list --scope global
```

- The installer resolves the release, verifies and extracts the archive, validates the agent manifest inside the package, and then publishes it as a global snapshot.
- Updating a published installation checks the existing installation first.
- Updating from a custom release URL requires providing `--manifest` again.
- For specific packages such as `rpi-devflow` and `rpi-help`, see [Agent Packages](/en/packages/).

## Local Import and Snapshots

`rpi import` can import local skill directories, compiled extensions, and extracted Agent Packages offline, without affecting running sessions:

```sh
rpi import skill NAME --path PATH --scope project
rpi import extension NAME --path PATH --scope global
rpi import package NAME --path PATH --scope project
```

All three resource kinds support scoped management commands:

```text
rpi package list --scope project|global
rpi package inspect NAME --scope project|global
rpi package update NAME --path PATH --scope project|global [--version TEXT]
rpi package reinstall NAME --path PATH --scope project|global [--version TEXT]
rpi package remove NAME --scope project|global
rpi package uninstall NAME --scope project|global
rpi package recover --scope project|global
```

Choose either `project` or `global`. Brackets denote optional arguments. For skill and extension snapshots, replace `package` with `skill` or `extension` and use `remove` for removal. Keep the `package` prefix for the `uninstall` alias and the `recover` command. Use `rpi resource list --scope project` to list all project resources.

Key points:

- Names must be portable ASCII identifiers; local version numbers are optional labels.
- `inspect` is read-only and does not run Cargo or open native libraries.
- Unmanaged native files are reported but are not adopted, overwritten, or deleted.
- The recorded file inventory is verified before removal.
- Per-scope or per-request limits: 128 managed resources, 256 KiB of metadata/results, 2048 file inventory entries, depth 32, 64 MiB per file, and 256 MiB total observed.
- Installing the same source, version, and manifest is idempotent; use `update` or `reinstall` to change an installed resource.
- Failures roll back and keep a rollback log; after a crash, a new host refuses to start until `rpi package recover` completes the rollback.

## Per-Session Resource Selection

The CLI loads project `.rpi` and global resources at startup and can narrow the scope with flags:

```sh
rpi --package-only             # load only the current project's resources
rpi --no-extensions            # disable extensions
rpi --no-skills                # skip skills
rpi --no-prompt-templates      # skip prompt templates
rpi --extensions-dir ./target/debug
rpi --tools read,bash,edit,write,docs
```

### Exact Resource Mode

`--resource-config` lets the caller explicitly specify the main package, instruction files, and tool set. Example:

```json
{
  "version": 1,
  "main_package": {
    "name": "demo",
    "scope": "global",
    "instructions": ["prompts/agent-instructions.md"]
  },
  "tools": { "mode": "only", "names": ["read", "echo"] }
}
```

`main_package.scope` accepts `global` or `project`; when omitted, it is treated as project without falling back to global. Instruction files and tool names must actually exist, and missing ones cause startup to fail immediately. Installing resources alone does not automatically select or apply this configuration.

## Troubleshooting

| Symptom | What to Check |
| --- | --- |
| Extension not loaded | Whether it is a `cdylib` for the target platform; whether the SDK ABI is compatible; whether the full error message appears at startup |
| `rpi install` cannot find the package | Whether both a package and an extension exist; specify with `--kind`; use `--github` for custom repositories |
| Upgrade has no effect | An older version lacks sidecar file support; upgrade rpi first; restart after `--extension update` |
| Installation blocked by a held lock | Exit the WorkrPi / headless node using the same data directory, or use a different scope |
| Transaction incomplete | Run `rpi package recover --scope project|global` |
| Resources missing from the project | Check whether a project resource with the same name overrides it; use `--debug-system-prompt` to see what loaded |
