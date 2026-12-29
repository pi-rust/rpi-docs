# rpi-docs 仓库工作约定

本文件适用于整个仓库。这里维护独立的 VitePress 中英文文档站、主题、可运行示例和部署配置。用户明确指定范围、分支、交付方式或仅要求检查时，按本次要求执行。

## 开始工作

- 先看 `git status -sb`、`git log -3 --oneline` 和目标文件。保留用户与其他贡献者的改动，只提交本次任务涉及的文件。修改前核对远程主线是否有相关更新。
- 默认只修改 `rpi-docs`。相邻的 `pi-rust`、`rpi-extension`、`rpi-package`、`rpi-skills`、`rpi-work`、`rpi-plugins` 和 `rpi-portal` 可用于查证。构建不能依赖本机相邻仓库存在。
- 使用 Node.js 22 和 npm。首次安装或锁文件变化后运行 `npm ci`。本地开发用 `npm run docs:dev`，构建后预览用 `npm run docs:preview`。不要提交 `node_modules/`、VitePress 缓存与 `dist/`、Cargo `target/`、`.rpi/` 或本地凭据。
- 临时测试、浏览器配置和独立构建产物放到系统临时目录。macOS 使用 `mktemp -d "${TMPDIR%/}/rpi-docs.XXXXXX"`。安装测试隔离工作目录和资源目录，避免改动用户的全局安装、登录状态及项目配置。

## 内容与版本依据

- 产品名写作 **rpi** 和 **WorkrPi**。命令、crate、配置字段、环境变量和仓库名保留真实拼写，例如 `rpi-cli` 是 Cargo 包名。
- 优先核对对应正式版的 Release、源码标签、安装清单和实际命令帮助。区分稳定版、预览版和未发布提交。教程锁定的宿主、SDK、ABI 及依赖可独立于最新版，升级时一起验证示例与输出。
- 技术指南写清适用平台、前置条件、操作步骤、可观察的成功结果和常见失败原因。可复制命令给出真实示例，标明需要替换的值。互斥的安装方案、更新和卸载分开。不要把凭据、授权二维码、私人会话或设备邀请写进文档、截图和日志。
- 准确区分两套扩展机制。rpi 在执行节点加载受信任的 Rust `cdylib`，通过 `rpi-plugin-sdk` 的 C ABI 注册能力。WorkrPi 在桌面设备注册含 `plugin.json` 的 TAR，面板按授权调用宿主。插件可单独提供 UI，也可携带或引用 Package、技能和原生扩展。区分安装、面板授权、会话加载和工具策略。
- 远程终端监听、认证和订阅归 `rpi-server` 扩展，`rpi --connect` 是内置客户端。WorkrPi 联机由节点管理项目、会话和任务，区分本机、远程执行节点、移动客户端与 Web 入口。保留 `docs/rpi/remote.md` 及英文对应页到扩展指南的兼容跳转。
- 新增官方扩展时同步目录、`docs/extensions/packages/` 详情、侧栏和相关汇总。注明源码、版本、平台、安装配置、用例与限制。下载统计标注日期，分列 crates.io 累计、近 90 天和 GitHub 发行归档，避免重复计入清单。数量以实际快照为准。
- 写运行生命周期时，区分回合结束 `TurnEnd`、循环结束 `AgentEnd` 和运行结算。RPC 的 `response` 可能只确认接收，执行结果要看对应的 `agent_settled`。扩展事件 `AgentSettled` 自身无载荷。
- 收录流程以 `docs/ecosystem/submit.md` 为准。区分预检、提交审核和正式上架，实际提交前确认用户已授权。基准数据保留版本、平台、任务、测量口径和复现材料，避免把单次结果推广到所有环境。

## 双语结构与入口

- 简体中文位于 `docs/`，对应站点 `/`。英文位于 `docs/en/`，对应 `/en/`。正式页面保持相对路径、标题层级、示例和功能一致。组件文字、图片替代文本、操作提示和无障碍标签也要双语。内部链接指向当前语言，核对译文锚点，跨语言共用的定位点优先显式指定 ID。
- 导航顺序为 **rpi → 扩展 → Packages → 技能 → WorkrPi → 插件 → 生态与收录 → 最近更新 → 博客**。在 `docs/.vitepress/config.mjs` 的 `makeNav`、`makeSidebar` 维护相应入口。新增分区同步双语首页卡片、生态地图和 `README.md`。
- 不展示 `rpi-home`。首页和生态地图的项目表不列 `rpi-portal`、`rpi-agents`。保留官网收录流程与博客写作助手的独立说明。
- 首页保留 Library-first、顶部扩展机制对照和 WorkrPi 桌面联机展示。四阶段图按「技能 + 扩展 + 提示词 → Agent Package → WorkrPi 桌面插件 → 完整 Agent」展示一种组合路径，保留共享核心库和可展开实例。不要把桌面插件写成所有 Agent 的必需依赖。
- 快速开始、rpi 概览与安装指南共用 `docs/.vitepress/includes/install.md` 和 `docs/snippets/install-rpi.sh`。保留 Homebrew、Scoop、npm、Cargo、macOS / Linux、PowerShell 六种入口。核实各渠道的版本和平台，检查切换后只复制当前命令。

