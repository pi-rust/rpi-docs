---
description: "WorkrPi plugins register panels, entry points and templates through a TAR containing plugin.json. Learn how installation, permissions and upgrades affect resources."
---

# WorkrPi Desktop Plugins

[Explore the plugin map](./map.md) to find UI slots, panel APIs, permissions and manifest examples by desktop region.

Start with [Using desktop plugins](./usage.md) to check token usage, extract a JSON field, prepare a Git review, or ask the agent to open a panel.

WorkrPi desktop plugins are optional feature packages that can be installed in the desktop workbench. An uncompressed POSIX ustar TAR can combine:

- **Desktop UI contributions**: slash command templates, read-only settings panels, sidebar entries, and right-panel interactive panels
- **Native Agent Packages, standalone skills (SKILL.md), and prebuilt rpi extensions**
- Exact references to installed global resources (by name, version, and SHA-256)

[`pi-rust/rpi-plugins` Repository](https://github.com/pi-rust/rpi-plugins) · [Plugin Catalog (20)](./catalog.md) · [Authoring and Release](./authoring.md) · [How to Submit](/en/ecosystem/submit)

## How Plugins Work

```text
plugin.json (manifest)
  ├─ resources: package / skill / extension (bundled or global reference)
  ├─ contributions: promptTemplate / settingsPanel / ui entries
  └─ panels/component.json: interactive panel (HTML + declared host capabilities)
            │
            ▼
WorkrPi imports TAR → previews dependencies and permissions → user confirms → node installs native resources + desktop registration
            │
            ▼
Project tree entry / left-rail icon / right-panel tab / slash menu / plugin settings
```

- **TAR limits**: ≤32 MiB, ≤512 records, `plugin.json` ≤64 KiB; links, special entries, path traversal, case conflicts, GNU/PAX extended headers, and concatenated archives are prohibited.
- **Manifest schema**: `schemaVersion` is `1` or `2`; v2 supports desktop mount points and native resource dependencies. `id` is stable (up to 64 bytes), `version` is SemVer, and `engines.work` declares the compatible WorkrPi version range.
- **Resource sources**: `bundled` (a package / skill / extension inside the bundle, where extensions specify per-platform library files via `targets`) or `global` (reuse installed global resources by kind, name, version, and SHA-256).
- **Interactive panels**: HTML declared in `panels/component.json` calls restricted capabilities such as files, tasks, storage, drafts, network, scheduling, browser, usage, or Chromium through the host capability bridge; each capability must be authorized in the install preview and can be revoked in the plugin details.

## Installation and Upgrades

### Installing in WorkrPi

1. Open "Settings → Integrations → Resource Catalog → Discover Resources → Plugins", select a plugin, and click "Install" to view details; or click "Import Plugin TAR" in "Installed → Plugins".
2. Verify the plugin ID, version, bundled resources, dependencies, panel permissions, and archive SHA-256.
3. After confirmation, the node installs the native resources and reads them back, and the desktop writes the registration.
4. Once installed, open it from the corresponding entry (project tree, left-rail icon, right-panel tab, slash menu, or plugin settings).

Plugins with only UI contributions and no native resources can be registered directly; a TAR that declares native resources or dependencies requires an available `rpi` on the machine, and the node completes native installation and readback.

### Installing with the CLI

Download the `rpi-work-cli-*` archive for your platform from [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/releases/tag/v0.1.71). Verify it against the matching `.sha256`, extract it and add the directory containing `rpi-work` to `PATH`. Check with `rpi-work --help`.

Use `rpi-work search review` to confirm the review plugin is in the active index. Install it by short name.

```sh
rpi-work install review-workbench
rpi-work list
```

If the plugin is missing from the index, download its TAR from [plugin releases](https://github.com/pi-rust/rpi-plugins/releases), verify the SHA-256 and run `rpi-work install ./filename.tar` with the actual filename from the download directory. Use `rpi-work update review-workbench` to update it or `rpi-work remove review-workbench` to remove it.

For example, download and verify the TAR from [Token Usage 1.2.2](https://github.com/pi-rust/rpi-plugins/releases/tag/token-usage-v1.2.2), then grant the required permissions from the download directory.

```sh
rpi-work install ./token-usage-1.2.2.tar \
  --grant-panel desktop.usageNodes \
  --grant-panel desktop.queryUsageEntries \
  --grant-panel desktop.storage.get \
  --grant-panel desktop.storage.set \
  --grant-panel desktop.storage.delete
```

- `install`, `update`, and `remove` also accept a directory or a unique short name in the local registry; `update --all` skips plugins imported only from a TAR.
- If the desktop or a headless node is already using the same data directory, exit the local host before running CLI installation or updates; an open desktop reads registration changes when the window is reactivated.
- Disabling or removing a desktop plugin does not automatically delete global native resources still used by other projects or sessions; verify them separately in the Resource Catalog.

### Release Sources and Mirrors

| Source | Address |
| --- | --- |
| Default (GitHub) | `https://github.com/pi-rust/rpi-plugins/releases/latest/download/plugin-index.json` |
| CDN | `https://assets.bigfisharc.cn/rpi-plugins/releases/latest/download/plugin-index.json` |
| Desktop discovery page | Official website `/api/packages?type=plugin` aggregates official stable Releases and the legacy master index |

```sh
rpi-work install review-workbench --source cdn
rpi-work update review-workbench --source github
rpi-work search --source https://mirror.example/plugins/plugin-index.json
```

Environment variable `RPI_WORK_PLUGIN_INDEX_URL` overrides the default index, and `RPI_WORK_PLUGIN_CDN_INDEX_URL` overrides the CDN index. When downloading a TAR, versions are pinned per plugin Release, verifying archive size, SHA-256, manifest, identity, version, and Work compatibility range.

## Official Plugin Catalog

The repository currently contains **20 desktop plugins**. Most plugin READMEs mark a 0.2.0 candidate/preview status or enhanced preview; refer to the install preview page for the required WorkrPi version and permissions. See the [Plugin Catalog](./catalog.md) for detailed features, usage steps, and permissions.

| Category | Plugin | Main Purpose |
| --- | --- | --- |
| Projects and Code | [`project-runner`](./catalog.md#project-runner) | Run Git / Cargo / npm / Python checks and compare retest results, generating diagnostic drafts |
| Projects and Code | [`git-workbench`](./catalog.md#git-workbench) | Read-only review of Git status, diffs, and history; generate review/grouped commit suggestion drafts |
| Projects and Code | [`prompt-manager`](./catalog.md#prompt-manager) | Project prompt templates, variable substitution, favorites, and version history |
| Projects and Code | [`file-compare`](./catalog.md#file-compare) | File/directory comparison and three-way merge (saving replaces the left file) |
| Projects and Code | [`markdown-preview`](./catalog.md#markdown-preview) | Markdown panel for previewing, editing, and exporting static HTML |
| Projects and Code | [`data-toolbox`](./catalog.md#data-toolbox) | JSON / YAML validation, formatting, conversion, and JSON Pointer extraction |
| Projects and Code | [`project-knowledge`](./catalog.md#project-knowledge) | Search the workspace on demand and generate question drafts with citations |
| Projects and Code | [`log-diagnostics`](./catalog.md#log-diagnostics) | Filter logs, retest against a baseline, and restricted tracking |
| External Systems | [`api-client`](./catalog.md#api-client) | Public HTTPS GET request debugging, field assertions, and check configuration |
| External Systems | [`database-manager`](./catalog.md#database-manager) | SQLite schema inspection, parameterized read-only queries, and query plans |
| External Systems | [`docker-manager`](./catalog.md#docker-manager) | View Compose container status, health checks, and logs |
| External Systems | [`ssh-manager`](./catalog.md#ssh-manager) | Perform fixed read-only SSH checks after verifying host keys |
| External Systems | [`forge-review`](./catalog.md#forge-review) | Read GitHub / GitLab Issues, PRs/MRs, and CI status |
| External Systems | [`rpi-browser`](./catalog.md#rpi-browser) | Right-panel browser based on local Chromium / Chrome, preview version 0.4.0 |
| Collaboration and Operations | [`agent-group-chat`](./catalog.md#agent-group-chat) | Multi-agent discussion and `rpi-mess` shared rooms |
| Collaboration and Operations | [`rpi-agent-flow`](./catalog.md#rpi-agent-flow) | Goal decomposition, Bot collaboration, task reassignment, and team retrospectives (enhanced preview) |
| Collaboration and Operations | [`review-workbench`](./catalog.md#review-workbench) | Review plan templates and native review checklist |
| Collaboration and Operations | [`token-usage`](./catalog.md#token-usage) | Token usage, cache, cost trends, and session details |
| Collaboration and Operations | [`session-trace`](./catalog.md#session-trace) | Session call chains, model requests, tool results, and Langfuse Traces |
| Collaboration and Operations | [`job-scheduler`](./catalog.md#job-scheduler) | Project scheduled task panel (preview, requires node scheduling capability) |

### Notes on Versions and Preview Status

- Most 0.2.0 candidate packages' panels only write **reviewable session drafts** that the user sends manually; bundled skills (such as `work-sqlite-read-v2`, `work-compose-read-v2`, `work-ssh-check-v2`, `work-forge-read-v2`) run actual commands in the session and require `read` and `bash` enabled in the session along with the listed dependencies.
- `rpi-browser` 0.4.0 is a preview version and requires a WorkrPi build that includes `browser.toolbar`, the native `desktop.chromium` panel, and `chromium.*` tools; the TAR does not include the host implementation or browser binaries, and Windows is not supported yet.
- `job-scheduler` 0.2.x is a preview version and requires the node to provide six `node.scheduler.*` scheduling capabilities; on WorkrPi 0.1.39, the clock entry opens but new tasks are unavailable.
- `rpi-agent-flow` 0.52.0 is an enhanced preview, providing panels such as the Bot Collaboration Center, project setup wizard, stage association, task reassignment, scenario grouping, and team retrospective.
- Upgrading changes the plugin package digest, and the running state of the old package may no longer be queryable; wait for in-flight tasks to finish before upgrading. If an upgrade changes a native resource with the same name, handle existing versions and references first or use a new resource name.

### Command-Line Scheduled Tasks `rpi-cron`

The repository's `crates/rpi-cron` provides a native foreground scheduling extension, suitable for scheduled tasks that only need to run local commands or prompts:

```sh
cargo build --locked -p rpi-cron
rpi --extension <path-to-dynamic-library> --cron
rpi --cron-list
rpi --cron-run=git-status
rpi --cron=/path/to/jobs.json
```

The configuration file is `.rpi/cron.json`, supporting three schedule types — `cron` (five fields + fixed offset), `every` (fixed seconds), and `at` (one-time RFC 3339) — and two action types — `command` (argument array) and `prompt` (independent non-interactive rpi session, no tools by default). It supports up to 4 concurrent tasks, timeouts, merged missed triggers (`catchUp`), a state directory, and an interruption marker. See [the rpi-cron section of the Plugin Catalog](./catalog.md#rpi-cron) for details.

## Security and Permissions

- Panel permissions are declared by capability and authorized in the install preview; after a panel authorization is revoked, it cannot continue calling the corresponding host capabilities.
- All panels should only process user-visible, reviewable data; session drafts are sent manually by the user, and parameters and results may be passed to the model after sending.
- When bundled skills are installed as global resources, other projects may also discover them; after removing a plugin, verify any retained resources separately.
- External systems (databases, Docker, SSH, hosting platforms, APIs) use only authorized targets and redacted data; common credentials are hidden automatically, but not all sensitive content is guaranteed to be detected.
- Do not put production credentials in production projects; verify plugin behavior and permissions in an isolated project first.

## Authoring and Releasing Plugins

- For source layout, `plugin.json` fields, resources and UI contributions, `panels/component.json`, capability bridge calls, screenshot recipes, and TAR packaging scripts, see [Authoring and Release](./authoring.md).
- Release tags: stable `<plugin-id>-v<manifest-version>` and preview `<plugin-id>-v<manifest-version>-preview`; the ID and version in the tag must match one `plugin.json` in the same commit.
- Official CI builds and tests on the six macOS, Linux, and Windows ARM64 / x86_64 platforms, then produces multi-platform TARs, `.sha256` files, install indexes, screenshot indexes, and PNGs; stable release assets can be automatically mirrored to the CDN.
- For the process of submitting third-party plugins to the official catalog, see [How to Submit](/en/ecosystem/submit#workrpi-desktop-plugins).

## Related Reading

- [Plugin Catalog](./catalog.md): detailed descriptions of 20 plugins and rpi-cron
- [Authoring and Release](./authoring.md): manifest, panel permissions, TAR packaging, Release, and CDN
- [WorkrPi Resources, Extensions, and Plugins](/en/workrpi/desktop/resources): install, configure, and uninstall within the desktop
- [Extension Catalog](/en/extensions/): the 35 native extensions that plugins can carry
- [How to Submit](/en/ecosystem/submit)
