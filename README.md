# rpi 文档站

文档用 Markdown 编写。VitePress 为各项目生成静态 HTML，并根据 URL 切换顶部项目导航和侧边栏。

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

## 添加文档和项目

WorkrPi 的 Markdown 放在 `docs/workrpi/`，rpi CLI 的 Markdown 放在 `docs/rpi/`。新增文档后，在 `docs/.vitepress/config.mjs` 的对应 `sidebar` 中添加入口。

新增项目时，先建立 `docs/<项目名>/index.md`，再在同一配置文件中添加 `nav` 入口及按 `/<项目名>/` 匹配的 `sidebar`。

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

站点默认接入自建 Umami：脚本来自 `https://stat.laofu.online/script.js`，使用独立的 `rpi 文档` 站点记录，数据只从 `rpi-docs.bigfisharc.cn` 上报。统计数据可在 https://stat.laofu.online 查看。

默认值在 `docs/.vitepress/config.mjs` 中配置，也可以在构建环境中覆盖以下变量：

| Variable | 用途 |
| --- | --- |
| `UMAMI_SCRIPT_URL` | Umami script.js 的完整地址 |
| `UMAMI_WEBSITE_ID` | Umami 站点 ID |
| `UMAMI_DOMAINS` | 允许统计的域名，默认 `rpi-docs.bigfisharc.cn` |

## 广告位

广告位组件已经放在首页 Hero 下方、文档正文后和侧边栏底部。默认关闭，不会占用阅读空间。需要接入广告服务时，在构建环境设置 `VITE_ADS_ENABLED=true`，再把广告服务脚本或组件接入 `docs/.vitepress/theme/AdSlot.vue`。每个位置通过 `data-ad-placement` 区分。
