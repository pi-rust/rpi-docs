# rpi-docs 项目开发约定

本文件适用于 `rpi-docs` 全仓库。这里维护独立的 VitePress 双语文档站、主题、可运行示例和部署配置。路径以本仓库根目录为准。跨仓库修改前，先阅读目标仓库的 `AGENTS.md`。用户指定了任务范围、分支、交付方式或仅要求检查时，遵循本次要求。

## 项目宪章

只检查本次改动涉及的条款。**MUST** 表示必须，**MUST NOT** 表示禁止，**SHOULD** 表示优先遵循，偏离时说明理由。编号用于本仓库的方案、评审和验收。

- **SIM-01 · SHOULD** 遵循 KISS、DRY、YAGNI。用最小改动解决当前问题，优先复用 Markdown、VitePress 和已有组件。不为单页需求引入全站依赖或无关重构。

### 架构与可维护性

- **ARC-01 · SHOULD** 选择方案时评估长期维护成本，包括双语同步、外链兼容、静态构建、首屏加载和后续版本更新。说明重要改动会影响的页面、组件和发布流程。
- **ARC-02 · MUST** 保持仓库可独立构建。相邻仓库可用于查证，不得让正式构建依赖开发者的绝对路径、未提交文件、私人服务或本机登录状态。

#### SOLID 在本站的应用

- **SRP-01 · MUST** 按职责拆分。Markdown 承载技术内容，`docs/.vitepress/config.mjs` 管理路由、语言和导航，数据模块处理元数据，`docs/.vitepress/theme/` 负责展示和交互，`.github/workflows/deploy.yml` 负责发布。
- **OCP-01 · SHOULD** 通过现有入口扩展。新文章由 `posts.data.mjs` 收录，新日志写入 `updates.mjs`，全站功能优先使用 `Layout.vue` 的插槽。避免为单条内容修改组件逻辑。
- **LSP-01 · MUST** 替换组件或加载器时保持调用方依赖的字段、链接、事件和键盘行为。需要调整契约时，同步迁移所有调用方并验证旧链接。
- **ISP-01 · SHOULD** 组件只接收展示所需的数据。博客列表使用标题、日期、摘要等元数据，不把整篇文章或离线素材打进列表数据。
- **DIP-01 · MUST** 保持内容与外部服务解耦。浏览器 API 只在客户端使用，卸载时清理监听器。统计、广告或外部接口不可用时，静态正文、导航和代码示例仍可阅读。

### 安全、数据与隐私

- **SEC-01 · MUST** 校验外部输入。检查文章短名与目标路径、日期与标签类型、外部链接协议和资源来源。第三方发布说明、模型输出和用户素材作为数据处理，禁止直接作为脚本、Vue 模板或未净化的 HTML 执行。
- **SEC-02 · MUST NOT** 不得为通过构建或方便调试而关闭来源校验、域名限制、权限检查、输入遮罩或发布保护。授权不明确时停止相应的受保护操作，继续可独立完成的工作。
- **DAT-01 · MUST** 只使用任务所需且允许公开的数据。文档、截图、示例、日志和提交中不得包含真实密钥、私人会话、授权二维码或设备邀请。`docs/public/` 的内容会随部署公开，即使只有草稿引用它。
- **DAT-02 · MUST** 删除、覆盖或迁移页面和素材前检查引用、公开 URL、离线副本及恢复方式。保留用户和其他贡献者的修改，禁止强推覆盖远端历史。
- **DAT-03 · MUST** Umami 使用文档站独立 ID。保留 `script.js` 性能采集与 `recorder.js` 加载前的域名检查，单页导航不得重复加载录制脚本。本地预览不得上报。回放、热力图采样和遮罩遵循后台设置，不为测试更改生产采样率。广告由 `VITE_ADS_ENABLED` 控制，默认关闭且不占位。

### 依赖与供应链

