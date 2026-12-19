# Ecosystem, Marketplace, and Documentation Site

The rpi ecosystem consists of a set of projects with clear responsibilities: the runtime and CLI, extensions, Agent Packages, skills, desktop/mobile clients, desktop plugins, the official website and extension marketplace, and this documentation site. This section explains how these projects work together, how resources are published and listed in the official catalog, and how the documentation site is maintained.

| Project | Role | Documentation |
| --- | --- | --- |
| `pi-rust` | rpi CLI, runtime, SDK, and plugin ABI | [rpi Documentation](/en/rpi/) |
| `rpi-extension` | Official Rust native extension packages (35 installable extensions) and prebuilt releases | [Extension Catalog](/en/extensions/catalog) |
| `rpi-package` | Official Agent Packages (`rpi-help`, `rpi-devflow`, `blogs`) and mirror releases | [Agent Packages](/en/packages/) |
| `rpi-skills` | Official skills library (4 domains, 54 skills) and per-domain ZIP releases | [Skills](/en/skills/) |
| `rpi-work` | WorkrPi desktop and mobile clients, node service, and `rpi-work` CLI | [WorkrPi](/en/workrpi/) |
| `rpi-plugins` | 20 WorkrPi desktop plugins, build and release pipeline | [Desktop Plugins](/en/plugins/) |
| `rpi-portal` | Official website and extension marketplace: static site, marketplace API, review admin, catalog MCP | [Website and Marketplace](./portal.md) |
| `rpi-agents` | Commercial Agent products (blog writing assistant `blog-writer`) | [Blog Writing Assistant](/en/packages/blog-writer) |
| `rpi-docs` | This documentation site (VitePress), automatically deployed to NAS RustFS | [Documentation Site Maintenance](./docs-site.md) |

## Resource Flow Overview

```text
Author repository (public GitHub)
  │  rpi-extension.json / rpi-package.catalog.json / plugin.json / index.json
  │  GitHub Release assets (archives + install manifest / release.json / TAR)
  ▼
GitHub topic discovery (rpi-extension / rpi-package / rpi-skills / rpi-plugins)
  │  rpi-portal backend: validates manifest, platform, archive size and SHA-256, runtime manifest
  ▼
Review admin (/admin) → approve/reject/unlist/restore → public API /api/packages
  │
  ├─ Official static site and data/packages.json fallback snapshot
  ├─ WorkrPi resource catalog and rpi installer read catalog/release manifests
  └─ Catalog MCP (/api/agent/mcp): duplicate check, precheck, submit for review
```

Domestic mirror pipeline:

- Extension archives/manifests: `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/` (extensions, Web, bundles)
- Agent Packages: `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`
- Skill domain packages: `https://assets.bigfisharc.cn/rpi-skills/releases/<tag>/`
- Desktop plugins: `https://assets.bigfisharc.cn/rpi-plugins/releases/download/<releaseTag>/`
- Clients always use the GitHub manifest as the authoritative source; the CDN is only an optional archive accelerator.

## Four Types of Listable Resources

| Type (`kind`) | Discovery topic | Listing metadata location | Install / runtime assets | Official installation entry point |
| --- | --- | --- | --- | --- |
| `extension` (Rust extension) | `rpi-extension` | `rpi-extension.json` at the root of the default branch | `<name>-v<version>` Release: per-platform archives + `rpi-extension.json` (or `"build":"source"`) | `rpi install NAME` / `rpi install NAME --github OWNER/REPO` |
| `skills` (domain skill package) | `rpi-skills` | Domains and skills in `index.json` of a stable Release | `<zone>-<version>.zip`, `<zone>.json`, `index.json` | `rpi skills install NAME --path PATH --scope project` |
| `plugin` (WorkrPi desktop plugin) | `rpi-plugins` | `plugin.json` in the release tag (root or `plugins/<dir>/`) | `<id>-<version>.tar` + `plugin-index.json` | WorkrPi TAR import / `rpi-work install` |
| `package` (Agent Package) | `rpi-package` | `packages/<name>/rpi-package.catalog.json` (a single-package repo may keep it at the root) | `<name>-v<version>` Release: `release.json` + ZIP | `rpi package install NAME --manifest URL`; official packages can use `rpi package install NAME` directly |

