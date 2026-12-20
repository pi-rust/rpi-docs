# Skill Catalog

This page lists all 54 skills across the four domains of `rpi-skills`. For installation, see [Skills Overview](./index.md#installing-skills).

For named skill installs, rpi 1.4.0 expects `rpi-skills-<domain>.json`. The v0.1.5 collection uses `<domain>.json`, which triggers `invalid Skill index entry`. Pin collection version `0.1.4` for named installs or import a directory for v0.1.5.

```sh
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
```

## rpi

Daily rpi usage, WorkrPi plugins, native extensions, resource management, and packaging and release.

| Skill | Purpose |
| --- | --- |
| `rpi-usage` | Practical entry point for rpi and WorkrPi: first launch, choosing a model, invoking skills, installing resources, and deciding whether to write a desktop plugin, native extension, or Agent Package |
| `rpi-resource-management` | Installing, inspecting, and updating Skills, Extensions, and Packages; project/global scopes, release manifests, local snapshots, and troubleshooting resources that are not visible in a session |
| `rpi-session-resources` | Configuring or troubleshooting native JSONL RPC session startup resources: `--resource-config`, `main_package`, persistent instructions, exact tool allowlist, `get_resource_state`, and skill visibility |
| `rpi-extension-authoring` | Writing, debugging, and verifying native Rust extensions with `rpi-plugin-sdk`: cdylib, ABI, tool/command registration, lifecycle, and `rpi dev` |
| `rpi-extension-packaging` | Preparing rpi installation and catalog discovery for Rust cdylibs: repository metadata, prebuilt manifests, and platform targets |
| `rpi-package-packaging` | Packaging skills, instructions, prompt commands, and optional native extensions into an Agent Package, and preparing catalog metadata |
| `rpi-architecture-boundaries` | When reviewing or modifying rpi Web/HTTP/ACP/native architecture, determining which layer features and data belong to |
| `rpi-release` | Releasing the rpi Rust workspace version: preflight checks, version bumps, tagging, GitHub Release, crates.io, installation channels, and website deployment |
| `workrpi` | Writing and troubleshooting WorkrPi desktop plugins: v2 `plugin.json`, GPUI mount points, extension/skill/Package dependencies, TAR packaging, and install/update |
| `work-basics` | Safely inspecting projects in WorkrPi, making small changes, and verifying results based on evidence |
| `resource-authoring` | Authoring standard resource-only Packages, Skills, or explicitly built extensions, and understanding persistent instructions and resource boundaries |
| `plugin-review-checklist` | Preparing review scope and regression checklists for code changes |

## rust

Rust topic skills covering the language core, design, error handling, concurrency, performance, and ecosystem.

| Skill | Purpose |
| --- | --- |
| `m01-ownership` | Ownership, borrowing, and lifetime issues; common borrow-checker errors such as E0382/E0597/E0506 |
| `m02-resource` | Smart pointers and resource management: `Box`, `Rc`, `Arc`, `Weak`, `RefCell`, `Cell` |
| `m03-mutability` | Mutability and borrow conflicts: E0596, E0499, E0502, etc. |
| `m04-zero-cost` | Generics, traits, and zero-cost abstractions; E0277/E0308/E0599, etc. |
| `m05-type-driven` | Type-driven design: typestate, `PhantomData`, newtype, marker traits, builders |
| `m06-error-handling` | Error handling: `Result`, `Option`, `?`, `unwrap`/`expect`, panic, and choosing between `anyhow`/`thiserror` |
| `m07-concurrency` | Concurrency and async: Send/Sync, threads, channels, async runtimes |
| `m09-domain` | Domain modeling: DDD, entities, value objects, aggregates |
| `m10-performance` | Performance optimization, benchmarking, profiling, and flame graphs |
| `m11-ecosystem` | Crate integration and ecosystem: Cargo, dependencies, features, module visibility |
| `m12-lifecycle` | Resource lifecycle design: RAII, `Drop`, connection pools, lazy initialization |
| `m13-domain-error` | Domain error design: error classification, recovery strategies, retries, and fallbacks |
| `m14-mental-model` | Mental models for learning Rust: how to understand ownership and the borrow checker |
| `m15-anti-pattern` | Anti-patterns, common pitfalls, and code smells in code review |
| `rust-borrow-triage` | Diagnose Rust borrow-checker errors and choose fixes that preserve ownership, lifetimes, and intended behavior |
| `rust-deps-visualizer` | Visualize Rust project dependencies as ASCII diagrams (`/deps-viz`) |
| `rust-error-handling` | Design or review `Result` types, error propagation, and recovery strategies across libraries and applications |

## writing

| Skill | Purpose |
| --- | --- |
| `technical-writing` | Draft or revise technical documentation, implementation notes, and release notes for a defined audience |

## blogs

Blog writing, charts, SEO, and operations skills, mainly used by the `blogs` package and blog projects.

| Skill | Purpose |
| --- | --- |
| `write-router` | General blog writing methodology: material processing, drafting and review methods, plus topic selection, stage order, skill invocation, and delivery routing |
| `content-strategy` | Plan topics, columns, and update schedules based on readers, existing articles, and source material |
| `blog-qa` | Final-draft and pre-publish acceptance: Zola metadata, links and image assets, build checks including drafts, plus fact checking, rendering, and visual acceptance |
| `blog-charts` | Produce reproducible line charts, bar charts, numeric comparison charts, and before/after screenshot comparisons |
| `visualize` | Create charts, flowcharts, timelines, and interactive explanations with evidential value |
| `archify` | Generate verified architecture diagrams, flowcharts, sequence diagrams, data-flow diagrams, state diagrams, ERDs, class diagrams, tree diagrams, timelines, and more |
| `diagram-design` | Branded architecture diagrams, architecture diff diagrams, current-state IT diagrams, flowcharts, sequence diagrams, state machines, ERDs, class diagrams, and more |
| `drawio-skill` | Create and edit editable `.drawio` / diagrams.net files |
| `mermaid` | Generate verified Mermaid diagrams for Markdown |
| `image` | Process blog covers, illustrations, and real screenshots: determine informative purpose, crop and redact, compress, and check body and share preview results |
| `ai-seo` | Optimize content to be cited by AI search engines or appear in AI-generated answers |
| `seo-audit` | Audit blog indexes, search entry points, article metadata, and links (based on actual HTML, Zola output, and authorized data) |
| `schema` | Check article JSON-LD and structured data without fabricating authors, organizations, ratings, or FAQs |
| `site-architecture` | Plan columns, navigation, and internal links around reader understanding and existing articles |
| `analytics` | Evaluate article readership and referrers based on existing Umami or exported data |
| `copywriting` | Write or rewrite marketing copy for home pages, landing pages, pricing pages, and more |
| `copy-editing` | Edit, review, and improve existing marketing copy, or refresh outdated content |
| `social` | Turn finished blog posts into social promotion drafts while preserving factual boundaries and sources |
| `community-marketing` | Build and use online communities to drive product growth and brand loyalty |
| `competitors` | Create competitor comparison or alternative pages for SEO and purchasing decisions |
| `competitor-profiling` | Research, profile, and analyze competitors from URLs |
| `customer-research` | Conduct, analyze, or synthesize customer research |
| `public-relations` | Public relations, media coverage, journalist outreach, and media strategy |
| `video` | Create, generate, and produce video content using AI tools or programmatic frameworks |

## Related Reading

- [Skills Overview and Installation](./index.md)
- [Authoring and Releasing Skills](./authoring.md)
- [The `blogs` package in rpi-package](/en/packages/blogs)
