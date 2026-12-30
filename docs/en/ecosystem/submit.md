---
description: "Prepare a manifest and release for an rpi extension, skill, Agent Package or WorkrPi plugin. Run preflight checks, request review and confirm publication."
---

# How to Get Listed

The official website's extension catalog ([rpi.bigfisharc.cn](https://rpi.bigfisharc.cn/)) lists four types of resources: Rust extensions (`extension`), domain skill packages (`skills`), WorkrPi desktop plugins (`plugin`), and Agent Packages (`package`).

You can prepare the repository metadata yourself and verify installation, then submit for review through the catalog MCP or the official submission page. After the catalog maintainer approves it, the entry appears on the official website and in `/api/packages`.

- Official submission page: <https://rpi.bigfisharc.cn/submit.html>
- Catalog MCP: `https://rpi.bigfisharc.cn/api/agent/mcp` (Streamable HTTP; choose None for authentication)
- MCP usage guide: <https://rpi.bigfisharc.cn/api/agent>
- Submission Skill: <https://rpi.bigfisharc.cn/skills/rpi-catalog-submission.md>

## Let an Agent Submit for You

Send the following prompt to an Agent in your project; you can also include a public GitHub repository URL:

```text
Help me submit the current public GitHub repository to the rpi catalog. Follow the instructions at https://rpi.bigfisharc.cn/api/agent
and use https://rpi.bigfisharc.cn/api/agent/mcp to check for duplicates and run a precheck. If I attached a repository URL, use that URL.
Complete the required information according to the submission Skill, verify installation, and publish within the existing authorization scope. Show me all final precheck entries for confirmation,
then submit for review. Return the receipt, and include the catalog link once the target version is listed.
```

Alternatively, download the relevant Skill and give it to your coding Agent:

