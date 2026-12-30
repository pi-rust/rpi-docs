---
description: "Write rpi-package.json, organize skills and prompts, pin optional native extensions, build the ZIP and verify installation from a release manifest."
---

# Agent Package Packaging and Publishing

Each `packages/<name>/` in the `rpi-package` repository is an independently released Agent. This page explains the package manifest, resource layout, build script, release manifest, and mirror publishing workflow.

## Directory Structure

```text
packages/<name>/
├── rpi-package.json            # Package manifest (required)
├── rpi-package.catalog.json    # Website catalog listing info
├── instructions/               # Persistent instructions (SYSTEM.md, etc.)
├── skills/                     # Default skills
├── optional-skills/            # On-demand skills (optional)
├── commands/                   # Prompt command templates
├── extensions.lock.json        # Optional: pin exact versions and distribute native extensions with the package
└── extensions/                 # Extension libraries installed per platform at build time (build output)
```

The build script packages all regular files under `instructions/`, `skills/`, `optional-skills/`, and `commands/` into the ZIP; it rejects symlinks, path traversal, and missing required files.

## `rpi-package.json`

```json
{
  "schema_version": 1,
  "name": "rpi-devflow",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": [
      "read", "bash", "edit", "write", "docs",
      "ask_user", "plan_mode_start", "plan_mode_complete", "delegate_task"
    ]
  },
  "commands": {
    "om": {
      "description": "Clarify development tasks through conversation, plan, execute in parallel, and verify",
      "kind": "prompt",
      "template": "commands/om.md",
      "args": {
        "task": { "type": "string" }
      }
    }
  }
}
```

| Field | Description |
| --- | --- |
| `schema_version` | Fixed to `1` |
| `name` | Starts with a lowercase letter; allows lowercase letters, digits, underscores, and hyphens; at most 64 characters; must match the directory name |
| `version` | Semantic version, for example `0.1.0` or `0.1.0-preview` |
| `agent.instructions` | List of package-relative paths to instruction files |
| `agent.tools` | List of tool names the Agent uses/is allowed to use |
| `commands` | Prompt command mapping; keys are command names and values contain `description`, `kind: "prompt"`, the `template` path, and `args` argument definitions |

Command templates are Markdown text using <code v-pre>{{argument name}}</code> placeholders, for example <code v-pre>{{task}}</code> in `commands/om.md`.

## Catalog Listing File `rpi-package.catalog.json`

```json
{
  "name": "rpi-devflow",
  "nameEn": "rpi DevFlow",
  "description": "An Agent package for collaborative development that clarifies requirements through conversation, plans tasks, delegates in parallel, and verifies results against evidence.",
  "descriptionEn": "A collaborative development agent package that clarifies requirements in chat, plans work, delegates in parallel, and verifies the results against acceptance criteria."
}
```

- `description` (Chinese description) and `descriptionEn` (English description) must be non-empty strings.
- `nameEn` is optional and is used as the English display name.
- Single-package repositories may also place this file in the repository root. See [How to Get Listed](/en/ecosystem/submit) for details.

## Optional: Distributing Native Extensions with the Package

`extensions.lock.json` pins the extensions this package needs, their exact versions, and platform archives:

```json
{
  "targets": ["aarch64-apple-darwin", "x86_64-pc-windows-msvc"],
  "extensions": [
    {
      "name": "rpi-ask-user",
      "version": "0.1.12",
      "repository": "pi-rust/rpi-extension",
      "targets": {
        "aarch64-apple-darwin": {
          "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-ask-user-v0.1.12/rpi-ask-user-0.1.12-aarch64-apple-darwin.tar.gz",
          "sha256": "<archive sha256>",
          "size": 596888,
          "format": "tar.gz",
          "library": {
            "path": "librpi_ask_user.dylib",
            "sha256": "<library sha256>"
          }
        },
        "x86_64-pc-windows-msvc": {
          "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-ask-user-v0.1.12/rpi-ask-user-0.1.12-x86_64-pc-windows-msvc.zip",
          "sha256": "<archive sha256>",
          "size": 1441358,
          "format": "zip",
          "library": {
            "path": "rpi_ask_user.dll",
            "sha256": "<library sha256>"
          }
        }
      }
    }
  ]
}
```

