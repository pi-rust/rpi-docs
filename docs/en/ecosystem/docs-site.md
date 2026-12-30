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

## Write a blog post {#blog}

Run these commands from the repository root. Replace `my-first-post` with a short URL slug made of lowercase letters, digits and hyphens.

```sh
npm run blog:new -- my-first-post
npm run docs:dev
```

The first command creates `my-first-post.draft.md` in `docs/blog/posts/` and `docs/en/blog/posts/`. It will not overwrite a draft or published article. Open the local preview URL printed by VitePress and select **Blog** to preview your drafts. Git ignores these draft files and production builds exclude them. Files in `docs/public/` are public even when only a draft references them.

Use a plain `#` heading for the title and a quoted `YYYY-MM-DD` date for sorting. Optional fields include `description` for the summary, `author` for the byline, `tags` for a list of topics and `cover` for an image path such as `/images/blog/tool-events.svg`. See the [first article](https://github.com/pi-rust/rpi-docs/blob/main/docs/en/blog/posts/tool-events.md) for an example.

When both translations are ready, rename each file from `my-first-post.draft.md` to `my-first-post.md`. Keep the same filename in both languages so the language switch opens the matching article. Run `npm run docs:build`, then commit the posts and images and push to `main`. The [blog index](/en/blog/) lists posts by descending date. The date controls ordering only. Publication happens on deployment.

## Maintaining Recent Updates

Both languages of [Recent Updates](/en/updates/) share `docs/.vitepress/updates.mjs`. Group entries by the UTC date of the GitHub release’s `published_at` field, newest first. Each `entry` takes a repository, tags and summaries in Chinese and English. Pass `preview` for prereleases or `commit` with a full commit SHA for repository changes. Separate related tags with spaces only when they share a repository, date and channel. Each gets its own source link.

Update the coverage dates in `docs/updates/index.md` and `docs/en/updates/index.md`. Check the source links, repository filters and search in both languages after building.

## Search visibility and AI discovery {#search-visibility}

The production build generates [robots.txt](https://rpi-docs.bigfisharc.cn/robots.txt), a [sitemap](https://rpi-docs.bigfisharc.cn/sitemap.xml) and a bilingual [llms.txt guide](https://rpi-docs.bigfisharc.cn/llms.txt). The guide directs readers and retrieval tools to public documentation. Indexing and citation depend on each service.

- Write a clear first paragraph. Use `description` in frontmatter for a more specific summary, and `title` if the heading needs context in search results. Keep the same article path across languages.
- `docs/.vitepress/seo.mjs` generates canonical URLs, `hreflang`, Open Graph tags and JSON-LD. Directory URLs end in `/` and regular pages use `.html`. Untranslated archives and reports omit alternate language tags. Their language switch opens the other locale’s homepage. Drafts stay out of production. Archived copies, redirects and the error page are excluded from indexing. Existing public URLs stay available.
- To change the guide selection, edit `guideRoutes` in that module. After `npm run docs:build`, run `python3 scripts/check_seo.py` to validate the generated HTML, image references, sitemap and guide links. The workflow runs this offline check before publishing.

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

The documentation site uses a separate website ID on [self-hosted Umami](https://stat.laofu.online). `script.js` reports page views and performance. On allowed hosts, `recorder.js` uses the same ID for sampled session replays and heatmaps. Recordings can include visible page content, clicks, scrolling and navigation. The recorder masks form input. Review sampling, masking and recording duration in **Replays & Heatmaps**.

- Configure `UMAMI_SCRIPT_URL`, `UMAMI_RECORDER_URL`, `UMAMI_WEBSITE_ID` and `UMAMI_DOMAINS` at build time. The recorder defaults to `recorder.js` next to the tracker. The comma-separated domain list defaults to `rpi-docs.bigfisharc.cn`.
- In the browser network panel, check `/api/send` for `event` and `performance` requests. The recorder reads `/api/websites/<website-id>/recorder`. Sampled sessions send `record` or `heatmap` to `/api/record`. Each feature samples independently, so a single visit may show neither request.
- Ad slot components are disabled by default; after setting `VITE_ADS_ENABLED=true` in the build environment, connect the ad script in `docs/.vitepress/theme/AdSlot.vue`. Placements are distinguished by `data-ad-placement` (below the homepage hero, after the document body, and at the bottom of the sidebar).

## Content Conventions

- One page per topic; start by explaining what it can do, then provide steps, examples, and caveats.
- Keep commands directly copyable and executable; use code formatting for paths, identifiers, and field names.
- Installation and operation follow the latest README and source code of each repository; if the online documentation differs from the installed version, the Git tag for that version and the documentation in the repository take precedence.
- Use absolute in-site paths for cross-project links (Chinese `/extensions/catalog`, English `/en/extensions/catalog`), and point external links to the official repository or submission page.
- Do not write raw double-brace template syntax in body text or code blocks; Vue treats it as interpolation and drops it. For placeholders in docs, use `<code v-pre>&#123;&#123;example&#125;&#125;</code>` or describe them in words inside code blocks.
- When updating a Chinese page, update the corresponding `docs/en/` page as well so both languages stay in sync.