| Resource type | Skill |
| --- | --- |
| General submission workflow | [rpi-catalog-submission.md](https://rpi.bigfisharc.cn/skills/rpi-catalog-submission.md) |
| Rust extensions | [rpi-extension-packaging.md](https://rpi.bigfisharc.cn/skills/rpi-extension-packaging.md) |
| Agent Packages | [rpi-package-packaging.md](https://rpi.bigfisharc.cn/skills/rpi-package-packaging.md) |

### MCP Submission Workflow

1. **Identify and check for duplicates**: Determine `kind` (`extension` / `skills` / `plugin` / `package`), and call `catalog_status(repository)` and `preview_repository(repository, kind)`.
2. **Complete metadata and test installation**: Fix issues based on the `errors`, `missingMetadata`, `notes`, and `installation` returned by the precheck, then submit and publish.
3. **Confirm the precheck**: After the manifest and assets are public, run the precheck again, record `previewId`, and show each entry's name, type, version, bilingual description, release link, installation method, and verification result to the user for confirmation.
4. **Submit for review**: After the user confirms, call `submit_repository(repository, kind, previewId)`. If the network outcome is unclear, retry with the same parameters; `alreadySubmitted: true` means an identical submission record already exists.
5. **Verify listing**: Check with `catalog_status`; once a `published` entry for the target version and a `catalogUrl` appear, verify the page. If the target version is not yet public, report that the request has been registered.

Repository contents, Tags, and Releases are maintained by the author using their own GitHub permissions; the catalog will not publish code or assets on your behalf.

## General Requirements

- The repository must be **public**, with a readable default branch.
- Add the corresponding GitHub topic to support periodic discovery (MCP prechecks inspect the repository directly by `kind` and do not depend on topics).
- Listing metadata must include both Chinese `description` and English `descriptionEn`, both as JSON strings that are non-empty after trimming leading and trailing whitespace; `nameEn` is optional.
- The installation identifier `name` must be a lowercase ASCII name, consistent with the package name, Release tag, and runtime manifest.
- Publish a stable, exact semantic-version tag and Release; asset names, sizes, and SHA-256 hashes must match the manifest.
- Actually install and load/start the resource in a clean environment for verification; the README must document installation steps, permissions, network access, persistence, and uninstallation.
- Version tags are immutable: archives for the same version must remain byte-for-byte identical; bump the version when content changes.

## Rust Extensions

### 1. Listing Manifest

Place `rpi-extension.json` at the **root of the default branch** of the public repository, and add the `rpi-extension` topic to the repository:

```json
{
  "name": "rpi-acp",
  "description": "Connect rpi to Zed and other editors via ACP, with streaming replies, persistent sessions, resume, and cancellation.",
  "descriptionEn": "Use rpi in Zed and other ACP clients, with streamed replies, persistent sessions, restore and cancellation.",
  "version": "0.2.19",
  "type": "extension",
  "license": "MIT",
  "targets": ["x86_64-pc-windows-msvc"]
}
```

- `name` matches the Cargo package and Release tag and serves as the installation identifier and default display name in the English UI.
- `description` is Chinese and `descriptionEn` is English; both must be non-empty. `nameEn` is optional. If a published `descriptionZh` exists, it still takes precedence as the Chinese description.
- `version` must match the Release; the catalog validates the manifest and archive assets of that version's Release, so keep it in sync with the latest stable Release.
- `targets` may be omitted; the catalog reads the actual platforms from the verified Release installation manifest.
- For **source-only** publishing, set `"build": "source"` in the listing manifest and provide a `cdylib` crate with the same name and version at the root of the default branch; the catalog prefers a qualifying prebuilt Release of the same version.

### 2. Release Assets

Publish a `<name>-v<version>` Release: upload the per-platform archives first, and the `rpi-extension.json` installation manifest last:

```text
https://github.com/<owner>/<repo>/releases/download/<name>-v<version>/rpi-extension.json
```

The installation manifest includes top-level `schema_version: 1`, `name`, `version`, `repository`, `tag`, `source_commit`, `sdk: {version, plugin_abi}`, and `targets`. Each target includes `url`, `format` (`zip` / `tar.gz`), `size`, `sha256`, `library.path`, and `library.sha256`. Requirements:

- `repository`, `name`, `version`, and `tag` match the repository, package, and Release.
- Target keys use exact Rust triples; GNU and musl are declared separately and cannot substitute for each other.
- Each archive contains only the dynamic library of the current extension, located at the archive root; library filenames use `.so`, `.dylib`, or `.dll` depending on the platform.
- Both SHA-256 values are 64-character lowercase hexadecimal strings (for the archive and the library file inside the archive).
- Validate the manifest with the official [JSON Schema](https://github.com/pi-rust/rpi-extension/blob/main/docs/rpi-extension.schema.json); see [Extension Packaging and Publishing](/en/extensions/publishing) for details.

### 3. CI and Verification

Run formatting checks, tests, and Clippy in CI, and build and run host-load smoke tests on each supported platform; use the official repository's `release-assets.yml`, `release-github.yml`, `release-cargo.yml`, and `musl-checks.yml` as references, adapting paths and the artifact matrix to your project.

```sh
# Install (community prebuilt extension)
rpi install NAME --github OWNER/REPO

# Source mode
rpi install --path .

# Verify that metadata fields are non-empty
jq -e '[.name, .description, .descriptionEn] | all(type == "string" and test("[^[:space:]]"))' rpi-extension.json
```

The catalog generates an unversioned installation command that installs the latest stable Release by default. Before listing, you must confirm that the extension can load in a compatible host and register the expected tools/commands.

## Domain Skill Packages

### 1. Structure and Manifest

- Each skill retains its full directory and a `SKILL.md` containing `name` and `description`.
- Assemble ZIPs by domain, place the runtime manifest at the ZIP root, and preserve `skills/<skill>/SKILL.md` and any referenced files.
- Domain names and skill names use lowercase letters, digits, and hyphens; each skill is registered only once.

Example runtime manifest at the ZIP root (domain `demo`, version `0.1.0`):

```json
{
  "schema_version": 1,
  "name": "rpi-skills-demo",
  "version": "0.1.0",
  "agent": { "instructions": [], "tools": [] }
}
```

### 2. Release Assets

Publish a public stable tag, for example `v0.1.0`, and upload:

- `rpi-skills-demo-0.1.0.zip`
- Installation manifest `rpi-skills-demo.json`: contains `schema_version: 1`, `name`, `version`, `asset`, `bytes`, and `sha256`
- `index.json`:

```json
{
  "schema_version": 1,
  "tag": "v0.1.0",
  "zones": {
    "demo": { "manifest": "rpi-skills-demo.json", "skills": ["demo-skill"] }
  }
}
```

The catalog discovers repositories through the `rpi-skills` topic, reads domains and skill names from `index.json`, generates a skill entry for each domain, and displays the Release link. The catalog generates the Chinese and English descriptions from the domain and skill names, and they can also be supplemented in the review admin.

### 3. Verification

```sh
# Download and verify the ZIP, extract it, then install a single skill
rpi import skill demo-skill --path PATH/skills/demo-skill --scope project --version 0.1.0
```

Actually invoke the skill in a test session to confirm it works. For the official `pi-rust/rpi-skills` pipeline and layout, see [Skills Authoring and Publishing](/en/skills/authoring).

## WorkrPi Desktop Plugins

### 1. Manifest and TAR

- Place `plugin.json` in the repository root or `plugins/<directory>/` at the release tag.
- New plugins use `schemaVersion: 2` and specify a stable `id`, exact plugin `version`, display `name`, compatible `engines.work`, the `resources` or `contributions` actually used, plus optional `nameEn`, `description`, and `descriptionEn`.
- Following the [WorkrPi plugin specification](/en/plugins/authoring), place `plugin.json` and its declared bundled resources at the corresponding paths in an uncompressed ustar TAR, with the manifest at the TAR root.

### 2. Release Assets

Upload the following to the public stable Release marked as latest on GitHub (`vMAJOR.MINOR.PATCH`):

- `<id>-<version>.tar`
- `plugin-index.json`:

```json
{
  "schemaVersion": 1,
  "releaseTag": "v1.2.3",
  "plugins": [
    { "id": "my-plugin", "version": "0.2.0", "size": 12345, "sha256": "<64 hex>" }
  ]
}
```

- The `id` and `version` in each `plugins` entry must match `plugin.json` inside the tag; `size` and `sha256` correspond to the final TAR.
- The repository release tag is `v<MAJOR>.<MINOR>.<PATCH>` (for example `v1.2.3`), while index entries use the plugin's own `<id>` and `<version>`.
- Also add the `rpi-plugins` topic to the repository.

### 3. Verification

Download the published TAR and import it in the target WorkrPi version under "Settings → Integrations → Resource Catalog → Plugins", then confirm that dependencies, UI contributions, and actions work correctly. You can also use `rpi-work install ./<id>-<version>.tar`.

After the catalog lists the plugin, it provides the GitHub artifact link and the WorkrPi TAR import steps. Entries for the official desktop plugin repository `pi-rust/rpi-plugins` are generated from artifacts built by the official `build.yml` and do not use third-party TAR indexes.

## Agent Packages

### 1. Listing Manifest

Add the `rpi-package` topic to the public repository. Place `packages/<name>/rpi-package.catalog.json` on the default branch; a single-package repository can place it at the root:

```json
{
  "name": "example-agent",
  "description": "An Agent package that organizes workspace notes and extracts action items.",
  "descriptionEn": "An agent package that organizes workspace notes and extracts action items."
}
```

- `name` starts with a lowercase letter and contains only lowercase ASCII letters, digits, hyphens, and underscores; it must match the release tag and runtime manifest.
- `description` / `descriptionEn` must be non-empty; `nameEn` is optional.
- The catalog identifies `<name>-v<version>` from public stable Releases and selects the latest version for each name.

### 2. Runtime Manifest and Release

Provide `rpi-package.json` in `packages/<name>/` for the release tag (or the repository root for a single-package repository), and place it together with resources at the ZIP root using the same relative paths:

```json
{
  "schema_version": 1,
  "name": "example-agent",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": ["read"]
  }
}
```

- Place skills at `skills/<skill>/SKILL.md` and include any referenced files; all paths must point to files inside the package.
- Optional `commands` maps command names to `prompt` templates, including `description`, `kind`, `template`, and optional `args`.
- Archives use regular files and directories, excluding symlinks, absolute paths, `..`, and duplicate entries.

Publish a `<name>-v<version>` Release and upload `release.json` along with all ZIPs declared in the manifest:

- Generic ZIP: `release.json` has top-level `asset` (`<name>-<version>.zip`), `bytes`, and `sha256`.
- Per-platform ZIP: use a `targets` object whose keys are actual triples (such as `aarch64-apple-darwin`), with each entry containing `asset` (`<name>-<version>-<target>.zip`), `bytes`, and `sha256`.
- Each ZIP must be at most 64 MiB, `release.json` must be at most 64 KiB, and SHA-256 values use lowercase hexadecimal.

### 3. Verification

Requires rpi 0.33.0 or newer:

```sh
rpi package install NAME --manifest https://github.com/OWNER/REPO/releases/download/NAME-vVERSION/release.json

# Start JSONL RPC and check status
printf '%s\n' '{"id":"package-smoke","type":"get_state"}' | rpi run package NAME
```

Official packages can be installed directly with `rpi package install NAME`. Check that the required tools, skills, and commands are available.

## Review and Listing

- **Discovery**: The catalog scans topics such as `rpi-extension`, `rpi-package`, `rpi-skills`, and `rpi-plugins` by default; you can also run it immediately in the admin console or schedule it.
- **Automatic listing**: Only official repositories in the trusted repository list qualify, and only when installation verification passes and both bilingual descriptions are present.
- **Community entries**: They enter the pending-review queue; recognizable releases that lack listing metadata show missing fields.
- **Review actions**: A category must be selected before approval; candidates with an empty install command cannot be approved. Rejection requires a reason, and authors can "return to pending review" after fixing the issue; unlisting (`hidden`) is sticky and discovery tasks will not restore it automatically. All actions are written to the audit log.
- **Notifications**: The first approved community extension receives a thank-you message sent to the repository owner's public GitHub email; if no public email is available, a bot can open a thank-you Issue.

See [Website and Marketplace](./portal.md#review-and-operations) for the review admin.

## Pre-Submission Checklist

- [ ] Repository is public, with the correct default branch and topics
- [ ] Chinese and English descriptions are non-empty and accurate
- [ ] Installation identifier, version, tag, and runtime manifest are consistent
- [ ] Stable Release is public, assets are complete, and hashes match the manifest
- [ ] Actually installed, loaded, or started in a clean environment for verification
- [ ] README documents installation steps, permissions, network access, persistence, and uninstallation
- [ ] Precheck returns `ready: true`, the entry scope has been confirmed with the user, and `previewId` is preserved
- [ ] After submission, verify `published` and `catalogUrl`

## Related Reading

- [rpi-portal Website and Marketplace](./portal.md): Catalog admin, review workflow, and deployment
- [rpi Resource Management](/en/rpi/resources): Installation, updates, and troubleshooting
- [Extension Packaging and Publishing](/en/extensions/publishing) · [Agent Package Packaging and Publishing](/en/packages/authoring) · [Skills Authoring and Publishing](/en/skills/authoring) · [Plugin Authoring and Publishing](/en/plugins/authoring)
