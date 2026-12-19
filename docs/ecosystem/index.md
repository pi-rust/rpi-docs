# 生态、市场与文档站

rpi 生态由一组职责清晰的项目组成：运行时与 CLI、扩展、Agent Package、技能、桌面/移动端、桌面插件、官网与扩展市场，以及本资料站。这一部分介绍这些项目如何协作、如何把资源发布并收录到官网目录，以及如何维护文档站。

| 项目 | 作用 | 文档 |
| --- | --- | --- |
| `pi-rust` | rpi CLI、运行时、SDK 与插件 ABI | [rpi 文档](/rpi/) |
| `rpi-extension` | 官方 Rust 原生扩展包（35 个可安装扩展）与预编译发布 | [扩展目录](/extensions/catalog) |
| `rpi-package` | 官方 Agent Package（`rpi-help`、`rpi-devflow`、`blogs`）与镜像发布 | [Agent Packages](/packages/) |
| `rpi-skills` | 官方技能库（4 个领域、54 个技能）与按领域 ZIP 发布 | [技能](/skills/) |
| `rpi-work` | WorkrPi 桌面端、移动端、节点服务与 `rpi-work` CLI | [WorkrPi](/workrpi/) |
| `rpi-plugins` | 20 个 WorkrPi 桌面插件、构建与发布流水线 | [桌面插件](/plugins/) |
| `rpi-portal` | 官网与扩展市场：静态网站、市场 API、审核后台、目录 MCP | [官网与市场](./portal.md) |
| `rpi-agents` | 商业 Agent 产品（博客写作助手 `blog-writer`） | [博客写作助手](/packages/blog-writer) |
| `rpi-docs` | 本资料站（VitePress），自动部署到 NAS RustFS | [文档站维护](./docs-site.md) |

## 资源流转全景

```text
作者仓库（公开 GitHub）
  │  rpi-extension.json / rpi-package.catalog.json / plugin.json / index.json
  │  GitHub Release 资产（归档 + install manifest / release.json / TAR）
  ▼
GitHub topic 发现（rpi-extension / rpi-package / rpi-skills / rpi-plugins）
  │  rpi-portal backend：校验清单、平台、归档大小与 SHA-256、运行时清单
  ▼
审核后台（/admin）→ 通过/驳回/下架/恢复 → 公开 API /api/packages
  │
  ├─ 官网静态站与 data/packages.json 回退快照
  ├─ WorkrPi 资源目录与 rpi 安装器读取目录/发行清单
  └─ 目录 MCP（/api/agent/mcp）：查重、预检、提交审核
```

国内镜像链路：

- 扩展归档/清单：`https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`（扩展、Web、bundle）
- Agent Package：`https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`
- 技能领域包：`https://assets.bigfisharc.cn/rpi-skills/releases/<tag>/`
- 桌面插件：`https://assets.bigfisharc.cn/rpi-plugins/releases/download/<releaseTag>/`
- 客户端始终以 GitHub 清单为权威来源，CDN 只作为可选的归档加速源。

## 四类可收录资源

| 类型（`kind`） | 发现 topic | 收录元数据位置 | 安装 / 运行资产 | 官方安装入口 |
| --- | --- | --- | --- | --- |
| `extension`（Rust 扩展） | `rpi-extension` | 默认分支根目录 `rpi-extension.json` | `<name>-v<version>` Release：各平台归档 + `rpi-extension.json`（或 `"build":"source"`） | `rpi install NAME` / `rpi install NAME --github OWNER/REPO` |
| `skills`（领域技能包） | `rpi-skills` | 稳定 Release `index.json` 中的领域与技能 | `<zone>-<version>.zip`、`<zone>.json`、`index.json` | `rpi skills install NAME --path PATH --scope project` |
| `plugin`（WorkrPi 桌面插件） | `rpi-plugins` | 发布 tag 内 `plugin.json`（根目录或 `plugins/<dir>/`） | `<id>-<version>.tar` + `plugin-index.json` | WorkrPi 导入 TAR / `rpi-work install` |
| `package`（Agent 集合包） | `rpi-package` | `packages/<name>/rpi-package.catalog.json`（单包可放根目录） | `<name>-v<version>` Release：`release.json` + ZIP | `rpi package install NAME --manifest URL`；官方包直接 `rpi package install NAME` |

