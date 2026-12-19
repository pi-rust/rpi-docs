# WorkrPi Plugin Authoring and Release

WorkrPi plugins are uncompressed POSIX ustar TAR archives. The archive root must contain a JSON manifest `plugin.json`, which can include:

- Desktop UI contributions (slash command templates, settings panels, sidebar entries, interactive panels)
- Native Agent Packages and standalone Skills
- Prebuilt rpi extensions (by platform/architecture)
- Exact references to installed global resources

See the repository's [PLUGIN_SPEC.md](https://github.com/pi-rust/rpi-plugins/blob/main/docs/PLUGIN_SPEC.md) for the complete specification, and [work-plugin-spec](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md) for the WorkrPi archive specification.

## Repository Layout

```text
Cargo.toml                         # workspace and shared dependencies
Cargo.lock                         # CI uses --locked
crates/
  review-core/                     # host-independent logic
  review-extension/                # rpi cdylib extension
plugins/<id>/
  plugin.json
  screenshots/                     # 3–10 release PNGs
  resources/                       # Package / Skill / native libraries
  panels/                          # Optional: interactive panel component.json and HTML
scripts/pack.py                    # assemble TAR and SHA-256
```

When native code is needed, add a `cdylib` under `crates/` and register tools, commands, or hooks through the pinned `rpi-plugin-sdk`; pure UI and text resources do not need a new crate. Use Rust 1.88+ and Python 3.10+.

## `plugin.json` Manifest

| Field | Rule |
| --- | --- |
| `schemaVersion` | `1` or `2`; v2 supports desktop mount points and native resource dependencies |
| `id` | Stable plugin ID; a single segment or dot-separated segments, up to 64 bytes; each segment starts with a lowercase letter, contains only lowercase letters, digits, and hyphens, and ends with a letter or digit |
| `version`, `name` | SemVer release version and a non-empty single-line Chinese display name; TAR bytes must be identical for the same ID and version |
| `engines.work` | Compatible WorkrPi version range, Cargo SemVer syntax |
| `resources` | Optional, up to 16 items; each resource name is unique |
| `contributions` | Optional; up to 8 items in v1 and up to 32 in v2; each item has a unique stable `id` and `type` |
| `screenshotCapture` | Screenshot capture recipe for the source manifest; required for stable releases and removed during packaging |
| `nameEn`, `descriptionZh`, `descriptionEn` | Bilingual website copy; removed during packaging |

The manifest must contain at least one resource, UI contribution, or v2 native resource dependency.

### Resource Sources

| `kind` | `source` convention |
| --- | --- |
| `package` | `{"type":"bundled","path":"resources/review-kit"}`, where the directory contains native Package content such as `prompts/`, `skills/`, and `themes/` |
| `skill` | `{"type":"bundled","path":"resources/review-checklist"}`, where the directory root contains `SKILL.md`, the YAML `name` matches the resource name, and `description` is non-empty |
| `extension` | `{"type":"prebuilt","targets":{"macos-aarch64":"resources/native/macos-aarch64/libexample.dylib"}}`, with a separate artifact path specified for each platform architecture |
| Any kind | `{"type":"global","sha256":"<64-digit hex>"}`, reusing the exact installed local resource; the digest comes from commands such as `rpi package list --scope global` |

### UI Contributions

- `promptTemplate`: `command` (without `/`), `label`, and `text`; fills the template into the draft from the slash menu.
- `settingsPanel`: `title` and a `fields` array (1–8 read-only fields, each `{ "label": "Field name", "text": "Description text" }`), showing usage notes in the plugin card. For example, `{"title":"Usage Example","fields":[{"label":"Entry","text":"Open the plugin panel from the project tree."}]}`.
- `ui`: v2 can add entries to the left project navigation via `sidebar.entries`; hosts that support `sidebar.rail.actions` can also show a left-rail icon (such as `icon: "clock"`), opening the same plugin's `inspector.tabs` tab via `openPanel`.

### Manifest Example

The following example is based on the official `review-workbench` plugin (excerpted fields):

```json
{
  "schemaVersion": 1,
  "id": "review-workbench",
  "version": "0.1.2",
  "name": "Review Workbench",
  "engines": { "work": ">=0.1.38, <0.2.0" },
  "resources": [
    {
      "kind": "package",
      "name": "review-workbench-kit",
      "version": "0.1.0",
      "source": { "type": "bundled", "path": "resources/review-kit" }
    },
    {
      "kind": "skill",
      "name": "review-workbench-checklist",
      "version": "0.1.0",
      "source": { "type": "bundled", "path": "resources/review-checklist" }
    }
  ],
  "contributions": [
    {
      "id": "review-plan",
      "type": "promptTemplate",
      "command": "review-plan",
      "label": "Draft Review Plan",
      "text": "Please list a review plan based on the current changes, including expected behavior, boundary conditions, and regression tests."
    },
    {
      "id": "usage",
      "type": "settingsPanel",
      "title": "Using Review Workbench",
      "fields": [
        { "label": "Desktop Template", "text": "Select /review-plan in the input box to fill the review plan into the draft." }
      ]
    }
  ]
}
```

