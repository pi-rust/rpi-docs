# rpi 文档站

文档用 Markdown 编写，提供简体中文（`docs/`）与 English（`docs/en/`）两个版本。VitePress 为各项目生成静态 HTML，并根据 URL 与语言切换顶部导航和侧边栏。

## 本地开发

使用 Node.js 22 和 npm。

```sh
npm ci
npm run docs:dev
```

静态产物生成在 `docs/.vitepress/dist/`。构建后可在本地预览。

站点已经针对文档阅读做了排版适配，宽屏会扩大内容区，手机端会收紧边距并允许代码块和表格横向滚动。浏览器支持时，导航栏会出现安装入口。站点还提供 Web App manifest 和 Service Worker，安装后可以从主屏幕打开。

```sh
npm run docs:build
npm run docs:preview
```

## 验证扩展教程

中英文[工具教程](docs/extensions/first-tool.md)与[Provider 教程](docs/extensions/provider-authoring.md)直接引用 `examples/` 中的 Rust 源码。修改示例时同步检查两种语言的命令和预期输出。文档构建只读取源码，运行以下验证还需要 Rust 1.89 或更新版本、Python 3 和 rpi 1.4.0。`RPI_BIN` 可指定 rpi 的绝对路径。

```sh
cargo test --locked --manifest-path examples/rpi-text-stats/Cargo.toml
python3 examples/check_extension.py
```

脚本从 Cargo 构建消息定位两个动态库，在独立的临时目录运行本机 rpi。首次构建可能下载依赖。示例 Provider 不调用外部模型。预期输出为 `text_stats OK: bytes=10, scalars=6, lines=1`。

## 文档分区

| 分区 | 目录 | 内容 |
| --- | --- | --- |
| WorkrPi | `docs/workrpi/` | 桌面工作台、移动端、工作协同、无头节点、更新与开发 |
| rpi | `docs/rpi/` | 安装、终端使用、运行生命周期、配置、资源、SDK、排错 |
| 扩展 | `docs/extensions/` | 35 个扩展详解页（功能、源码、版本、crates.io 与 GitHub 下载量）、远程会话、分类指南、生命周期与事件钩子、编写与发布 |
| Agent Packages | `docs/packages/` | Package 概念、rpi-help、rpi-devflow、blogs、blog-writer、打包发布 |
| 技能 | `docs/skills/` | 技能概览、54 个技能目录、编写与发布 |
| 桌面插件 | `docs/plugins/` | 20 个 WorkrPi 插件目录、安装与编写发布 |
| 生态与收录 | `docs/ecosystem/` | 生态地图、如何收录、rpi-portal、文档站维护、术语与标记说明 |
| 最近更新 | `docs/updates/` | 按日期、仓库、版本或功能查阅发布与提交摘要。中英文共用 `docs/.vitepress/updates.mjs`，维护步骤见 [文档站维护](docs/ecosystem/docs-site.md#维护最近更新) |
| 博客 | `docs/blog/posts/` | 用 `npm run blog:new -- my-first-post` 创建双语 Markdown 草稿，见[博客写作说明](docs/ecosystem/docs-site.md#blog) |
| 捐赠 | `docs/donations/` | 顶部导航直达独立页面，原首页 `#donations` 保留入口。双语名单共用 `docs/.vitepress/donations.mjs`，按时间由早到晚追加脱敏昵称和人民币金额（单位为分） |

新增或修改文档时请同步更新 `docs/en/` 下的英文版本；在 `docs/.vitepress/config.mjs` 的 `makeSidebar` 中为两种语言添加入口（英文路径使用 `/en` 前缀）。英文页面的内部链接使用 `/en/...`，并保持锚点与英文标题匹配。

新增项目时，先建立 `docs/<项目名>/index.md` 与 `docs/en/<项目名>/index.md`，再在同一配置文件的 `makeNav` / `makeSidebar` 中添加两种语言的入口。

提交前运行 `npm run docs:build` 和 `python3 scripts/check_seo.py`。后者使用 Python 3 标准库，验证规范 URL、双语关联、页面摘要、结构化数据、分享图片和爬虫入口。见[搜索收录与生成式搜索](docs/ecosystem/docs-site.md#search-visibility)。

## 自动发布

推送到 `main` 或合并 PR 到 `main` 后，GitHub Actions 运行 `.github/workflows/deploy.yml`：安装依赖、构建静态站点，再通过 S3 兼容接口把 `docs/.vitepress/dist/` 直接同步到 NAS RustFS 的 `rpi-docs` bucket，并删除构建产物中已移除的旧对象。线上访问由 Caddy → NAS Nginx → RustFS 完成，文件不再经过应用服务器本地目录。

- PR 只运行构建验证，不执行部署。
- 推送或合并到 `main` 后自动发布，并检查线上页面、Service Worker 和 Web App Manifest。
- 也可以在 Actions 中手动运行 **Deploy documentation**，只有 `main` 分支会部署。

仓库的 **Settings → Secrets and variables → Actions** 配置：

| 类型 | 名称 | 用途 |
| --- | --- | --- |
| Variable | `RUSTFS_ENDPOINT` | RustFS 的 HTTPS S3 endpoint，使用 path-style |
| Variable | `RUSTFS_BUCKET` | 文档桶名 `rpi-docs` |
| Secret | `RUSTFS_ACCESS_KEY` | RustFS S3 访问密钥 |
| Secret | `RUSTFS_SECRET_KEY` | RustFS S3 私有密钥 |

NAS 侧配置保存在 `deploy/`：

- `deploy/rustfs-bucket-policy.json`：只允许匿名读取 `rpi-docs` 中的对象，不允许列举或写入。
- `deploy/nas-nginx/rpi-docs.conf` 与 `deploy/nas-nginx/snippets/rpi-docs-proxy.conf`：NAS Nginx 将文档路径映射到 RustFS（目录索引、404 页面、缓存头、PWA 文件类型）。

`rpi-docs.bigfisharc.cn` 的公网入口由入口机 Caddy 转发到 NAS Nginx，由 NAS RustFS 提供内容。

## Umami 统计

站点使用[自建 Umami](https://stat.laofu.online) 的独立站点 `rpi 文档`。`script.js` 采集访问和页面性能数据。仅当当前域名在允许列表中时，主题才在统计脚本加载后使用同一站点 ID 加载 `recorder.js`。回放和热力图使用 Umami 后台的开关、采样率、遮罩和时长设置。详见[统计验证](docs/ecosystem/docs-site.md#统计与广告位)。

默认值在 `docs/.vitepress/config.mjs` 中配置，也可以在构建环境中覆盖以下变量：

| Variable | 用途 |
| --- | --- |
| `UMAMI_SCRIPT_URL` | Umami script.js 的完整地址 |
| `UMAMI_RECORDER_URL` | 录制脚本地址，默认与统计脚本同目录的 `recorder.js` |
| `UMAMI_WEBSITE_ID` | Umami 站点 ID |
| `UMAMI_DOMAINS` | 允许统计的域名，默认 `rpi-docs.bigfisharc.cn` |

## 广告位

广告位组件已经放在首页 Hero 下方、文档正文后和侧边栏底部。默认关闭，不会占用阅读空间。需要接入广告服务时，在构建环境设置 `VITE_ADS_ENABLED=true`，再把广告服务脚本或组件接入 `docs/.vitepress/theme/AdSlot.vue`。每个位置通过 `data-ad-placement` 区分。