## 博客、更新与图片

- 用 `npm run blog:new -- my-first-post` 创建同名双语草稿。文章放在 `docs/blog/posts/` 和 `docs/en/blog/posts/`，使用一级标题与有效的 `YYYY-MM-DD` 日期。`tags` 为数组，摘要、署名、封面按需填写。发布时去掉两份文件名中的 `.draft`。保留生产路由和 `docs/.vitepress/theme/posts.data.mjs` 列表的双重草稿过滤。`docs/public/` 的文件会直接公开。
- `docs/blog/materials/` 是离线素材归档，遵循其 `README.md`。保留原稿、静态 HTML、幻灯片和生成脚本的相对图片路径。正式文章可用 `/images/blog/`。修复线上图片时同时验证本地相对引用，避免批量替换归档路径。
- 最近更新由 `docs/.vitepress/updates.mjs` 提供双语数据。按 UTC 发布日期倒序整理，区分 `stable`、`preview`、`commit`。只合并同仓库、同日、同类型的关联版本，每个标签或提交都保留来源。同步两份 `updates/index.md` 的日期范围并验证筛选、搜索和重置。
- 全站内容图片统一使用 `docs/.vitepress/theme/ImageViewer.vue`。用真实 `img`、有意义的 `alt` 和可公开的素材，注明来源与适用许可，区分实拍、预览和演示数据。保留点击放大、缩小、复位、拖动、滚轮、双指缩放、Esc 和关闭按钮。博客封面打开预览，标题进入文章。WorkrPi 图集切换后预览当前图片。

## 主题与站点服务

- 主题入口在 `docs/.vitepress/theme/`。全站布局用 `Layout.vue`，共享样式用 `style.css`。浏览器 API 仅在客户端使用，路由切换和组件卸载时清理监听器及弹窗状态。保留语言切换、本地搜索、明暗主题与键盘可用性。
- 宽屏正文保持适宜行宽，表格和代码利用可用空间。不要给 `.VPDocAside` 重复增加按视口计算的右侧留白。手机端长命令、表格和安装标签不得撑宽整页。检查平板导航在 PWA 安装按钮可见时仍能完整显示。
- 保留 `docs/public/manifest.webmanifest`、`docs/public/sw.js`、应用图标和安装入口。导航请求优先走网络，缓存仅限适用的同源资源。广告位由 `VITE_ADS_ENABLED` 控制，默认关闭且不占位。
- Umami 使用文档站独立 ID。保留 `script.js` 性能统计及允许域名检查，`recorder.js` 只在允许域名上随统计脚本加载一次。回放、热力图采样和遮罩由后台控制。不要让本地预览上报数据，勿为测试修改生产采样率。配置项见 `README.md`。

## 验收与交付

1. 修改后运行 `npm run docs:build`、`git diff --check`，提交前检查 `git diff --cached --check` 和暂存范围。核对受影响的双语产物、链接、锚点和图片。VitePress 构建通过不能替代交互、资源和命令验证。
2. 改动界面时，在浏览器验证中英文、明暗主题、手机、平板、桌面和宽屏。覆盖实际改动的点击、键盘、触控、复制、页面切换等路径。区分模拟测试与真机验收。
3. 修改可运行示例时，优先用 `<<<` 引用 `docs/snippets/` 或 `examples/` 中的同一份源码。Rust 扩展示例按 `README.md` 准备工具链，可用 `RPI_BIN` 指定宿主。按改动运行以下检查，并核对相关 crate 的格式与 Clippy 结果。

   ```sh
   cargo test --locked --manifest-path examples/rpi-text-stats/Cargo.toml
   python3 examples/check_extension.py
   python3 examples/compare_tool_runs.py
   ```

4. 默认按本仓库既有流程提交并推送 `main`。遇到远程新增提交先检查并整合，重新验证，禁止强推覆盖他人工作。PR 只构建。`main` 的 `.github/workflows/deploy.yml` 会同步 `docs/.vitepress/dist/` 到 RustFS 并删除旧对象，勿手工改生成物或直接改线上桶。
5. 按提交 SHA 查找对应的 `deploy.yml` 运行，等待成功后访问 `https://rpi-docs.bigfisharc.cn/` 核对受影响的中文与英文页面。目录地址带尾斜杠，普通页面使用 `.html`。仅改仓库维护文件时核对远端文件和站点健康。最后检查 `git status -sb`，报告提交、部署链接、验证结果和未验证项。不要把触发流水线当成部署完成。
