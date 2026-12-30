# 文档站维护（rpi-docs）

本资料站使用 VitePress 编写，部署在 NAS RustFS，通过 `rpi-docs.bigfisharc.cn` 访问。仓库地址：[github.com/pi-rust/rpi-docs](https://github.com/pi-rust/rpi-docs)。站点提供**简体中文**（根路径 `/`）和 **English**（`/en/`）两个版本，顶部导航右侧可随时切换语言；命令和代码保持原文。

## 本地开发

需要 Node.js 22 和 npm：

```sh
npm ci
npm run docs:dev      # 本地预览
npm run docs:build    # 构建静态产物到 docs/.vitepress/dist/
npm run docs:preview  # 本地预览构建产物
```

- 中文 Markdown 位于 `docs/`（不含 `docs/en/`），英文 Markdown 位于 `docs/en/`，两者文件名、目录结构与页面标题层级一一对应。
- 顶部导航与侧边栏在 `docs/.vitepress/config.mjs` 中通过 `makeNav` / `makeSidebar` 为两种语言分别生成；`locales` 配置根语言（`zh-CN`）与 `/en/`（`en-US`）。
- 主题、PWA 清单、Service Worker 和广告位组件位于 `docs/.vitepress/theme/`、`docs/public/`；PWA 安装按钮与广告位文案按当前语言显示。
- 站点支持手机/平板/宽屏阅读；安装到主屏幕后通过 Service Worker 缓存。

## 添加或调整页面

1. 同时创建中文与英文 Markdown，例如 `docs/rpi/guide.md` 与 `docs/en/rpi/guide.md`。
2. 在 `docs/.vitepress/config.mjs` 的 `makeSidebar` 中为两种语言分别添加条目（英文路径加 `/en` 前缀）。
3. 新增顶级分区时，建立 `docs/<项目>/index.md` 与 `docs/en/<项目>/index.md`，并在 `makeNav` 与 `makeSidebar` 中添加对应入口。
4. 内部链接：中文页面使用站内绝对路径（如 `/extensions/catalog`），英文页面使用 `/en/...`（如 `/en/extensions/catalog`）；同目录相对 `.md` 链接在各自语言目录内解析。
5. 英文页面的锚点需与英文标题一致；需要稳定锚点时使用 `{#english-slug}`。
6. 运行 `npm run docs:build` 校验死链与构建。

## 写一篇博客 {#blog}

在文档仓库根目录执行以下命令。把 `my-first-post` 换成文章的短网址名称，使用小写英文字母、数字和连字符。

```sh
npm run blog:new -- my-first-post
npm run docs:dev
```

第一条命令会在 `docs/blog/posts/` 和 `docs/en/blog/posts/` 下各生成一份 `my-first-post.draft.md`，已有同名文章或草稿时会停止。打开 VitePress 输出的本地地址，进入「博客」即可预览。Git 默认忽略这些草稿，正式构建也会排除它们。`docs/public/` 中的文件会随网站公开，即使只有草稿引用了它们。

用 `#` 一级标题写文章标题，`date` 按 `'YYYY-MM-DD'` 填写。可选字段有摘要 `description`、署名 `author`、标签数组 `tags` 和封面路径 `cover`，例如 `/images/blog/tool-events.svg`。可以参考[首篇文章的 Markdown 源码](https://github.com/pi-rust/rpi-docs/blob/main/docs/blog/posts/tool-events.md)。

中英文写好后，把两份 `my-first-post.draft.md` 都改名为 `my-first-post.md`。同名文件可让读者在原文和译文之间切换。运行 `npm run docs:build`，检查通过后将文章和配图提交并推送到 `main`。[博客列表](/blog/)会按日期从新到旧自动收录。日期只控制排序，部署完成即公开。

## 维护最近更新

[最近更新](/updates/) 的中英文页面共用 `docs/.vitepress/updates.mjs`。按 GitHub Release 的 `published_at` 取 UTC 日期，最新日期放在前面。每条 `entry` 包含仓库、标签、中文摘要和英文摘要。预览版传入 `preview`，仓库变更传入 `commit` 并使用完整提交号。同仓库、同日、同类型的关联版本可以用空格分隔，页面会逐一生成来源链接。

更新时同步调整 `docs/updates/index.md` 和 `docs/en/updates/index.md` 中的覆盖日期。构建后检查版本链接、仓库筛选和双语搜索。

## 搜索收录与生成式搜索 {#search-visibility}

生产构建生成[爬虫规则](https://rpi-docs.bigfisharc.cn/robots.txt)、[站点地图](https://rpi-docs.bigfisharc.cn/sitemap.xml)和[双语文档导读](https://rpi-docs.bigfisharc.cn/llms.txt)。导读帮助读者和检索工具找到公开文档。是否收录或引用由各搜索服务决定。

- 开头直接说明页面解决的问题。需要定制摘要时填写 frontmatter 的 `description`，标题脱离上下文不易理解时补充 `title`。中英文文章使用相同的相对路径。
- `docs/.vitepress/seo.mjs` 生成规范网址、`hreflang`、Open Graph 标签和 JSON-LD。目录用尾斜杠，普通页面用 `.html`。缺少译文的归档和报告不生成跨语言标记，切换语言时返回目标语言首页。草稿不进入生产构建，归档副本、跳转页和错误页标记为不索引，保留现有公开地址。
- 调整导读范围时更新模块中的 `guideRoutes`。运行 `npm run docs:build` 后，用 `python3 scripts/check_seo.py` 检查静态页面、分享图片、站点地图和导读链接。发布流水线会在部署前执行这项离线检查。

## 自动发布

推送到 `main` 或合并 PR 到 `main` 后，GitHub Actions 运行 `.github/workflows/deploy.yml`：

1. 安装依赖并构建静态站点。
2. 通过 S3 兼容接口把 `docs/.vitepress/dist/` 同步到 NAS RustFS 的 `rpi-docs` bucket，并删除已移除的旧对象。
3. 线上访问链路：Caddy → NAS Nginx → RustFS，文件不经过应用服务器本地目录。
4. 发布后检查线上页面、Service Worker 和 Web App Manifest。

- PR 只运行构建验证，不部署。
- 推送或合并到 `main` 后自动部署。
- 也可在 Actions 中手动运行 **Deploy documentation**，只有 `main` 分支会部署。

仓库 **Settings → Secrets and variables → Actions** 需要：

| 类型 | 名称 | 用途 |
| --- | --- | --- |
| Variable | `RUSTFS_ENDPOINT` | RustFS 的 HTTPS S3 endpoint（path-style） |
| Variable | `RUSTFS_BUCKET` | 文档桶名 `rpi-docs` |
| Secret | `RUSTFS_ACCESS_KEY` | RustFS S3 访问密钥 |
| Secret | `RUSTFS_SECRET_KEY` | RustFS S3 私有密钥 |

NAS 侧配置保存在 `deploy/`：

- `deploy/rustfs-bucket-policy.json`：只允许匿名读取 `rpi-docs` 中的对象，不允许列举或写入。
- `deploy/nas-nginx/rpi-docs.conf` 与 `deploy/nas-nginx/snippets/rpi-docs-proxy.conf`：目录索引、404 页面、缓存头和 PWA 文件类型。

## 统计与广告位

文档站使用[自建 Umami](https://stat.laofu.online) 中独立的「rpi 文档」站点。`script.js` 采集访问和页面性能数据。允许列表内的域名会使用相同的站点 ID 加载 `recorder.js`，按采样设置记录会话回放和热力图。回放可能包含可见的页面内容、点击、滚动和页面切换。录制脚本会遮罩表单输入。采样率、遮罩级别和最长录制时长在后台 **Replays & Heatmaps** 中设置。

- 构建时可覆盖 `UMAMI_SCRIPT_URL`、`UMAMI_RECORDER_URL`、`UMAMI_WEBSITE_ID` 和 `UMAMI_DOMAINS`。录制脚本默认使用统计脚本同目录下的 `recorder.js`。允许的域名用逗号分隔，默认仅 `rpi-docs.bigfisharc.cn`。
- 在浏览器网络面板检查 `/api/send` 的 `event` 和 `performance` 请求。录制脚本会读取 `/api/websites/<website-id>/recorder`。命中采样后，浏览器向 `/api/record` 发送 `record` 或 `heatmap`。两项独立采样，单次访问可能都没有命中。
- 广告位组件默认关闭；在构建环境设置 `VITE_ADS_ENABLED=true` 后，把广告脚本接入 `docs/.vitepress/theme/AdSlot.vue`。位置通过 `data-ad-placement` 区分（首页 Hero 下方、文档正文后、侧边栏底部）。

## 内容约定

- 一个主题一页，开头说明能做什么，再给步骤、示例和注意事项。
- 命令保持可直接复制执行；路径、标识符和字段名使用代码格式。
- 安装与操作以各个仓库的最新 README 和源码为准；当在线文档与已安装版本不一致时，以对应版本的 Git tag 与仓库内文档为准。
- 跨项目链接使用站内绝对路径（中文 `/extensions/catalog`，英文 `/en/extensions/catalog`），外部链接指向官方仓库或提交页。
- 不要在正文或代码块中直接写原始双花括号模板写法，否则会被 Vue 当作插值吞掉；文档中的占位符请写成 `<code v-pre>&#123;&#123;示例&#125;&#125;</code>` 或在代码块中改用文字说明。
- 修改中文页面时请同步更新对应的 `docs/en/` 页面，保持中英文内容与链接一致。
