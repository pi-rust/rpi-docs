# 文档站维护（rpi-docs）

本资料站使用 VitePress 编写，部署在 NAS RustFS，通过 `rpi-docs.bigfisharc.cn` 访问。文档以中文为主，命令和代码保持原文。

## 本地开发

需要 Node.js 22 和 npm：

```sh
npm ci
npm run docs:dev      # 本地预览
npm run docs:build    # 构建静态产物到 docs/.vitepress/dist/
npm run docs:preview  # 本地预览构建产物
```

- Markdown 位于 `docs/`。
- 顶部导航与侧边栏在 `docs/.vitepress/config.mjs` 中配置。
- 主题、PWA 清单、Service Worker 和广告位组件位于 `docs/.vitepress/theme/`、`docs/public/`。
- 站点支持手机/平板/宽屏阅读；安装到主屏幕后通过 Service Worker 缓存。

## 添加或调整页面

1. 在对应分区目录创建 Markdown 文件，例如 `docs/rpi/guide.md`。
2. 在 `docs/.vitepress/config.mjs` 的 `sidebar` 对应前缀下添加入口。
3. 新增顶级分区时，建立 `docs/<项目>/index.md`，并在 `nav` 添加入口和按 `/<项目>/` 匹配的 `sidebar`。
4. 运行 `npm run docs:build` 校验死链与构建。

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

- 默认接入自建 Umami：脚本来自 `https://stat.laofu.online/script.js`，独立站点记录 `rpi 文档`，只从 `rpi-docs.bigfisharc.cn` 上报。
- 可在构建环境中覆盖 `UMAMI_SCRIPT_URL`、`UMAMI_WEBSITE_ID`、`UMAMI_DOMAINS`。
- 广告位组件默认关闭；在构建环境设置 `VITE_ADS_ENABLED=true` 后，把广告脚本接入 `docs/.vitepress/theme/AdSlot.vue`。位置通过 `data-ad-placement` 区分（首页 Hero 下方、文档正文后、侧边栏底部）。

## 内容约定

- 一个主题一页，开头说明能做什么，再给步骤、示例和注意事项。
- 命令保持可直接复制执行；路径、标识符和字段名使用代码格式。
- 安装与操作以各个仓库的最新 README 和源码为准；当在线文档与已安装版本不一致时，以对应版本的 Git tag 与仓库内文档为准。
- 跨项目链接使用站内绝对路径（如 `/extensions/catalog`），外部链接指向官方仓库或提交页。