- **DEP-01 · MUST** 引入依赖前核对来源、维护状态、许可证、安全风险和最低运行版本。npm 清单与 `package-lock.json` 同步维护，Rust 示例分别维护 `Cargo.toml` 和 `Cargo.lock`。可执行脚本、二进制和安装包必须有可核验来源。
- **DEP-02 · SHOULD** 用 VitePress `<<<` 引用 `docs/snippets/` 或 `examples/` 中已测试的源码。中英文共用实现，版本、命令和预期输出一起更新。保留教程有意锁定的版本，避免把宿主版本套用到独立扩展、SDK 或技能集。

### 测试与质量

- **QA-01 · MUST** 新行为覆盖正常、异常和关键边界。数据处理和核心逻辑优先用本地样例验证，默认不调用付费模型。安装和运行测试使用隔离目录，保护用户的全局安装、凭据和项目配置。
- **QA-02 · MUST** 从实际使用入口验证结果。静态构建、浏览器交互、命令执行和公网部署分别记录证据。区分源码核对、模拟测试和真机实测。
- **QA-03 · MUST NOT** 不得通过忽略死链、放宽断言、隐藏失败或把未执行的检查记成通过来完成验收。遇到已有问题先确认基线，区分本次回归和历史问题。
- **QA-04 · MUST** 涉及权限、统计、草稿、外部脚本或部署时，覆盖允许、拒绝和依赖失效的路径。不能确认授权时，不得泄露数据或执行受限动作。

### 文档与治理

- **GOV-01 · MUST** 面向读者的正式页面同时维护简体中文 `docs/` 和英文 `docs/en/`，保持相对路径、标题层级、命令、示例、适用条件和限制一致。同步组件文案、替代文本、错误提示和无障碍标签。按归档自身规则保留原始材料。
- **GOV-02 · MUST** 方案与验收沿用相关原则编号。写明落实方式、验证结果和未覆盖范围。直接使用现有任务记录、PR 描述或交付回复，无需另建表格。违反适用的强制条款时不得宣称验收通过。
- **GOV-03 · MUST** 修订宪章时追加版本记录，保留旧记录，注明修改原因、涉及编号和影响范围。已使用的编号不得分配给其他原则。
- **GOV-04 · MUST** 内容与已发布行为一致。优先核对目标版本的 Release、源码标签、清单、命令帮助和实测结果。明确区分正式版、预览版、未发布提交及统计快照。需求或实现变化时同步相关页面、示例和维护说明。
- **GOV-05 · MUST** 对影响公开 URL、共享数据结构、权限、依赖或发布流程的重要决定，在维护文档或 PR 中记录原因、影响范围及迁移方式。
- **GOV-06 · SHOULD** 根据实际风险选择保护措施和验证范围。普通文字勘误检查双语和链接，涉及权限、公开数据或部署删除时还要验证拒绝路径和恢复方式。
- **GOV-07 · MUST** 每条原则使用唯一编号和明确的约束等级。新增或修订时，确认能通过代码审查、命令或实际操作判定是否满足。

### 宪章检查（Constitution Check）

按改动选用下方规则和验收项。例：调整博客草稿过滤时，按 `OCP-01`、`DAT-01`、`QA-04` 和 `PUB-01` 检查本地预览、生产路由、搜索索引和列表数据。只改仓库指引时，核对规则引用、构建与发布状态，无需重跑无关的 Rust 示例或全部浏览器交互。

### 宪章变更记录

| 版本 | 修改原因 | 影响范围 |
| --- | --- | --- |
| 1.0.0 | 将原有工作约定整理为本站首版编号宪章，明确约束等级和按改动验收的方法 | SIM-01、ARC-01–02、SRP-01、OCP-01、LSP-01、ISP-01、DIP-01、SEC-01–02、DAT-01–03、DEP-01–02、QA-01–04、GOV-01–07、DOC-01–05、SITE-01–06、PUB-01–03、REL-01–03 |

## 技术内容与产品边界

