---
description: "Learn how the rpi marketplace discovers and reviews extensions, skills, desktop plugins and Agent Packages, including its catalog API and release manifests."
---

# Official Website and Extension Marketplace (rpi-portal)

`rpi-portal` is rpi's official website and extension marketplace. It consists of three independent parts that share one catalog dataset:

| Directory | What it is | Technology |
| --- | --- | --- |
| `website/` | Official website (home / docs / guides / extension catalog / comparisons / blog / sponsorship / submission guide) | Zero-build static site, native ES Modules |
| `backend/` | Marketplace API + review API | Rust (axum + sqlx + PostgreSQL) |
| `admin/` | Review admin | Zero-build static front end, same-origin calls to `/api/admin/*` |

```text
market.bigfisharc.cn        Official website (static)
rpi.bigfisharc.cn           Live official website domain; /api/* reverse-proxied to backend
rpi-admin.bigfisharc.cn     Review admin (admin/) + /api/admin/*
```

[Source repository](https://github.com/pi-rust/rpi-portal) · [How to Get Listed](/en/ecosystem/submit)

## Local Development

### Static Site

No build required:

```sh
python3 -m http.server 4173 --directory website
# Open http://localhost:4173
```

When `/api/*` is unavailable, the front end falls back to the `website/data/packages.json` snapshot.

### Backend

Requires PostgreSQL 13+ (with the `pg_trgm` extension; migrations create it automatically):

```sh
docker compose up -d postgres            # Local development PostgreSQL (5433)
cd backend
export DATABASE_URL='postgres://rpi:rpi@127.0.0.1:5433/rpi_portal'
cargo run -- admin create --username admin
cargo run -- discover                    # Scan topics (optional)
cargo run -- serve --bind 127.0.0.1:8787 # http://127.0.0.1:8787
```

`serve` exposes both the public API (`/api/health`, `/api/meta`, `/api/packages`, `/api/packages/{name}`) and the review admin at `/admin`.

Environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| `DATABASE_URL` | `postgres://rpi:rpi@127.0.0.1:5433/rpi_portal` | Database connection string |
| `BIND_ADDR` | `127.0.0.1:8787` | Listen address |
| `GITHUB_TOKEN` | empty | Raises GitHub API rate limits (60 → 5000/h) |
| `COOKIE_SECURE` | `true` | Set to `0` for local HTTP debugging |
| `SESSION_HOURS` | `168` | Admin session lifetime |
| `DISCOVER_INTERVAL_HOURS` | `0` | Enable scheduled discovery when greater than 0 (initial seed) |

## Where Catalog Data Comes From

### Discovery

The admin collection task searches public repositories by topic:

| GitHub topic | Default-branch listing metadata | Installation metadata |
| --- | --- | --- |
| `rpi-extension` | `rpi-extension.json` at the root | Manifest and platform archives in the `<name>-v<version>` Release, or `"build": "source"` |
| `rpi-package` | `packages/<name>/rpi-package.catalog.json` (root allowed for a single-package repo) | `rpi-package.json`, `release.json`, and ZIPs in the release tag |
| `rpi-skills` | Domains and skills in `index.json` of a stable Release | `<domain>.json` and `<domain>-<version>.zip` for each domain |
| `rpi-plugins` | The official `pi-rust/rpi-plugins` reads from successful `build.yml` builds and `plugin.json` | GitHub artifact links and WorkrPi TAR import steps |

- Type detection must not rely on topics alone (repository authors can add them); the trusted repository list (`trusted_repos`) determines official badges and manual-review exemption.
- Official repositories can declare multiple entries in `catalog/packages.json`.
- Listing manifests consistently use `description` (Chinese) and `descriptionEn` (English); `nameEn` is optional. If a legacy `descriptionZh` exists, it takes precedence as the Chinese description.
- Official Agent Packages use `rpi package install NAME`; community Agent Packages use `rpi package install NAME --manifest URL`.
- Discovery tasks can be configured to run automatically, with an interval and the number of pages scanned per topic (1–10 pages).

```sh
cargo run -- discover --pages 3
```

### Validation and Approval

- Before listing, validate the Release manifest, assets, `release.json`, ZIP size and hashes, and runtime manifest.
- A category must be selected before approval; candidates with an empty install command cannot be approved.
- Community entries enter pending review; official trusted repositories can be listed automatically when installation verification passes and both bilingual descriptions are complete.
- The admin supports rejection (with a required reason), returning to pending review, unlisting (`hidden`, sticky; discovery tasks will not restore it), and restoring to listed status; all actions are written to `audit_log`.
- After a community or overseas entry passes review for the first time, a notification can be sent: configure `DISCOVERY_NOTIFY_TO` and SMTP environment variables, or set `GITHUB_ISSUES_TOKEN` to have the bot create a thank-you Issue.

### Metrics

- **crates.io**: `/api/v1/crates/{name}` → `max_version`, total downloads, and downloads over the last 90 days.
- **GitHub Release**: downloads are attributed to a specific package by tag prefix (`{name}-v*`, `{name}-*`, `{name}@*`, `{name}`), avoiding cross-counting in monorepos.
- Writes back `version`, `downloads_total`, `downloads_90d`, `github_downloads`, and `synced_at`.
- Scheduled metrics sync and daily snapshots in `metrics_daily`; the admin can view trend sparklines and version differences (flags when the crates version, GitHub version, and catalog version disagree).
- Multilingual fields: `name_zh / name_en / description_zh / description_en`; `name` is always the installation identifier, and the public API returns all four localized fields as well.

## Review and Operations

Admin pages (`admin/`):

- **Package management**: Status cards (pending review / listed / rejected / unlisted), filters by name, author, repository, type, category, and build mode; details show the install command, validation results, and missing fields.
- **Category management**: Create, edit, reorder, and hide; `slug` cannot be changed after creation; categories still referenced by packages cannot be deleted.
- **Discovery and sync**: Run GitHub discovery or download/version sync immediately, manage schedules, and view history; manual and scheduled tasks are single-flight (duplicate triggers return 409).
- **Audit log**: The latest 100 operation records, filterable by action type, with search by operator or target.

API examples:

```text
GET    /api/admin/categories
POST   /api/admin/categories
DELETE /api/admin/categories/{slug}
POST   /api/admin/metrics/sync
```

The admin console is at `rpi-admin.bigfisharc.cn` (static files deployed to `/var/www/rpi-admin`); login uses a Cookie session and `x-csrf`.

### Static Snapshot

```sh
cargo run -- export ../website/data/packages.json --meta ../website/data/packages-meta.json
```

Export listed packages and bilingual categories for pure static deployments and API failure fallback. After updating the catalog, re-export and upload these two files.

## Official Static Site Maintenance

- Homepage data: `website/data/site.json`; catalog: `data/packages.json`; docs: `data/docs.json`; blog: `data/blog.json`.
- Languages: `i18n.js`, `data/locales.json`, supporting `?lang=en|zh`.
- Production deployment uses the Taskfile at the repository root: `task rpi-deploy` (sync origin site, dual-domain Caddy config, optional CDN purge, public verification).
- Cache policy: HTML/JSON/Markdown revalidate every time with a 60-second shared cache; JS/CSS 300 seconds; images 1 day; internal paths and error responses `no-store`.
- The site is deployed behind Caddy, with `/api` and `/admin` reverse-proxied to the backend; `deploy/README.md` and `website/README.md` document the full steps.
- Analytics uses the Umami script and recorder from `stat.laofu.online`; configuration is controlled in the Umami admin console.

### Regression

```sh
python -m unittest discover -s scripts -p test_website.py -v
CADDY_BIN=/path/to/caddy python -m unittest discover -s scripts -p test_website.py -v
python scripts/verify-website.py https://rpi.laofu.online https://rpi.bigfisharc.cn
```

## Building and Deploying the Backend Image

The server only runs `docker load` + `compose up -d` and does not compile on the server:

```sh
# One-time setup
curl -L https://ziglang.org/download/0.13.0/zig-macos-aarch64-0.13.0.tar.xz | tar -xJ -C /tmp
cargo install cargo-zigbuild

# Cross-compile → docker build --platform linux/amd64 → save
TAG=0.1.29 tools/build-image.sh
# Output: .deploy/rpi-portal-api-0.1.29.tar.gz (about 7.5MB)
```

- The runtime image `backend/Dockerfile.runtime` only copies artifacts and does not compile inside the container.
- Entry point: Caddy (static site + `/api` and `/admin` reverse proxy); configuration is in `deploy/`.
- `Taskfile.yml` provides tasks for packaging, uploading, deploying, health checks, and data import/export.
- The toolchain is pinned to Rust 1.97.1 (`sqlx 0.7.4` has never-type inference issues on newer versions); the pin can be removed after upgrading to sqlx 0.8.
- Backup and restore: `pg_dump -Fc "$DATABASE_URL" > portal.dump`; `pg_restore -d "$DATABASE_URL" --clean --if-exists portal.dump`.

## Related Reading

- [How to Get Listed](/en/ecosystem/submit): Submission and verification for the four resource types
- [Official Website and Marketplace](https://rpi.bigfisharc.cn/)