All types share the following requirements: the repository is public, the Chinese and English descriptions are non-empty (`description` and `descriptionEn`), there is a stable version tag, assets are verifiable, and actual install/load testing passes. For detailed fields, examples, and checklists, see [How to Get Listed](./submit.md).

## Official and Community

| Role | Behavior |
| --- | --- |
| **Official trusted repository** | Included in the catalog's `trusted_repos`, displays an official badge, and skips manual review; it is still automatically listed only after passing installation verification and the bilingual description check |
| **Community repository** | Enters the pending-review queue via topic discovery or MCP submission; maintainers approve, reject, or unlist it in the admin console |
| **Author fixes** | Complete missing information and republish based on the precheck's `errors`, `missingMetadata`, `notes`, and `installation`; rejected entries can be returned to pending review |
| **Catalog maintainer** | Reviews categories and copy, runs discovery/metrics sync, exports static snapshots, and manages audit logs and notifications |

The catalog's public API returns only `published` entries; unlisting is sticky—discovery tasks will not change a `hidden` entry back to listed.

## Official Website and Extension Marketplace (rpi-portal)

- **Official static site**: Home, docs, guides, extension catalog, comparisons, blog, sponsorship, and submission guide; zero-build native ES Modules with a static snapshot fallback.
- **Marketplace API**: Rust (axum + sqlx + PostgreSQL), providing `/api/packages`, `/api/packages/{name}`, `/api/health`, `/api/meta`, and review endpoints.
- **Review admin**: Package management, category management, discovery and sync, and audit logs.
- **Catalog MCP**: `https://rpi.bigfisharc.cn/api/agent/mcp` (Streamable HTTP, no login required), for Agents to check for duplicates, precheck, and submit for review.
- **Catalog statistics**: crates.io versions/downloads and GitHub Release asset downloads, attributed to specific packages by tag prefix, with daily snapshots and trend views.
- **Deployment**: Caddy (static site + `/api` and `/admin` reverse proxy) + NAS PostgreSQL; the backend is cross-compiled locally into a Docker image, and the server only runs `docker load` and `compose up`.

See [Website and Marketplace](./portal.md) for details.

## Documentation Site (rpi-docs)

- 47+ Markdown pages, built with VitePress; top navigation and sidebar switch automatically by section.
- This documentation site covers 7 sections: rpi, Extensions (including 35 detailed pages), Agent Packages, Skills, WorkrPi, Desktop Plugins, and Ecosystem and Submission.
- Pushing to `main` triggers GitHub Actions to build and sync to the `rpi-docs` bucket on NAS RustFS, served via Caddy → NAS Nginx → RustFS.
- Supports PWA installation, local search, Umami analytics, and optional ad slot components.

See [Documentation Site Maintenance](./docs-site.md) for details.

## How to Get Listed

Quickest path:

1. Prepare repository metadata, the runtime manifest, and stable Release assets for the resource type, and verify installation in a clean environment.
2. In the project, have an Agent call the catalog MCP, or follow the manual [How to Get Listed](./submit.md) workflow: `catalog_status` duplicate check → `preview_repository` precheck → fix and publish → show precheck results to the user for confirmation → `submit_repository(repository, kind, previewId)`.
3. After approval in the review admin, use `catalog_status` to verify `published` and `catalogUrl`, and check the public page.

## Related Reading

- [How to Get Listed](./submit.md): Complete submission specifications and checklists for the four resource types
- [Website and Extension Marketplace (rpi-portal)](./portal.md): Catalog admin, review workflow, and deployment
- [Documentation Site Maintenance](./docs-site.md): Local development, automated deployment, analytics, and ad slots
- [Extension Packaging and Publishing](/en/extensions/publishing) · [Agent Package Packaging and Publishing](/en/packages/authoring) · [Skills Authoring and Publishing](/en/skills/authoring) · [Plugin Authoring and Publishing](/en/plugins/authoring)
