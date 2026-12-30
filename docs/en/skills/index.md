---
title: "Install and Use rpi Skills"
description: "Organize instructions and references in SKILL.md. Install a skill by name or import a local directory or domain ZIP, then use it in a session."
---

# Skills

`rpi-skills` is the official skill repository for pi-rust. Skills are `SKILL.md` files and reference materials organized by purpose; an agent can discover and read them automatically when needed, or invoke them explicitly with `/skill:name`. The repository is packaged into ZIPs by business domain (zone) by the pipeline for release, and records versions, checksums, and skill ownership through `index.json`.

[GitHub Repository](https://github.com/pi-rust/rpi-skills) · [Skill Catalog (54)](./catalog.md) · [Authoring and Release](./authoring.md) · [How to Submit](/en/ecosystem/submit)

## What Is a Skill

A skill is a directory containing `SKILL.md` (it may include `references/`, scripts, and templates). The YAML frontmatter of `SKILL.md` provides `name` and `description`, and the body gives operating steps, boundaries, and verification methods. Unlike extensions, skills do not need compilation and do not directly run native code; the model uses a skill by reading the instructions and calling session tools as needed.

Skills can be loaded at three levels:

1. **Discovery**: When the host starts, it scans the project `.rpi/skills`, the global `~/.rpi/agent/skills`, directories added by `skillDirs`/`skills` in `settings.json`, paths provided by extensions through `resources_discover`, and `skills/` inside installed packages.
2. **Selection**: The model selects automatically based on the skill's `description`; `disable-model-invocation: true` only prevents automatic model selection and does not affect explicit invocation or completion.
3. **Invocation**: In the interactive interface, enter `/skill:name [extra instructions]`; `/` completion lists skill names. `/skills` lists discovered skills. In normal mode, each invocation reads the current skill file body; `--resource-config` exact resource mode uses the body snapshot verified at startup, so file changes require a restart to take effect.

Related settings:

| Setting | Effect |
| --- | --- |
| `enableSkillCommands: false` | Hides `/skill:` completion; manually entering `/skill:name` still works |
| `--no-skills` | Skips skill discovery |
| `--skill ./extra-skills` | Adds a skill directory (repeatable) |
| `skillDirs` / `skills` in `.rpi/settings.json` | Declares additional project-level skill directories |

## Domain Overview

| Domain | Purpose | Skills | Representative skills |
| --- | --- | --- | --- |
| [`rpi`](./catalog.md#rpi) | Daily rpi usage, WorkrPi plugin development, native extension development, resource management, and packaging and release | 12 | `rpi-usage`, `rpi-extension-authoring`, `rpi-package-packaging`, `workrpi` |
| [`rust`](./catalog.md#rust) | Ownership, resource lifetimes, type design, error handling, concurrency, performance, the Cargo ecosystem, and dependency analysis | 17 | `m01-ownership`, `m06-error-handling`, `rust-borrow-triage` |
| [`writing`](./catalog.md#writing) | General technical writing | 1 | `technical-writing` |
| [`blogs`](./catalog.md#blogs) | Blog writing, charts, SEO, and operations | 24 | `write-router`, `blog-charts`, `ai-seo`, `blog-qa` |

- The `rpi` domain includes the Extension and Package publishing guides for rpi-portal, and supplements native resources, extension development, and RPC session configuration based on pi-rust documentation.
- The `rust` domain comes from the 14 topics of actionbook/rust-skills v2.0.9 plus `rust-deps-visualizer`, adapted for Cargo check usage under rpi.
- The `blogs` domain's `write-router` contains six additional on-demand writing modes; some skills depend on the source project's workspace or tools.
- Skills retain their scripts, templates, reference files, and upstream licenses. See the [Skill Catalog](./catalog.md) for the complete list and per-item descriptions.

## Practical Entry Points for rpi

| Task | Skill |
| --- | --- |
| Using rpi for the first time, choosing a model, invoking skills, and deciding whether to write an extension or a Package | [`rpi-usage`](./catalog.md#rpi) |
| Writing a WorkrPi desktop button, panel, or settings and packaging it as a TAR | [`workrpi`](./catalog.md#rpi) |
| Writing native tools in Rust and releasing them for each platform | [`rpi-extension-authoring`](./catalog.md#rpi) · [`rpi-extension-packaging`](./catalog.md#rpi) |
| Combining skills, instructions, and tools into an Agent Package | [`rpi-package-packaging`](./catalog.md#rpi) |
| Installing, inspecting, and updating resources or troubleshooting resources that are not visible | [`rpi-resource-management`](./catalog.md#rpi) · [`rpi-session-resources`](./catalog.md#rpi) |
| Configuring exact resource selection for RPC sessions | [`rpi-session-resources`](./catalog.md#rpi) |

## Installing Skills

### 1. Install a skill by name

```sh
rpi install rust-borrow-triage --kind skill --version 0.1.7 --scope project
rpi skill inspect rust-borrow-triage --scope project
```

The [v0.1.7 collection](https://github.com/pi-rust/rpi-skills/releases/tag/v0.1.7) aligns manifest, archive and package names. Named installs work with rpi 1.4.0 and 1.5.0. The older v0.1.5 manifests lack the `rpi-skills-` prefix, triggering `invalid Skill index entry`. Import a local directory if you need that exact release.

`--version` selects the collection release. Omitting `--scope project` installs globally. In that case inspect with `--scope global`.

### 2. Import from a local repository

Run in the target project with the official repository checked out at `../rpi-skills`. The path must point to the directory containing `SKILL.md`.

```sh
rpi import skill rust-borrow-triage --path ../rpi-skills/skills/rust/rust-borrow-triage --scope project
```

### 3. Import a v0.1.5 domain ZIP

This script imports the 17 Rust skills as individual project snapshots. It requires `curl`, `jq`, `shasum` and `unzip`. For a single skill, change `"$work"/skills/*/` in the loop to `"$work"/skills/rust-borrow-triage/`.

<<< @/snippets/install-skills.sh

Other `zone` values are `rpi`, `writing` and `blogs`. To use the official mirror, set `release="https://assets.bigfisharc.cn/rpi-skills/releases/v$version"`.

To select the domain as a main package in WorkrPi, install it as a global Package, choose `rust` and enable `read`.

```sh
rpi package install rust --manifest https://github.com/pi-rust/rpi-skills/releases/download/v0.1.5/rust.json
```

### 4. Use Directly in a Project

Place the skill directory in the project's `.rpi/skills/`, or declare `skillDirs` in the project's `.rpi/settings.json`; it will be discovered the next time rpi starts. You can also use `skillDirs` in `.rpi/settings.json` to specify relative paths.

## Managing Skills

```sh
rpi skills list --scope project
rpi skills list --scope global
```

For a skill imported from `./my-skill`, choose the operation you need in the project directory.

| Operation | Command |
| --- | --- |
| Inspect | `rpi skill inspect my-skill --scope project` |
| Update | `rpi skill update my-skill --path ./my-skill --scope project` |
| Reinstall | `rpi skill reinstall my-skill --path ./my-skill --scope project` |
| Remove | `rpi skill remove my-skill --scope project` |

- Skills are installed as immutable snapshots; after modifying the source directory, you need to run `update`/`reinstall` again.
- Before removing, check references in project defaults, existing and archived sessions; use `rpi package recover` to roll back an interrupted transaction.
- For detailed resource management (shared with extensions and Packages), see [rpi Resource Management](/en/rpi/resources).

## Using in WorkrPi

- In "Settings → Integrations → Resource Catalog → Discover Resources", search and install by the "Skills" type; official skills are released packaged by domain and can be viewed in "Installed → Skills".
- In "Resource Configuration", check and save skills under "Project Defaults" or "Session Configuration".
- In "Settings → Integrations → Resource Catalog → Installed → Skills", you can import a local `SKILL.md` or skill directory (each skill has at most 128 files and 1 MiB, with `SKILL.md` no larger than 64 KiB).
- In a session, `/skills` shows loaded skills, and `/skill:name` invokes one.
- See [WorkrPi Resources, Extensions, and Plugins](/en/workrpi/desktop/resources) for details.

## Skills and Agent Packages

- Each domain release of `rpi-skills` is itself an installable Package (with the runtime manifest `rpi-package.json` and a ZIP).
- An Agent Package can distribute skills in `skills/` or `optional-skills/`; for example, the `blogs` package contains 11 default skills and 13 on-demand skills.
- The official `rpi-help` package includes the `rpi-help` skill and its reference materials.

## Skill Format

```text
skills/<domain>/<skill-name>/
├── SKILL.md        # YAML frontmatter (name, description) + body
└── references/     # optional reference materials, scripts, templates
```

- Domain directories and skill names use lowercase letters, digits, and hyphens.
- The `name` in `SKILL.md` must match the directory name and be unique within the repository; `description` explains when to use the skill.
- Keep a skill's scripts and reference materials inside its own directory and reference them with relative paths so it can be installed independently.
- Retain upstream licenses and source attributions.

## Versioning and Release Pipeline

- Validation and packaging run on PRs; after each push to `main`, the pipeline generates `v0.1.x` based on the commit's ordinal number on the first-parent chain of `main`.
- Starting with v0.1.6, releases include `rpi-skills-<domain>-<version>.zip`, `rpi-skills-<domain>.json`, and `index.json`.
- After GitHub Release verification passes, assets are mirrored to RustFS at `https://assets.bigfisharc.cn/rpi-skills/releases/<tag>/`, downloading each file for SHA-256 verification and then verifying the index.
- Mirroring requires Actions Secrets: `RPI_RUSTFS_ENDPOINT`, `RPI_RUSTFS_BUCKET`, `RPI_RUSTFS_ACCESS_KEY`, `RPI_RUSTFS_SECRET_KEY`; `RPI_CDN_BASE_URL` can override the CDN domain.
- See [Authoring and Release](./authoring.md) for detailed steps.

## Related Reading

- [Skill Catalog](./catalog.md): all 54 skills and their purposes
- [Authoring and Releasing Skills](./authoring.md): adding skills, version pipeline, CDN mirroring
- [rpi Resource Management](/en/rpi/resources)
- [Agent Packages](/en/packages/): combine skills with instructions, commands, and extensions into a complete agent
- [Extension Catalog](/en/extensions/catalog): 35 native extensions beyond the 54 skills