- The main difference between `schemaVersion` 1 and 2 is that v2 supports desktop mount points (such as `sidebar.entries` and `sidebar.rail.actions`) and native resource dependencies; both can carry `resources` and `contributions`.
- The manifest must declare at least one resource, UI contribution, or v2 native resource dependency.
- `screenshotCapture` (local screenshot recipe) and `nameEn` / `descriptionZh` / `descriptionEn` (official website listing copy) are removed from the TAR install manifest during packaging.

### Interactive Panels

Add `panels/component.json` to the plugin directory, with an ID/version matching the plugin manifest; `panels[].entry` points to HTML under `panels/` (single entry ≤64 KiB). Panels call through the host capability bridge:

- Files: read, search, save
- Tasks: run, query status, observe workspace
- Storage: plugin-local storage read/write/delete
- Drafts: `desktop.insertDraft`
- Network: restricted GET
- Scheduling: `node.scheduler.*`, etc.
- Browser: `desktop.browser.*` category permissions (see [Embedded Browser and Web Automation](/en/workrpi/desktop/browser))
- Usage: `desktop.usageNodes`, `desktop.queryUsageEntries`
- Chromium: `desktop.chromium`

Panels must declare capabilities in the import preview and have the user authorize them; panel authorization can later be revoked on the plugin details page. When a capability is unavailable or permissions are insufficient, the host rejects the call.

## Packaging

TAR limits: ≤32 MiB, ≤512 records, `plugin.json` ≤64 KiB. Paths use portable ASCII filenames, at most 12 levels / 160 bytes; each segment allows letters, digits, dots, underscores, and hyphens; leading dots, trailing dots, Windows reserved names, case conflicts, `..`, links, special entries, PAX/GNU extended headers, and concatenated archives are prohibited.

Local build (using Apple Silicon macOS as an example):

```sh
cargo build --release --locked --workspace --target aarch64-apple-darwin
mkdir -p build/native/macos-aarch64
cp target/aarch64-apple-darwin/release/*.dylib build/native/macos-aarch64/
python3 scripts/pack.py --target macos-aarch64
```

- Single-platform package filenames end with `-local.tar` and are for testing only; a full package omits `--target` and reads artifacts under `build/native/<platform>-<arch>/`.
- macOS libraries are `.dylib`, Linux libraries are `.so`, and Windows libraries are `.dll`; they must be output to the root of Cargo's `release/` directory.
- You can also package manually with an uncompressed ustar archive, ensuring `plugin.json` is at the root.

## Screenshots and Website Copy

Prepare 3–10 real desktop screenshots for each plugin (16:9 landscape, recommended 1920×1080, ≤5 MiB each) and place them in `plugins/<id>/screenshots/`. The manifest's `screenshotCapture` records:

- `setup`: preparation needed after installation (test project, demo data, enabled native resources)
- `screenshots[]`: `file` (lowercase letters, digits, hyphens, PNG), `alt` (≤200 characters), `steps`, `expect`

Stable releases require complete screenshots; preview versions can release the install package first. Screenshots must come from the real running plugin and publicly shareable sample data.

## Local Installation and Verification

Import the TAR in WorkrPi "Settings → Integrations → Resource Catalog → Installed → Plugins", or:

```sh
rpi-work install ./my-plugin-local.tar
rpi-work list
rpi-work remove my-plugin
```

During installation, verify the ID, version, scope, archive SHA-256, bundled resources, and permissions. When upgrading, increment the manifest version; if you changed a native resource with the same name, first handle existing versions and references through the rpi native resource manager, or use a new resource name.

## Release and CDN

- Push a `<plugin-id>-v<manifest-version>` tag to release a stable version (for example, `agent-group-chat-v0.3.2`), or add a `-preview` suffix for a preview version. The ID and version in the tag must match one `plugin.json` in the same commit.
- GitHub Actions tests and builds the workspace on six platforms: macOS, Linux, and Windows on ARM64 and x86_64; after all pass, it generates multi-platform TARs, `.sha256` files, install indexes, screenshot indexes, and PNGs.
- Standalone release download path: `/releases/download/<tag>/<id>-<version>.tar`.
- Stable assets are automatically mirrored to the corresponding version path after RustFS is configured: `https://assets.bigfisharc.cn/rpi-plugins/releases/download/<releaseTag>/`, and verified by reading back over HTTPS.
- Required secrets: `RPI_RUSTFS_ENDPOINT`, `RPI_RUSTFS_BUCKET`, `RPI_RUSTFS_ACCESS_KEY`, `RPI_RUSTFS_SECRET_KEY`; `RPI_CDN_BASE_URL` can override the public CDN entry point. To re-upload a published stable version, manually trigger the workflow and fill in `cdn_release_tag`.

## Related Reading

- [Plugin Overview and Installation](./index.md)
- [Plugin Catalog](./catalog.md)
- [How to Submit](/en/ecosystem/submit)
- [WorkrPi Plugin Archive Specification](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md)
