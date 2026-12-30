---
description: "了解 rpi 官网如何发现和审核扩展、技能、桌面插件与 Agent Package，以及目录接口、发行清单和部署方式。"
---

# 官网与扩展市场（rpi-portal）

`rpi-portal` 是 rpi 的官网和扩展市场，包含三个独立部分，共用一份目录数据：

| 目录 | 是什么 | 技术 |
| --- | --- | --- |
| `website/` | 官网（首页 / 文档 / 指南 / 扩展目录 / 对比 / 博客 / 赞助 / 收录引导） | 零构建静态站，原生 ES Module |
| `backend/` | 市场 API + 审核接口 | Rust（axum + sqlx + PostgreSQL） |
| `admin/` | 审核后台 | 零构建静态前端，同源调用 `/api/admin/*` |

```text
market.bigfisharc.cn        官网（静态）
rpi.bigfisharc.cn           官网现网域名；/api/* 反代到 backend
rpi-admin.bigfisharc.cn     审核后台（admin/）+ /api/admin/*
```

[源码仓库](https://github.com/pi-rust/rpi-portal) · [如何收录](/ecosystem/submit)

## 本地运行

### 静态站

不需要构建：

```sh
python3 -m http.server 4173 --directory website
# 打开 http://localhost:4173
```

当 `/api/*` 不可用时，前端会回落到 `website/data/packages.json` 快照。

### 后端

需要 PostgreSQL 13+（带 `pg_trgm` 扩展，迁移会自动创建）：

```sh
docker compose up -d postgres            # 本地开发 PostgreSQL（5433）
cd backend
export DATABASE_URL='postgres://rpi:rpi@127.0.0.1:5433/rpi_portal'
cargo run -- admin create --username admin
cargo run -- discover                    # 扫描 topic（可选）
cargo run -- serve --bind 127.0.0.1:8787 # http://127.0.0.1:8787
```

`serve` 同时提供公开接口（`/api/health`、`/api/meta`、`/api/packages`、`/api/packages/{name}`）和审核后台 `/admin`。

环境变量：

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `DATABASE_URL` | `postgres://rpi:rpi@127.0.0.1:5433/rpi_portal` | 数据库连接串 |
| `BIND_ADDR` | `127.0.0.1:8787` | 监听地址 |
| `GITHUB_TOKEN` | 空 | 提高 GitHub API 限额（60 → 5000/h） |
| `COOKIE_SECURE` | `true` | 本地 http 调试设为 `0` |
| `SESSION_HOURS` | `168` | 后台会话有效期 |
| `DISCOVER_INTERVAL_HOURS` | `0` | 大于 0 时启用定时发现（初始种子） |

## 目录数据从哪里来

### 发现

后台采集任务按 topic 搜索公开仓库：

| GitHub topic | 默认分支收录资料 | 安装资料 |
| --- | --- | --- |
| `rpi-extension` | 根目录 `rpi-extension.json` | `<name>-v<version>` Release 的清单与平台归档，或 `"build": "source"` |
| `rpi-package` | `packages/<name>/rpi-package.catalog.json`（单包可放根目录） | 发布标签内的 `rpi-package.json`、`release.json` 与 ZIP |
| `rpi-skills` | 稳定 Release 的 `index.json` 中的领域与技能 | 每个领域的 `<领域>.json` 与 `<领域>-<版本>.zip` |
| `rpi-plugins` | 官方 `pi-rust/rpi-plugins` 从成功的 `build.yml` 构建与 `plugin.json` 读取 | GitHub 产物链接与 WorkrPi TAR 导入步骤 |

- 类型判定不能只依赖 topic（仓库作者可以自行添加）；可信仓库名单（`trusted_repos`）决定官方标记和免审资格。
- 官方仓库的多个条目可在 `catalog/packages.json` 中声明。
- 收录清单统一使用 `description`（中文）与 `descriptionEn`（英文），`nameEn` 可选；历史 `descriptionZh` 存在时优先作为中文简介。
- 官方集合包使用 `rpi package install NAME`；社区集合包使用 `rpi package install NAME --manifest URL`。
- 发现任务可设置自动运行、间隔和每个 topic 的扫描页数（1–10 页）。

```sh
cargo run -- discover --pages 3
```

### 校验与审批

- 上架前校验 Release 清单、资产、`release.json`、ZIP 大小与哈希、运行时清单。
- 通过前必须选择分类；安装命令为空的候选不能通过。
- 社区条目进入待审核；官方可信仓库在安装校验与双语简介齐全时可自动上架。
- 后台支持驳回（填写原因）、放回待审核、下架（hidden，黏性，发现任务不会恢复）、恢复上架；所有动作写入 `audit_log`。
- 海外/社区首次通过审核后可发送通知：配置 `DISCOVERY_NOTIFY_TO` 与 SMTP 环境变量，或设置 `GITHUB_ISSUES_TOKEN` 用机器人创建感谢 Issue。

### 指标

- **crates.io**：`/api/v1/crates/{name}` → `max_version`、总下载量、近 90 天下载量。
- **GitHub Release**：按 tag 前缀归属到具体包（`{name}-v*`、`{name}-*`、`{name}@*`、`{name}`），避免 monorepo 串数。
- 写回 `version`、`downloads_total`、`downloads_90d`、`github_downloads`、`synced_at`。
- 定时指标同步与每日快照 `metrics_daily`；后台可查看趋势 sparkline 与版本差异（crates 版本、GitHub 版本与 catalog 版本不一致提示）。
- 多语言字段：`name_zh / name_en / description_zh / description_en`；`name` 始终是安装标识，公开 API 同时返回四组字段。

## 审核与运营

后台页面（`admin/`）：

- **包管理**：状态卡（待审核/已上架/已驳回/已下架），按名称、作者、仓库、类型、分类、构建方式筛选；详情显示安装命令、校验结果与缺项。
- **分类管理**：创建、编辑、排序、隐藏；`slug` 创建后不可改；仍有包引用时不能删除。
- **采集与同步**：立即运行 GitHub 采集或下载/版本同步，管理调度和查看历史记录；手动与定时任务单飞（重复触发返回 409）。
- **审计日志**：最近 100 条操作记录，可按操作类型筛选并搜索操作者或对象。

接口示例：

```text
GET    /api/admin/categories
POST   /api/admin/categories
DELETE /api/admin/categories/{slug}
POST   /api/admin/metrics/sync
```

管理后台入口为 `rpi-admin.bigfisharc.cn`（静态文件部署到 `/var/www/rpi-admin`），登录使用 Cookie 会话与 `x-csrf`。

### 静态快照

```sh
cargo run -- export ../website/data/packages.json --meta ../website/data/packages-meta.json
```

导出已上架包和双语分类，供纯静态部署以及 API 故障时回退。更新目录后重新导出并上传这两个文件。

## 官网静态站维护

- 首页数据：`website/data/site.json`；目录：`data/packages.json`；文档：`data/docs.json`；博客：`data/blog.json`。
- 语言：`i18n.js`、`data/locales.json`，支持 `?lang=en|zh`。
- 生产发布使用仓库根目录的 Taskfile：`task rpi-deploy`（同步源站、双域名 Caddy 配置、可选 CDN 刷新、公网验证）。
- 缓存策略：HTML/JSON/Markdown 每次重新验证、共享缓存 60 秒；JS/CSS 300 秒；图片 1 天；内部路径和错误响应 `no-store`。
- 站点部署在 Caddy 后面，`/api` / `/admin` 反向代理到后端；`deploy/README.md` 和 `website/README.md` 记录完整步骤。
- 统计使用 `stat.laofu.online` 的 Umami 脚本与 recorder；配置在 Umami 后台控制。

### 回归

```sh
python -m unittest discover -s scripts -p test_website.py -v
CADDY_BIN=/path/to/caddy python -m unittest discover -s scripts -p test_website.py -v
python scripts/verify-website.py https://rpi.laofu.online https://rpi.bigfisharc.cn
```

## 构建与部署后端镜像

服务器只做 `docker load` + `compose up -d`，不在服务器编译：

```sh
# 一次性准备
curl -L https://ziglang.org/download/0.13.0/zig-macos-aarch64-0.13.0.tar.xz | tar -xJ -C /tmp
cargo install cargo-zigbuild

# 交叉编译 → docker build --platform linux/amd64 → save
TAG=0.1.29 tools/build-image.sh
# 产物：.deploy/rpi-portal-api-0.1.29.tar.gz（约 7.5MB）
```

- 运行镜像 `backend/Dockerfile.runtime` 只 COPY 产物，容器内不编译。
- 入口：Caddy（静态站 + `/api`、`/admin` 反代），配置见 `deploy/`。
- `Taskfile.yml` 提供打包、上传、部署、健康检查、数据导入/导出任务。
- 工具链固定 Rust 1.97.1（`sqlx 0.7.4` 在更高版本有 never-type 推断问题）；升级 sqlx 0.8 后可移除固定。
- 备份与恢复：`pg_dump -Fc "$DATABASE_URL" > portal.dump`；`pg_restore -d "$DATABASE_URL" --clean --if-exists portal.dump`。

## 相关阅读

- [如何收录](/ecosystem/submit)：四类资源的提交与验证
- [官网与市场](https://rpi.bigfisharc.cn/)