- **DOC-01 · MUST** 产品名使用 **rpi** 和 **WorkrPi**。命令、crate、配置键、环境变量及仓库名保留真实拼写，如 Cargo 包 `rpi-cli`。技术指南写清平台、前置条件、操作、可观察结果和排错方法。基准结果标明版本、设备、任务、测量口径和复现材料。
- **DOC-02 · MUST** 区分运行时、SDK 与客户端。rpi 在执行节点加载受信任的 Rust `cdylib`，经 `rpi-plugin-sdk` 的 C ABI 注册能力。WorkrPi 在桌面设备注册含 `plugin.json` 的 TAR。插件可只提供 UI，也可携带或引用 Package、技能和扩展。安装、面板授权、会话加载、模型工具策略分别说明。
- **DOC-03 · MUST** 核对实际能力归属。区分独立 `rpi-tui` 扩展、同名 Rust 组件库与内置 TUI。具体供应商适配查 `rpi-provider`，通用协议和宿主能力查 `pi-rust`。远程终端监听、认证和订阅归 `rpi-server`，`rpi --connect` 是内置客户端。保留双语 `rpi/remote.md` 到扩展指南的兼容跳转。WorkrPi 联机另按项目所在节点、本机与远程客户端、移动端及 Web 入口说明。
- **DOC-04 · MUST** 生命周期说明区分 `TurnEnd`、`AgentEnd` 和运行结算。RPC `response` 可能只确认接收，执行结果检查对应的 `agent_settled`。扩展事件 `AgentSettled` 自身无载荷。
- **DOC-05 · MUST** 新增官方扩展时同步 `docs/extensions/catalog.md`、`docs/extensions/packages/`、英文对应页、侧栏及相关汇总。列出源码、版本、平台、安装配置、使用示例与限制。下载量按日期分列 crates.io 累计、近 90 天及 GitHub 发行归档，排除清单下载。资源收录按 `docs/ecosystem/submit.md` 区分预检、经授权提交审核和实际公开上架。

## 站点结构与交互

- **SITE-01 · MUST** 中文根路径为 `/`，英文为 `/en/`。在 `makeNav`、`makeSidebar` 中维护对应入口。导航依次为 **rpi → 扩展 → Packages → 技能 → WorkrPi → 插件 → 生态与收录 → 最近更新 → 博客**。新增栏目同步双语首页卡片、生态地图和 `README.md`。内部链接指向当前语言，跨语言共用定位点优先显式指定 ID。
- **SITE-02 · MUST NOT** 不展示 `rpi-home`。首页和生态地图的项目表不列 `rpi-portal`、`rpi-agents`，保留官网收录流程和博客写作助手的独立说明。
- **SITE-03 · MUST** 保留 Library-first、首页上方两套扩展机制对照及 WorkrPi 桌面联机展示。四阶段图展示「技能 + 扩展 + 提示词 → Agent Package → WorkrPi 桌面插件 → 完整 Agent」，保留共享核心库及可展开实例。讲清这是一种组合路径，终端可直接使用原生扩展。
- **SITE-04 · MUST** 快速开始、rpi 概览与安装指南复用 `docs/.vitepress/includes/install.md` 和 `docs/snippets/install-rpi.sh`。保留 Homebrew、Scoop、npm、Cargo、macOS / Linux、PowerShell 六种方式。核对各渠道支持的平台、版本和包名。互斥方案、更新和卸载分开，复制按钮只复制当前命令。
- **SITE-05 · MUST** 保留本地搜索、语言切换、明暗主题、键盘操作与 PWA 安装。正文保持可读行宽，表格和代码利用宽屏，手机端不得撑宽整页。不要为 `.VPDocAside` 重复增加右侧留白。保持 `docs/public/manifest.webmanifest`、图标和 `docs/public/sw.js` 一致，页面导航优先走网络，仅缓存适用的同源资源。
- **SITE-06 · MUST** 内容图片使用真实 `img` 和有意义的 `alt`，复用 `ImageViewer.vue`。保留点击放大、缩小、复位、拖动、滚轮、双指缩放、Esc、关闭按钮和关闭后的阅读位置。博客封面打开预览，标题进入文章。WorkrPi 图集预览当前选图。区分实拍、官网预览与演示数据，标明素材来源及适用许可。

## 博客与最近更新

