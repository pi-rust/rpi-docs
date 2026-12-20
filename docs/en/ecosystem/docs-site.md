# Documentation Site Maintenance (rpi-docs)

This documentation site is written with VitePress and deployed on NAS RustFS, accessible at `rpi-docs.bigfisharc.cn`. Repository: [github.com/pi-rust/rpi-docs](https://github.com/pi-rust/rpi-docs). The site provides two editions: **Simplified Chinese** at the root (`/`) and **English** at `/en/`. You can switch languages from the top navigation at any time; commands and code remain unchanged.

## Local Development

Requires Node.js 22 and npm:

```sh
npm ci
npm run docs:dev      # Local preview
npm run docs:build    # Build static output to docs/.vitepress/dist/
npm run docs:preview  # Preview the build locally
```

- Chinese Markdown lives in `docs/` (excluding `docs/en/`); English Markdown lives in `docs/en/`. Files, directory structure, and heading levels correspond one-to-one across both languages.
- Top navigation and sidebars are generated per language by `makeNav` / `makeSidebar` in `docs/.vitepress/config.mjs`; `locales` configures the root locale (`zh-CN`) and `/en/` (`en-US`).
- The theme, PWA manifest, Service Worker, and ad slot components live in `docs/.vitepress/theme/` and `docs/public/`; PWA install and ad slot labels follow the current language.
- The site supports phone, tablet, and widescreen reading; after installation to the home screen, it caches via the Service Worker.

## Adding or Adjusting Pages

1. Create both Chinese and English Markdown files, for example `docs/rpi/guide.md` and `docs/en/rpi/guide.md`.
2. Add entries for both languages in `makeSidebar` in `docs/.vitepress/config.mjs` (English paths use the `/en` prefix).
3. When adding a top-level section, create `docs/<project>/index.md` and `docs/en/<project>/index.md`, and add matching entries in `makeNav` and `makeSidebar`.
4. Internal links: Chinese pages use root-relative site paths (for example `/extensions/catalog`); English pages use `/en/...` (for example `/en/extensions/catalog`). Relative `.md` links resolve within each language directory.
5. English anchors must match English headings; use `{#english-slug}` when a stable anchor is needed.
6. Run `npm run docs:build` to check for broken links and verify the build.

## Automatic Deployment

After pushing to `main` or merging a PR into `main`, GitHub Actions runs `.github/workflows/deploy.yml`:

1. Install dependencies and build the static site.
2. Sync `docs/.vitepress/dist/` to the `rpi-docs` bucket on NAS RustFS via the S3-compatible interface, and delete old objects that have been removed.
3. Production access path: Caddy → NAS Nginx → RustFS; files do not pass through the application server's local directory.
4. After deployment, check the live pages, Service Worker, and Web App Manifest.

- PRs only run build verification and do not deploy.
- Pushing or merging to `main` deploys automatically.
- You can also manually run **Deploy documentation** in Actions; only the `main` branch deploys.

The repository's **Settings → Secrets and variables → Actions** needs:

| Type | Name | Purpose |
| --- | --- | --- |
| Variable | `RUSTFS_ENDPOINT` | RustFS HTTPS S3 endpoint (path-style) |
| Variable | `RUSTFS_BUCKET` | Documentation bucket name `rpi-docs` |
| Secret | `RUSTFS_ACCESS_KEY` | RustFS S3 access key |
| Secret | `RUSTFS_SECRET_KEY` | RustFS S3 secret key |

NAS-side configuration is stored in `deploy/`:

- `deploy/rustfs-bucket-policy.json`: allows anonymous read-only access to objects in `rpi-docs`; listing and writing are not allowed.
- `deploy/nas-nginx/rpi-docs.conf` and `deploy/nas-nginx/snippets/rpi-docs-proxy.conf`: directory index, 404 page, cache headers, and PWA file types.

## Analytics and Ad Slots

- Self-hosted Umami is used by default: the script comes from `https://stat.laofu.online/script.js`, the dedicated site is recorded as `rpi Docs`, and reporting only comes from `rpi-docs.bigfisharc.cn`.
- You can override `UMAMI_SCRIPT_URL`, `UMAMI_WEBSITE_ID`, and `UMAMI_DOMAINS` in the build environment.
- Ad slot components are disabled by default; after setting `VITE_ADS_ENABLED=true` in the build environment, connect the ad script in `docs/.vitepress/theme/AdSlot.vue`. Placements are distinguished by `data-ad-placement` (below the homepage hero, after the document body, and at the bottom of the sidebar).

## Content Conventions

- One page per topic; start by explaining what it can do, then provide steps, examples, and caveats.
- Keep commands directly copyable and executable; use code formatting for paths, identifiers, and field names.
- Installation and operation follow the latest README and source code of each repository; if the online documentation differs from the installed version, the Git tag for that version and the documentation in the repository take precedence.
- Use absolute in-site paths for cross-project links (Chinese `/extensions/catalog`, English `/en/extensions/catalog`), and point external links to the official repository or submission page.
- Do not write raw double-brace template syntax in body text or code blocks; Vue treats it as interpolation and drops it. For placeholders in docs, use `<code v-pre>&#123;&#123;example&#125;&#125;</code>` or describe them in words inside code blocks.
- When updating a Chinese page, update the corresponding `docs/en/` page as well so both languages stay in sync.
