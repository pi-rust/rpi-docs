---
description: "Create a skill directory with SKILL.md, write its name and description, test locally and publish a verified skill bundle."
---

# Authoring and Releasing Skills

## Adding a Skill

Directory structure:

```text
skills/<domain>/<skill-name>/
├── SKILL.md
└── references/   # Optional: reference documents, scripts, templates
```

Rules:

- Domain directories and skill names use lowercase letters, digits, and hyphens.
- The YAML frontmatter of `SKILL.md` must contain `name` and `description`.
- `name` matches the directory name and is unique across the entire repository.
- `description` explains when to use the skill, and the model selects skills based on it; `disable-model-invocation: true` only prevents automatic model selection and does not affect explicit invocation with `/skill:name`.
- Keep a skill's scripts and reference materials inside its own directory and reference them with relative paths so it can be installed independently.
- Retain any accompanying upstream licenses and source attributions.

`SKILL.md` example:

```markdown
---
name: my-skill
description: Explain what problem this skill solves and when it should be used.
---

# Skill Title

Write the steps, boundaries, and verification methods here. Put reference materials under `references/` and reference them with relative paths.
```

## Local Preview and Installation

The `.rpi/settings.json` at the repository root configures `./skills` as a skill directory, so you can run the following from the repository root:

```sh
rpi --project-only
```

Or install a specific skill directory directly in the target project:

```sh
rpi import skill my-skill --path ./my-skill --scope project
rpi skills list --scope project
```

`--scope global` installs globally. Skills are discovered the next time rpi starts; in the interactive interface, use `/skills` to view them and `/skill:my-skill` to invoke one explicitly.

## Building and Releasing

The GitHub Actions workflow in `rpi-skills` validates and packages on PRs; after each push to `main`, the pipeline generates a `v0.1.x` version based on the commit's ordinal number on the first-parent chain of `main` and publishes:

- `rpi-skills-<domain>-<version>.zip`: all skills in that domain
- `rpi-skills-<domain>.json`: domain release manifest (name, version, asset, SHA-256)
- `index.json`: tag and domain manifest index

The [v0.1.7 collection](https://github.com/pi-rust/rpi-skills/releases/tag/v0.1.7) aligns manifest, archive and package names. Named installs work with rpi 1.4.0 and 1.5.0. The older v0.1.5 manifests lack the `rpi-skills-` prefix, triggering `invalid Skill index entry`. Import a local directory if you need that exact release.

### CDN Mirroring

After GitHub Release verification passes, the workflow mirrors the same files to RustFS:

```text
https://assets.bigfisharc.cn/rpi-skills/releases/<tag>/
```

The pipeline downloads each CDN file to verify its SHA-256, and finally verifies the index. It requires Actions secrets:

- `RPI_RUSTFS_ENDPOINT`
- `RPI_RUSTFS_BUCKET`
- `RPI_RUSTFS_ACCESS_KEY`
- `RPI_RUSTFS_SECRET_KEY`

`RPI_CDN_BASE_URL` can override the CDN domain. Once configuration is complete, you can rerun the failed mirroring job using the same GitHub Release.

### Installing as a Package

Release artifacts can be installed directly as a domain Package:

```sh
rpi package install rpi-skills-rust --manifest https://github.com/pi-rust/rpi-skills/releases/download/v0.1.7/rpi-skills-rust.json
```

Then select `main_package` (corresponding to the package name and `scope: "global"`) in the exact resource configuration, and enable the `read` tool so the model can read skills.

## Third-Party Skills

Third parties can:

1. Place skill directories in their own project's `.rpi/skills/`, or specify directories via `skillDirs`;
2. Install with `rpi import skill NAME --path <directory> --scope project|global`;
3. Combine skills with instructions, commands, and extensions into an Agent Package and publish it (see [Agent Package Packaging and Release](/en/packages/authoring)).

## Related Reading

- [Skills Overview and Installation](./index.md)
- [Skill Catalog](./catalog.md)
- [rpi User Guide: Skill Commands](/en/rpi/guide#skill-commands)
- [rpi Resource Management](/en/rpi/resources)