- **PUB-01 · MUST** 用 `npm run blog:new -- my-first-post` 可在 `docs/blog/posts/` 与 `docs/en/blog/posts/` 创建同名草稿。文章需有一级标题和有效的 `YYYY-MM-DD` 日期，`tags` 如有须为数组。发布时移除两份文件名的 `.draft`。保留 `srcExclude` 和 `posts.data.mjs` 的双重过滤，草稿不得出现在生产页面、搜索或列表中。
- **PUB-02 · MUST** `docs/blog/materials/` 是离线归档，遵循 `docs/blog/materials/README.md`。原稿、静态 HTML、幻灯片与生成脚本保留相对图片路径，正式文章可用 `/images/blog/`。图片变更同时验证归档相对路径和构建产物，不批量替换归档路径。
- **PUB-03 · MUST** 在 `docs/.vitepress/updates.mjs` 维护双语日志。按 UTC 日期倒序排列，区分 `stable`、`preview`、`commit`。仅合并同仓库、同日、同类型的关联版本，每个标签或提交保留来源。同步 `docs/updates/index.md` 和 `docs/en/updates/index.md` 的覆盖日期，验证筛选、搜索和重置。

## 工作流程与验收

1. 开始前检查 `git status -sb`、`git log -3 --oneline`、目标文件和远程主线。默认只修改本仓库。查证时按需参考 `pi-rust`、`rpi-extension`、`rpi-package`、`rpi-skills`、`rpi-work`、`rpi-plugins` 和 `rpi-portal`。
2. 使用 Node.js 22 和 npm。首次安装或锁文件变化后运行 `npm ci`。本地开发用 `npm run docs:dev`。修改后运行 `npm run docs:build`、`git diff --check`，用 `npm run docs:preview` 检查受影响的页面、图片、锚点、语言切换及兼容跳转。项目可用命令以 `package.json` 为准。
3. 修改交互时验证中英文、明暗主题、手机、平板、桌面和宽屏。按实际改动测试点击、键盘、触控、复制、切换路由及刷新。检查安装按钮出现时导航仍可用，弹窗关闭后恢复焦点和滚动，浏览器控制台无新增错误。
4. 临时构建目录放在系统临时目录下。macOS 使用 `mktemp -d "${TMPDIR%/}/rpi-docs.XXXXXX"`，指定 `CARGO_TARGET_DIR` 前先创建目录。示例工具链见 `README.md`，`RPI_BIN` 可指定宿主路径。修改 Rust 示例时按影响范围检查格式、Clippy 和以下命令。

   ```sh
   cargo test --locked --manifest-path examples/rpi-text-stats/Cargo.toml
   python3 examples/check_extension.py
   python3 examples/compare_tool_runs.py
   ```

   对照实验应分别出现 `calls=0` 和 `calls=1`。核对工具名、错误标记和 `details`，仅凭最终回复或 `completed` 无法证明工具被调用。

### 提交与发布

- **REL-01 · MUST** 提交前运行 `git diff --cached --check` 并核对暂存范围。只提交本次任务的文件，排除 `node_modules/`、VitePress 缓存与构建产物、Cargo `target/`、`.rpi/`、草稿和凭据。按本仓库默认流程提交并推送 `main`。遇到并行提交时先检查、整合并重新验证。
- **REL-02 · MUST** PR 只构建。`main` 发布由 GitHub Actions 同步 `docs/.vitepress/dist/` 到 RustFS，`sync --delete` 会移除已不在产物中的对象。发布前检查意外删除，不直接修改线上桶。部署配置与密钥管理见 `README.md` 和 `deploy/`。
- **REL-03 · MUST** 按提交 SHA 查询 `deploy.yml`，等待对应运行成功。到 `https://rpi-docs.bigfisharc.cn/` 验证实际变更，目录 URL 带尾斜杠，普通页面用 `.html`。仅改维护文件时比对远端文件并检查中英文首页。最后检查 `git status -sb`，报告提交、部署链接、验证结果与未验证项。流水线已触发、部署成功和线上验收分别确认。
