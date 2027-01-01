---
description: "WorkrPi 桌面插件用 TAR 和 plugin.json 注册入口、面板与模板。了解随包原生资源、安装授权、升级和卸载的影响。"
---

# WorkrPi 桌面插件

打开[插件扩展地图](./map.md)，从桌面界面定位挂载位置，查看面板接口、权限要求和清单示例。

第一次使用？先看[桌面插件怎么用](./usage.md)，按步骤查看 Token 用量、提取 JSON 字段、生成 Git 评审草稿，或让 Agent 打开面板。

WorkrPi 桌面插件是可在桌面工作台中安装的可选功能包。一个未压缩的 POSIX ustar TAR 可以同时组合：

- **桌面界面贡献**：斜杠命令模板、只读设置面板、侧栏入口、右侧交互面板
- **原生 Agent Package、独立技能（SKILL.md）与预构建 rpi 扩展**
- 对已安装全局资源的精确引用（按名称、版本与 SHA-256）

[`pi-rust/rpi-plugins` 仓库](https://github.com/pi-rust/rpi-plugins) · [插件目录（20 个）](./catalog.md) · [编写与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 插件如何工作

```text
plugin.json（清单）
  ├─ resources：package / skill / extension（bundled 或 global 引用）
  ├─ contributions：promptTemplate / settingsPanel / ui 入口
  └─ panels/component.json：交互面板（HTML + 声明的宿主能力）
            │
            ▼
WorkrPi 导入 TAR → 预览依赖与权限 → 用户确认 → 节点安装原生资源 + 桌面注册
            │
            ▼
项目树入口 / 左栏图标 / 右栏页签 / 斜杠菜单 / 插件设置
```

- **TAR 限制**：≤32 MiB、≤512 条记录、`plugin.json` ≤64 KiB；禁止链接、特殊条目、路径穿越、大小写冲突、GNU/PAX 扩展头与拼接归档。
- **清单 Schema**：`schemaVersion` 为 `1` 或 `2`；v2 支持桌面挂载点与原生资源依赖。`id` 稳定（最长 64 字节），`version` 为 SemVer，`engines.work` 声明兼容的 WorkrPi 版本范围。
- **资源来源**：`bundled`（包内 package / skill / extension，其中扩展按 `targets` 指定各平台库文件）或 `global`（按种类、名称、版本与 SHA-256 复用已安装全局资源）。
- **交互面板**：`panels/component.json` 声明的 HTML 通过宿主能力桥调用文件、任务、存储、草稿、网络、调度、浏览器、用量或 Chromium 等受限能力；每项能力必须在安装预览中授权，可在插件详情撤销。

## 安装与升级

### 在 WorkrPi 中安装

1. 打开「设置 → 集成 → 资源目录 → 发现资源 → 插件」，选择插件并点「安装」查看详情；或在「已安装 → 插件」点「导入插件 TAR」。
2. 核对插件 ID、版本、随包资源、依赖、面板权限与归档 SHA-256。
3. 确认后节点安装原生资源并回读，桌面写入注册。
4. 安装完成后从对应入口打开（项目树、左栏图标、右栏标签、斜杠菜单或插件设置）。

只有界面贡献、没有原生资源的插件可直接注册；声明原生资源或依赖的 TAR 需要本机有可用的 `rpi`，并由节点完成原生安装与回读。

### 使用 CLI 安装

先从 [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/releases/tag/v0.1.71) 下载对应平台的 `rpi-work-cli-*` 归档，核对同名 `.sha256`，解压并将 `rpi-work` 所在目录加入 `PATH`。用 `rpi-work --help` 检查。

先用 `rpi-work search review` 确认当前索引包含评审插件。以下示例用短名安装。

```sh
rpi-work install review-workbench
rpi-work list
```

若索引没有目标插件，请从[插件发布页](https://github.com/pi-rust/rpi-plugins/releases)下载对应版本，校验 SHA-256，进入下载目录后用 `rpi-work install ./文件名.tar`。更新单个插件用 `rpi-work update review-workbench`，移除用 `rpi-work remove review-workbench`。

例如，下载并校验 [Token Usage 1.2.2](https://github.com/pi-rust/rpi-plugins/releases/tag/token-usage-v1.2.2) 的 TAR 后，在下载目录中按需授权。

```sh
rpi-work install ./token-usage-1.2.2.tar \
  --grant-panel desktop.usageNodes \
  --grant-panel desktop.queryUsageEntries \
  --grant-panel desktop.storage.get \
  --grant-panel desktop.storage.set \
  --grant-panel desktop.storage.delete
```

- `install`、`update`、`remove` 也接受目录或本机注册表中唯一的短名；`update --all` 会跳过只从 TAR 导入的插件。
- 如果桌面或无头节点已占用同一数据目录，先退出本机宿主再执行 CLI 安装或更新；已打开的桌面会在窗口重新激活时读取注册变更。
- 停用或移除桌面插件不会自动删除仍被其他项目或会话使用的全局原生资源；需要单独在资源目录核对。

### 发行源与镜像

| 来源 | 地址 |
| --- | --- |
| 默认（GitHub） | `https://github.com/pi-rust/rpi-plugins/releases/latest/download/plugin-index.json` |
| CDN | `https://assets.bigfisharc.cn/rpi-plugins/releases/latest/download/plugin-index.json` |
| 桌面发现页 | 官网 `/api/packages?type=plugin` 汇总官方稳定 Release 与旧版总索引 |

```sh
rpi-work install review-workbench --source cdn
rpi-work update review-workbench --source github
rpi-work search --source https://mirror.example/plugins/plugin-index.json
```

环境变量 `RPI_WORK_PLUGIN_INDEX_URL` 覆盖默认索引，`RPI_WORK_PLUGIN_CDN_INDEX_URL` 覆盖 CDN 索引。下载 TAR 时按插件各自的 Release 锁定版本，校验归档大小、SHA-256、清单、身份、版本与 Work 兼容范围。

## 官方插件目录

仓库当前包含 **20 个桌面插件**。多数插件的 README 标注 0.2.0 候选/预览状态或增强预览，所需 WorkrPi 版本与权限以安装预览页为准。详细功能、使用步骤与权限见 [插件目录](./catalog.md)。

| 分类 | 插件 | 主要用途 |
| --- | --- | --- |
| 项目与代码 | [`project-runner`](./catalog.md#project-runner) | 运行 Git / Cargo / npm / Python 检查并比较复测结果，生成诊断草稿 |
| 项目与代码 | [`git-workbench`](./catalog.md#git-workbench) | 只读审查 Git 状态、差异与历史，生成评审/分组提交建议草稿 |
| 项目与代码 | [`prompt-manager`](./catalog.md#prompt-manager) | 项目提示词模板、变量替换、收藏与历史版本 |
| 项目与代码 | [`file-compare`](./catalog.md#file-compare) | 文件/目录对比与三方合并（保存替换左侧文件） |
| 项目与代码 | [`markdown-preview`](./catalog.md#markdown-preview) | 预览、编辑、导出静态 HTML 的 Markdown 面板 |
| 项目与代码 | [`data-toolbox`](./catalog.md#data-toolbox) | JSON / YAML 校验、格式化、互转与 JSON Pointer 提取 |
| 项目与代码 | [`project-knowledge`](./catalog.md#project-knowledge) | 按需检索工作区并生成带引用的提问草稿 |
| 项目与代码 | [`log-diagnostics`](./catalog.md#log-diagnostics) | 筛选日志、基线复测与受限跟踪 |
| 外部系统 | [`api-client`](./catalog.md#api-client) | 公开 HTTPS GET 请求调试、字段断言与检查配置 |
| 外部系统 | [`database-manager`](./catalog.md#database-manager) | SQLite 结构查看、参数化只读查询与查询计划 |
| 外部系统 | [`docker-manager`](./catalog.md#docker-manager) | 查看 Compose 容器状态、健康检查与日志 |
| 外部系统 | [`ssh-manager`](./catalog.md#ssh-manager) | 核对主机密钥后执行固定只读 SSH 检查 |
| 外部系统 | [`forge-review`](./catalog.md#forge-review) | 读取 GitHub / GitLab Issue、PR/MR 与 CI 状态 |
| 外部系统 | [`rpi-browser`](./catalog.md#rpi-browser) | 基于本机 Chromium / Chrome 的右栏浏览器，预览版 0.4.0 |
| 协作与运行 | [`agent-group-chat`](./catalog.md#agent-group-chat) | 多 Agent 讨论与 `rpi-mess` 共享房间 |
| 协作与运行 | [`rpi-agent-flow`](./catalog.md#rpi-agent-flow) | 目标拆分、Bot 协作、任务转派与团队复盘（增强预览） |
| 协作与运行 | [`review-workbench`](./catalog.md#review-workbench) | 评审计划模板与原生评审清单 |
| 协作与运行 | [`token-usage`](./catalog.md#token-usage) | Token 用量、缓存、费用趋势与会话明细 |
| 协作与运行 | [`session-trace`](./catalog.md#session-trace) | 会话调用链、模型请求、工具结果与 Langfuse Trace |
| 协作与运行 | [`job-scheduler`](./catalog.md#job-scheduler) | 项目定时任务面板（预览版，需要节点调度能力） |

### 版本与预览状态说明

- 大部分 0.2.0 候选包的面板只写入**可审阅的会话草稿**，由用户手动发送；随包技能（如 `work-sqlite-read-v2`、`work-compose-read-v2`、`work-ssh-check-v2`、`work-forge-read-v2`）在会话中执行实际命令，需要会话启用 `read` 与 `bash` 以及所列依赖。
- `rpi-browser` 0.4.0 为预览版，需要包含 `browser.toolbar`、原生 `desktop.chromium` 面板和 `chromium.*` 工具的 WorkrPi 构建；TAR 不包含宿主实现与浏览器二进制，暂不支持 Windows。
- `job-scheduler` 0.2.x 为预览版，需要节点提供 `node.scheduler.*` 六项调度能力；在 WorkrPi 0.1.39 上时钟入口可打开但新建任务不可用。
- `rpi-agent-flow` 0.52.0 为增强预览，提供 Bot 协作中心、项目启动向导、阶段关联、任务转派、场景组队与团队复盘等面板。
- 升级会更换插件包摘要，旧包的运行状态可能无法续查；请等在途任务结束再升级。升级若改变同名原生资源，需先处理已有版本和引用或使用新资源名。

### 命令行定时任务 `rpi-cron`

仓库 `crates/rpi-cron` 提供原生前台调度扩展，适合只需运行本地命令或提示词的计划任务：

```sh
cargo build --locked -p rpi-cron
rpi --extension <动态库路径> --cron
rpi --cron-list
rpi --cron-run=git-status
rpi --cron=/path/to/jobs.json
```

配置文件为 `.rpi/cron.json`，支持 `cron`（五字段 + 固定偏移）、`every`（固定秒数）、`at`（RFC 3339 一次）三种调度，以及 `command`（参数数组）与 `prompt`（独立非交互 rpi 会话，默认无工具）两种动作。支持最多 4 个并发任务、超时、错过的触发合并（`catchUp`）、状态目录与中断标记。详见 [插件目录的 rpi-cron 小节](./catalog.md#rpi-cron)。

## 安全与权限

- 面板权限按能力声明并在安装预览中授权；撤销面板授权后无法继续调用对应宿主能力。
- 所有面板只应处理用户可见、可审阅的数据；会话草稿由用户手动发送，发送后的参数与结果可能交给模型。
- 随包技能安装为全局资源时，其他项目也可能发现它；移除插件后请单独核对保留的资源。
- 外部系统（数据库、Docker、SSH、托管平台、API）只使用已授权目标与脱敏数据；常见凭据会尝试隐藏，但不能保证识别全部敏感内容。
- 不要在生产项目放入生产凭据；先在隔离项目验证插件行为与权限。

## 编写与发布插件

- 源码布局、`plugin.json` 字段、资源与界面贡献、`panels/component.json`、能力桥调用、截图配方、TAR 打包脚本见 [编写与发布](./authoring.md)。
- 发布标签：稳定版 `<插件 ID>-v<清单版本>`，预览版 `<插件 ID>-v<清单版本>-preview`；标签中的 ID 与版本必须与同一提交中的一个 `plugin.json` 一致。
- 官方 CI 在 macOS、Linux、Windows 的 ARM64 / x86_64 六个平台构建与测试，打包后产出多平台 TAR、`.sha256`、安装索引、截图索引与 PNG；稳定版资产可自动镜像到 CDN。
- 第三方插件提交官网目录的流程见 [如何收录](/ecosystem/submit#workrpi-桌面插件)。

## 相关阅读

- [插件目录](./catalog.md)：20 个插件与 rpi-cron 的详细说明
- [编写与发布](./authoring.md)：清单、面板权限、TAR 打包、Release 与 CDN
- [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)：桌面内安装、配置与卸载
- [扩展目录](/extensions/)：插件可携带的 35 个原生扩展
- [如何收录](/ecosystem/submit)