所有类型共同要求：仓库公开、中英文简介非空（`description` 与 `descriptionEn`）、稳定版本标签、资产可校验、实际安装/加载测试通过。详细字段、示例与检查清单见 [如何收录](./submit.md)。

## 官方与社区

| 角色 | 行为 |
| --- | --- |
| **官方可信仓库** | 列入目录 `trusted_repos`，显示官方标记，免审；仍需通过安装校验与双语简介检查才自动上架 |
| **社区仓库** | 通过 topic 或 MCP 提交进入待审核队列；由维护者在后台审批、驳回或下架 |
| **作者修复** | 根据预检的 `errors`、`missingMetadata`、`notes`、`installation` 补齐资料并重新发布；被驳回的条目可放回待审核 |
| **目录维护者** | 审核分类与文案、运行发现/指标同步、导出静态快照、管理审计与通知 |

目录公开 API 只返回 `published` 状态；下架是黏性的，发现任务不会把 `hidden` 改回已上架。

## 官网与扩展市场（rpi-portal）

- **官网静态站**：首页、文档、指南、扩展目录、对比、博客、赞助、收录引导；零构建原生 ES Module，静态快照回退。
- **市场 API**：Rust（axum + sqlx + PostgreSQL），提供 `/api/packages`、`/api/packages/{name}`、`/api/health`、`/api/meta` 与审核接口。
- **审核后台**：包管理、分类管理、采集与同步、审计日志。
- **目录 MCP**：`https://rpi.bigfisharc.cn/api/agent/mcp`（Streamable HTTP，免登录），供 Agent 查重、预检并提交审核。
- **目录统计**：crates.io 版本/下载量与 GitHub Release 资产下载量，按 tag 前缀归属到具体包，保存每日快照并可查看趋势。
- **部署**：Caddy（静态站 + `/api`、`/admin` 反代）+ NAS PostgreSQL；后端本地交叉编译为 Docker 镜像，服务器只做 `docker load` 与 `compose up`。

详见 [官网与扩展市场](./portal.md)。

## 文档站（rpi-docs）

- 47+ 个 Markdown 页面，使用 VitePress 构建；按分区自动切换顶部导航与侧边栏。
- 本资料站覆盖 7 个分区：rpi、扩展（含 35 个详解页）、Agent Packages、技能、WorkrPi、桌面插件、生态与收录。
- 推送到 `main` 后 GitHub Actions 自动构建并同步到 NAS RustFS 的 `rpi-docs` 桶，经 Caddy → NAS Nginx → RustFS 提供访问。
- 支持 PWA 安装、本地搜索、Umami 统计与可开关的广告位组件。

详见 [文档站维护](./docs-site.md)。

## 如何收录

最短路径：

1. 按资源类型准备仓库元数据、运行时清单与稳定 Release 资产，并在干净环境验证安装。
2. 在项目中让 Agent 调用目录 MCP，或手动按 [如何收录](./submit.md) 的流程操作：`catalog_status` 查重 → `preview_repository` 预检 → 修复并发布 → 展示预检结果给用户确认 → `submit_repository(repository, kind, previewId)`。
3. 在审核后台通过后，用 `catalog_status` 核对 `published` 与 `catalogUrl`，检查公开页面。

## 相关阅读

- [如何收录](./submit.md)：四类资源的完整提交规范与检查清单
- [官网与扩展市场（rpi-portal）](./portal.md)：目录后台、审核流程与部署
- [文档站维护](./docs-site.md)：本地开发、自动发布、统计与广告位
- [扩展打包与发布](/extensions/publishing) · [Agent Package 打包与发布](/packages/authoring) · [技能编写与发布](/skills/authoring) · [插件编写与发布](/plugins/authoring)
