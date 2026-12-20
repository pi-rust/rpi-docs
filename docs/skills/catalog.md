# 技能目录

本页列出 `rpi-skills` 四个业务域中的全部 54 个技能。安装方式见 [技能概览](./index.md#安装技能)。

rpi 1.4.0 按名称安装技能时要求清单名为 `rpi-skills-<领域>.json`。官方技能集 v0.1.5 改用 `<领域>.json`，直接解析这一版会报 `invalid Skill index entry`。按名称安装时固定兼容的技能集版本 `0.1.4`，需要 v0.1.5 时请从目录导入。

```sh
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
```

## rpi

rpi 日常使用、WorkrPi 插件、原生扩展、资源管理和打包发布。

| 技能 | 用途 |
| --- | --- |
| `rpi-usage` | rpi 与 WorkrPi 实操入口：首次启动、选择模型、调用技能、安装资源，以及判断该写桌面插件、原生扩展还是 Agent Package |
| `rpi-resource-management` | 安装、检查和更新 Skill、Extension、Package；项目/全局作用域、发布清单、本地快照，以及资源在会话中不可见的排查 |
| `rpi-session-resources` | 配置或排查原生 JSONL RPC 会话启动资源：`--resource-config`、`main_package`、常驻指令、精确工具白名单、`get_resource_state` 与技能可见性 |
| `rpi-extension-authoring` | 使用 `rpi-plugin-sdk` 编写、调试和验证原生 Rust 扩展：cdylib、ABI、工具/命令注册、生命周期、`rpi dev` |
| `rpi-extension-packaging` | 为 Rust cdylib 准备 rpi 安装与目录发现：仓库元数据、预构建清单、平台 targets |
| `rpi-package-packaging` | 把技能、指令、提示词命令和可选原生扩展打包为 Agent Package，并准备目录元数据 |
| `rpi-architecture-boundaries` | 评审或修改 rpi Web/HTTP/ACP/原生架构时，判断功能与数据应归属哪一层 |
| `rpi-release` | 发布 rpi Rust workspace 版本：预检、版本递增、tag、GitHub Release、crates.io、安装渠道与官网部署 |
| `workrpi` | 编写和排查 WorkrPi 桌面插件：v2 `plugin.json`、GPUI 挂载点、扩展/技能/Package 依赖、TAR 打包与安装更新 |
| `work-basics` | 在 WorkrPi 中安全地检查项目、做小改动并基于证据验证结果 |
| `resource-authoring` | 编写规范的纯资源 Package、Skill 或显式构建的扩展，理解常驻指令与资源边界 |
| `plugin-review-checklist` | 为代码改动整理评审范围和回归清单 |

## rust

Rust 专题技能，覆盖语言核心、设计、错误处理、并发、性能与生态。

| 技能 | 用途 |
| --- | --- |
| `m01-ownership` | 所有权、借用与生命周期问题；常见 E0382/E0597/E0506 等借用检查错误 |
| `m02-resource` | 智能指针与资源管理：`Box`、`Rc`、`Arc`、`Weak`、`RefCell`、`Cell` |
| `m03-mutability` | 可变性与借用冲突：E0596、E0499、E0502 等 |
| `m04-zero-cost` | 泛型、Trait 与零开销抽象；E0277/E0308/E0599 等 |
| `m05-type-driven` | 类型驱动设计：typestate、`PhantomData`、newtype、marker trait、builder |
| `m06-error-handling` | 错误处理：`Result`、`Option`、`?`、`unwrap`/`expect`、panic、`anyhow`/`thiserror` 选择 |
| `m07-concurrency` | 并发与 async：Send/Sync、线程、channel、async 运行时 |
| `m09-domain` | 领域建模：DDD、实体、值对象、聚合 |
| `m10-performance` | 性能优化、基准测试、剖析与火焰图 |
| `m11-ecosystem` | Crate 集成与生态：Cargo、依赖、feature、模块可见性 |
| `m12-lifecycle` | 资源生命周期设计：RAII、`Drop`、连接池、懒初始化 |
| `m13-domain-error` | 领域错误设计：错误分类、恢复策略、重试与回退 |
| `m14-mental-model` | Rust 学习心智模型：如何理解所有权与借用检查器 |
| `m15-anti-pattern` | 代码评审中的反模式、常见陷阱与代码异味 |
| `rust-borrow-triage` | 诊断 Rust 借用检查错误，并选择能保留所有权、生命周期和预期行为的修复方式 |
| `rust-deps-visualizer` | 以 ASCII 图可视化 Rust 项目依赖（`/deps-viz`） |
| `rust-error-handling` | 设计或评审跨库与应用的 `Result` 类型、错误传播和恢复策略 |

## writing

| 技能 | 用途 |
| --- | --- |
| `technical-writing` | 面向明确读者起草或修订技术文档、实现说明与发布说明 |

## blogs

博客写作、图表、SEO 与运营技能，主要由 `blogs` 包和博客项目使用。

| 技能 | 用途 |
| --- | --- |
| `write-router` | 博客通用写作方法：材料加工、成文与审稿方法，以及题材选择、阶段顺序、技能调用与交付路由 |
| `content-strategy` | 根据读者、已有文章和素材规划选题、栏目与更新安排 |
| `blog-qa` | 终稿与发布前验收：Zola 元数据、链接与图片资源、含草稿构建检查，以及事实审校、渲染与视觉验收 |
| `blog-charts` | 制作可复现的折线图、柱状图、数值对比图和截图前后对比图 |
| `visualize` | 制作有证据价值的图表、流程图、时间线与交互解释 |
| `archify` | 生成经验证的架构图、流程图、时序图、数据流图、状态图、ERD、类图、树图、时间线等 |
| `diagram-design` | 品牌化架构图、架构差异图、IT 现状图、流程图、时序图、状态机、ERD、类图等 |
| `drawio-skill` | 创建和编辑可编辑的 `.drawio` / diagrams.net 文件 |
| `mermaid` | 为 Markdown 生成经验证的 Mermaid 图表 |
| `image` | 处理博客封面、插画与真实截图：确定信息用途、裁剪脱敏、压缩并检查正文与分享预览效果 |
| `ai-seo` | 优化内容以被 AI 搜索引擎引用或出现在 AI 生成的回答中 |
| `seo-audit` | 审查博客索引、搜索入口、文章元信息与链接（依据实际 HTML、Zola 产物和授权数据） |
| `schema` | 检查文章 JSON-LD 与结构化数据，不虚构作者、组织、评分或 FAQ |
| `site-architecture` | 围绕读者理解和现有文章规划栏目、导航与站内链接 |
| `analytics` | 基于现有 Umami 或导出的数据评估文章阅读与来源 |
| `copywriting` | 撰写或改写首页、落地页、定价页等营销文案 |
| `copy-editing` | 编辑、审阅和改进现有营销文案，或刷新过时内容 |
| `social` | 把已完成博客整理为社交传播稿，保留事实边界与来源 |
| `community-marketing` | 建设和利用在线社区推动产品增长与品牌忠诚度 |
| `competitors` | 创建竞品对比或替代方案页面，用于 SEO 和购买决策 |
| `competitor-profiling` | 从 URL 研究、画像和分析竞争对手 |
| `customer-research` | 开展、分析或综合客户调研 |
| `public-relations` | 公关、媒体报道、记者外联与媒体策略 |
| `video` | 使用 AI 工具或程序化框架创作、生成和制作视频内容 |

## 相关阅读

- [技能概览与安装](./index.md)
- [编写与发布技能](./authoring.md)
- [rpi-package 的 blogs 包](/packages/blogs)
