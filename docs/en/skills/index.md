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

### 1. Install from a Release (Simplest)

```sh
rpi install rust-borrow-triage --kind skill
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
rpi skill install rust-borrow-triage
rpi skills install rust-borrow-triage
```

- The installer reads `index.json` from the latest stable release of `pi-rust/rpi-skills` (or the version specified by `--version`), verifies the corresponding domain archive against the release manifest, and then installs the requested skill as an independent snapshot.
- Defaults to global; `--scope project` installs into the current project.
- Installed skills are discovered the next time rpi starts; run `rpi skills list --scope project` to view the result.
- Official skill releases provide both domain ZIPs and manifests; see [Authoring and Release](./authoring.md#building-and-releasing) for details.

### 2. Install from a Local Repository

```sh
rpi skills install rust-borrow-triage \
  --path /path/to/rpi-skills/skills/rust/rust-borrow-triage \
  --scope project
```

Suitable for local development and testing after modifications. On older versions that use the `rpi skill` subcommand, simply change `rpi skills` to `rpi skill`.

### 3. Install from a Domain ZIP

Choose a version on [GitHub Releases](https://github.com/pi-rust/rpi-skills/releases), find the domain manifest in `index.json`, and download and verify the ZIP:

```sh
tag=v0.1.X                                   # replace with the release tag
release="https://github.com/pi-rust/rpi-skills/releases/download/$tag"
zone=rpi                                     # rpi / rust / writing / blogs
version=${tag#v}
work=$(mktemp -d "${TMPDIR:-/tmp}/rpi-skills.XXXXXX")

manifest=$(curl -fsSL "$release/index.json" | jq -er --arg tag "$tag" --arg zone "$zone" '
  select(.tag == $tag) | .zones[$zone].manifest
  | select(. == ($zone + ".json") or . == ("rpi-skills-" + $zone + ".json"))
') &&
curl -fsSL "$release/$manifest" -o "$work/$manifest" &&
name=${manifest%.json} &&
asset="$name-$version.zip" &&
digest=$(jq -er --arg name "$name" --arg version "$version" --arg asset "$asset" '
  select(.name == $name and .version == $version and .asset == $asset)
  | .sha256 | select(test("^[0-9a-f]{64}$"))
' "$work/$manifest") &&
curl -fsSL "$release/$asset" -o "$work/$asset" &&
printf '%s  %s\n' "$digest" "$work/$asset" | shasum -a 256 -c

(
  set -eu
  unzip -oq "$work/$asset" 'skills/*' -d "$work"
  for directory in "$work"/skills/*/; do
    skill=$(basename "$directory")
    rpi skills install "$skill" --path "$directory" --scope project --version "$version"
  done
)
```

- To install a single skill, extract only `skills/<skill-name>/*` and install that directory in the same way.
- In mainland China, you can replace `release` with the CDN prefix: `https://assets.bigfisharc.cn/rpi-skills/releases/$tag/`.
- You can also install the entire domain as a global Package: `rpi package install "$name" --manifest "$release/$manifest"`, then point `main_package` to the corresponding package name with `scope: "global"` in the exact resource configuration, and enable the `read` tool so the model can read skills.

### 4. Use Directly in a Project

Place the skill directory in the project's `.rpi/skills/`, or declare `skillDirs` in the project's `.rpi/settings.json`; it will be discovered the next time rpi starts. You can also use `skillDirs` in `.rpi/settings.json` to specify relative paths.

## Managing Skills

```sh
rpi skills list --scope project
rpi skills list --scope global
rpi skill inspect NAME --scope project
rpi skill update NAME --scope project
rpi skills reinstall NAME --path ./my-skill --scope project
rpi skill remove NAME --scope project
rpi package recover --scope project     # recovery after an interrupted transaction
```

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
- Each version releases `<domain>-<version>.zip`, `<domain>.json`, and `index.json`.
- After GitHub Release verification passes, assets are mirrored to RustFS at `https://assets.bigfisharc.cn/rpi-skills/releases/<tag>/`, downloading each file for SHA-256 verification and then verifying the index.
- Mirroring requires Actions Secrets: `RPI_RUSTFS_ENDPOINT`, `RPI_RUSTFS_BUCKET`, `RPI_RUSTFS_ACCESS_KEY`, `RPI_RUSTFS_SECRET_KEY`; `RPI_CDN_BASE_URL` can override the CDN domain.
- See [Authoring and Release](./authoring.md) for detailed steps.

## Related Reading

- [Skill Catalog](./catalog.md): all 54 skills and their purposes
- [Authoring and Releasing Skills](./authoring.md): adding skills, version pipeline, CDN mirroring
- [rpi Resource Management](/en/rpi/resources)
- [Agent Packages](/en/packages/): combine skills with instructions, commands, and extensions into a complete agent
- [Extension Catalog](/en/extensions/catalog): 35 native extensions beyond the 54 skills
