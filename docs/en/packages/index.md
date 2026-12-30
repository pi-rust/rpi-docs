---
title: "Install, Run and Manage Agent Packages"
description: "An Agent Package bundles instructions, skills, prompt commands and optional extensions in a ZIP. Install a release or import a local package for rpi or WorkrPi."
---

# Agent Packages

An Agent Package is a complete, independently released Agent: it bundles persistent instructions, Skills, prompt commands, and optional prebuilt native extensions into a single ZIP. After installation, the host reads these resources from the package; sessions are stored keyed by package name, version, and working directory. The current directory at startup is the workspace.

[`rpi-package` repository](https://github.com/pi-rust/rpi-package) · [Official Packages](#official-packages) · [Packaging and Publishing](./authoring.md) · [How to Get Listed](/en/ecosystem/submit)

## Why Agent Packages?

When installing extensions or skills individually, users need to assemble instructions, tools, and resources themselves. Agent Packages pin down a validated combination:

- **Reproducible**: Explicit versions, instructions, skills, commands, and required tools; optionally pin exact extension versions and hashes.
- **Independently released**: Each package has its own tag (`<name>-v<version>`), ZIP, and `release.json`, and is synced to the domestic mirror.
- **Cross-platform**: Text-only resource packages use a universal ZIP; packages carrying native extensions are distributed as platform-specific triples.
- **Easy to install**: `rpi install NAME --kind package` / `rpi package install NAME`; community packages install via `--manifest <URL>`.
- **Usable in WorkrPi**: Select the primary package, persistent instructions, and tools in "Resource Configuration" to start a new conversation.

## Official Packages

| Package | Version | Type | Purpose | Docs |
| --- | --- | --- | --- | --- |
| `rpi-help` | 0.1.0 | Universal ZIP (resource-only) | rpi ecosystem help assistant: looks up official docs, skills, the source index, and the tool catalog offline; answers questions about the CLI, extensions, Packages, skills, WorkrPi, and plugins | [rpi-help](./rpi-help.md) |
| `rpi-devflow` | 0.1.0 | Platform-specific ZIP (with extensions) | Collaborative development workflow: clarify requirements → read-only planning → parallel delegation → evidence-based verification; bundles `rpi-ask-user`, `rpi-plan-mode`, `rpi-subagents` | [rpi-devflow](./rpi-devflow.md) |
| `blogs` | 0.1.0 | Platform-specific ZIP (with extensions) | Collection package for blog writing, content planning, and review: 11 default skills, 13 on-demand skills, a review command, and 4 extensions | [blogs](./blogs.md) |
| `blog-writer` | 1.0.1 | Commercial Agent product | Blog writing assistant: standalone client, WorkrPi writing panel, and native Package in three forms | [blog-writer](./blog-writer.md) |

### rpi-help

- Contents: `instructions/SYSTEM.md`, `commands/rpi-help.md`, skill `rpi-help` (including `references/SOURCES.md`, `HELP.md`, `TOOLS.md`).
- Tools: `read`, `docs`, `bash`; command: `rpi-help` (`question` argument).
- Install the release with `rpi package install rpi-help --version 0.1.0`.
- Maintenance: use `python3 scripts/sync_help_reference.py --workspace /path/to/rpi-projects` to update the snapshots of upstream docs and source index.

### rpi-devflow

- Four-stage workflow: `ask_user` clarification → `plan_mode_start` / `plan_mode_complete` read-only planning → `delegate_task` parallel delegation → the parent Agent inspects artifacts and verifies acceptance.
- Tools: `read`, `bash`, `edit`, `write`, `docs`, `ask_user`, `plan_mode_start`, `plan_mode_complete`, `delegate_task`.
- Command: `/om {"task":"Implement login failure retry and add missing tests"}` (`task` is a string argument); platform-specific archives support Apple Silicon macOS and Windows x64.
- Note: `delegate_task` shares the workspace and is not a sandbox; parallel tasks must have non-overlapping write scopes; `completed` or exit code 0 does not mean acceptance passed.

### blogs

- Package contents: 11 default Skills (including 6 topic modes for `write-router`), 13 on-demand Skills, `commands/review.md`, `extensions.lock.json`, and 4 prebuilt extensions (`rpi-mcp-adapter`, `rpi-voice`, `rpi-webfetch`, `rpi-websearch`).
- Command: `review` (`path` argument); tools include `read`, `bash`, `edit`, `write`, `docs`, `websearch`, `webfetch`, and MCP tools.
- Requires the workspace to provide articles, the Zola site, project scripts, and the user's own MCP configuration.

### blog-writer (commercial product)

- Aimed at authors who have an idea or source material and want an article directly; supports four modes (`blog`, `outline`, `research`, `revise`), local author profiles, and offline illustrated layout.
- Forms: WorkrPi plugin TAR (right-side writing panel, permission `desktop.insertDraft`), standalone client `blog-writer-1.0.1.pyz` (Python 3.10+, invokes rpi 1.1.1), and native Agent Package.
- Verify the SHA-256 after downloading the delivery ZIP from the product details page; online research and generation may incur model fees.

## Installation and Management

Choose one installation source. These examples use `rpi-help`.

```sh
rpi package install rpi-help --version 0.1.0
```

If the GitHub download times out, use the official mirror for this release.

```sh
rpi package install rpi-help --manifest https://assets.bigfisharc.cn/rpi-package/releases/rpi-help-v0.1.0/release.json
```

For a local snapshot, run this from the root of a [rpi-package](https://github.com/pi-rust/rpi-package) checkout.

```sh
rpi import package rpi-help --path ./packages/rpi-help --scope global --version 0.1.0
```

Check the installed resource and version.

```sh
rpi package inspect rpi-help --scope global
```

- Named and manifest installs are global. Use either `--manifest` or `--version`. For a named install, update with `rpi package update rpi-help --scope global`. For a custom manifest, supply `--manifest` again when updating.
- Reinstalling a local snapshot requires its source directory, for example `rpi package reinstall rpi-help --path ./packages/rpi-help --scope global --version 0.1.0`.
- To uninstall, use `rpi package uninstall rpi-help --scope global`. Use `rpi package recover --scope global` only for interrupted transactions.
- When `--kind` is omitted, `rpi install NAME` queries both Agent Packages and extensions; if both have a release with the same name, use `--kind package` or `--kind extension`.
- Package snapshots are immutable copies; install, update, and remove operations use leases and rollback logs; resource changes only affect subsequent starts.
- Scopes: `--scope global` installs to `~/.rpi/agent/packages/NAME/`; `project` installs to `<cwd>/.rpi/packages/NAME/`.
- Community collection packages require rpi 0.33.0 or newer to use `--manifest`; official collection packages can be installed directly by name.

## Running a Package

### WorkrPi

1. Open "Settings → Integrations → Resource Configuration".
2. For "Project default configuration" or a specific conversation, select the primary package (for example `rpi-devflow`), persistent instructions, and skills/extensions.
3. After saving, start a new conversation or apply it to an idle conversation.
4. Open "Current conversation capabilities → View loaded items" to verify the actually loaded package, instructions, skills, and tools.

### JSONL RPC

Hosts that support Agent Packages provide `rpi run package NAME`, which returns a JSONL RPC session:

```sh
rpi run package rpi-help
```

Clients can ask questions through chat or invoke commands in the package. Example command request:

```json
{"id":4,"type":"invoke_package_command","command":"rpi-help","args":{"question":"Where does WorkrPi manage desktop plugins?"}}
```

Wait for `agent_settled` with the same `requestId` and read `finalText`. The repository script `scripts/package_command.py` provides a terminal experience:

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"How do I check whether an extension has been loaded by a session?"}'
```

In some early rpi versions (such as 0.34.0), `rpi run package` uses a fixed resource configuration and rejects switching toolsets for plan mode; in that case, start a normal rpi session in the target project and load the installed package (see [rpi-devflow](./rpi-devflow.md) for an example).

## Package Structure Overview

```text
packages/<name>/
├── rpi-package.json            # Runtime manifest: instructions, tools, commands
├── rpi-package.catalog.json    # Website catalog listing info (name, description, descriptionEn)
├── instructions/               # Persistent instructions
├── skills/                     # Default skills (skills/<skill>/SKILL.md)
├── optional-skills/            # On-demand skills
├── commands/                   # Prompt command templates (argument placeholders; see commands/ below)
├── extensions.lock.json        # Optional: pin exact versions and distribute native extensions per platform
└── extensions/                 # Extension libraries installed per platform at build time
```

Minimal `rpi-package.json` structure (schema_version 1):

```json
{
  "schema_version": 1,
  "name": "example-agent",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": ["read", "docs"]
  }
}
```

For all fields, `extensions.lock.json`, the build script (`scripts/build_package.py`), the `release.json` format, mirror publishing, and listing instructions, see [Packaging and Publishing](./authoring.md).

## Publishing and Mirrors

- After pushing a `<name>-v<version>` tag, the GitHub Actions **Build agent package** workflow publishes a GitHub Release and syncs the ZIP and `release.json` to `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`.
- Every file is verified by SHA-256 and length; the manifest is published only after all ZIPs pass public read-back verification; content for an existing version is immutable.
- To republish a historical version or retry mirroring: in Actions select **Build agent package → Run workflow**, choose branch `main`, and enter `mirror_tag` (for example `rpi-devflow-v0.1.0`).
- Website listing: add the `rpi-package` topic to the repository and provide `rpi-package.catalog.json` on the default branch (with non-empty Chinese and English descriptions); see [How to Get Listed](/en/ecosystem/submit).

## Relationship to Other Resource Types

| Concept | Contents | Installation | Where Used |
| --- | --- | --- | --- |
| Agent Package | Primary package: a combination of instructions, skills, commands, and optional extensions | `rpi install NAME --kind package` / `rpi package install NAME` | rpi sessions, WorkrPi resource configuration, `rpi run package` |
| Skill | A single `SKILL.md` skill directory | `rpi install NAME --kind skill --version 0.1.7` / `rpi import skill` | Automatic/explicit invocation in sessions |
| Extension | Rust `cdylib` that adds tools/commands/Providers/services | `rpi install NAME --kind extension` | Global prebuilt extensions |
| WorkrPi desktop plugin | TAR archive: desktop UI contributions + optional resources | WorkrPi TAR import / `rpi-work install ./plugin.tar` | WorkrPi desktop workbench |

## Related Reading

- [Packaging and Publishing](./authoring.md)
- [rpi Resource Management](/en/rpi/resources)
- [Skills](/en/skills/): Official skill library and domain packs
- [Extension Catalog](/en/extensions/): Official extensions that Packages can bundle
- [How to Get Listed](/en/ecosystem/submit)
- [WorkrPi Resources, Extensions, and Plugins](/en/workrpi/desktop/resources)