- Placeholder values in angle brackets such as `<archive sha256>`, `<library sha256>`, and `<zip sha256>` must be replaced in real manifests with the corresponding 64-character lowercase hexadecimal SHA-256 value; `bytes` / `size` is the exact byte count of the final file.
- The build script currently supports `aarch64-apple-darwin` (`.dylib`) and `x86_64-pc-windows-msvc` (`.dll`).
- At build time it downloads the archive, verifies its size and SHA-256, extracts the declared library file and verifies its SHA-256, then places it at `extensions/<library.path>` in the ZIP.
- URLs must strictly match `<repository>/releases/download/<name>-v<version>/<name>-<version>-<target>.<format>`.
- Packages with `extensions.lock.json` produce multiple platform-specific ZIPs; resource-only packages without a lock file produce one universal ZIP.

## Building

```sh
python3 scripts/build_package.py rpi-help --out dist/rpi-help
python3 scripts/build_package.py rpi-devflow --out dist/rpi-devflow
python3 scripts/build_package.py blogs --out dist
```

Optional arguments:

- `--target <triple>`: Build only the specified platform (repeatable).
- `--tag <name>-v<version>`: Require the release tag to match the manifest.

The output directory contains `release.json` and the ZIP archives. Example `release.json` (resource-only package):

```json
{
  "schema_version": 1,
  "name": "rpi-help",
  "version": "0.1.0",
  "asset": "rpi-help-0.1.0.zip",
  "bytes": 123456,
  "sha256": "<zip sha256>"
}
```

Packages with extensions use a `targets` mapping, with each platform recording its own `asset`, `bytes`, and `sha256`.

The build script checks: filename/version format, presence of required resources, absence of symlinks, no duplicate ZIP paths, and that no single file exceeds 64 MiB.

## Local Installation and Verification

For `rpi-help`, import the source from the root of the `rpi-package` repository.

```sh
rpi import package rpi-help --path ./packages/rpi-help --scope global --version 0.1.0
```

To test a release archive instead, run `python3 -m http.server 8000 --bind 127.0.0.1` in the build directory containing `release.json` and the ZIP, then install from another terminal.

```sh
rpi package install rpi-help --manifest http://127.0.0.1:8000/release.json
```

Check the result with `rpi package inspect rpi-help --scope global`. Stop the local server when done.

The repository provides the terminal RPC client `scripts/package_command.py` and smoke scripts (such as `scripts/smoke_blogs.py`). When running model-driven end-to-end verification, use an isolated temporary project and session, and do not call a real paid model.

## Publishing and Domestic Mirror

After pushing a `<name>-v<version>` tag, the GitHub Actions **Build agent package** workflow:

1. Builds and publishes a GitHub Release;
2. Syncs the published ZIP and `release.json` to `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`;
3. Verifies file size and SHA-256 for each file and publishes the manifest only after all ZIPs pass public read-back verification;
4. Existing files for the same version can only be reused; the job fails if the content does not match.

To republish a historical version or retry mirroring: in Actions select **Build agent package → Run workflow**, choose branch `main`, and enter `mirror_tag` (for example `rpi-devflow-v0.1.0`). In this case `package` is ignored; it does not rebuild, tag, or overwrite the GitHub Release. If `mirror_tag` is empty, the specified package is built using the original workflow.

Mirror secrets: `RPI_RUSTFS_ENDPOINT`, `RPI_RUSTFS_BUCKET`, `RPI_RUSTFS_ACCESS_KEY`, `RPI_RUSTFS_SECRET_KEY`; the public verification address can be overridden with `RPI_CDN_BASE_URL`.

After release, install by package name:

```sh
rpi package install NAME
```

## Related Reading

- [Agent Package Overview](./index.md)
- [rpi Resource Management](/en/rpi/resources)
- [How to Get Listed](/en/ecosystem/submit)
- [Official Packages: rpi-help](./rpi-help.md) · [rpi-devflow](./rpi-devflow.md) · [blogs](./blogs.md)
