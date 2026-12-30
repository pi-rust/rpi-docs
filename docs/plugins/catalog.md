---
title: "WorkrPi 桌面插件目录"
description: "按任务查找 WorkrPi 插件，了解 Git 审查、项目测试、Token 用量和定时任务等插件的入口、权限和依赖。"
---

# 插件目录

第一次使用？先看[桌面插件怎么用](./usage.md)，按步骤查看 Token 用量、提取 JSON 字段、生成 Git 评审草稿，或让 Agent 打开面板。

`rpi-plugins` 仓库当前包含 20 个桌面插件。多数插件的 README 标明 0.2.0 候选/预览状态；请按安装预览页的版本、权限和依赖说明操作。图标或入口名称以中文界面为准。

## 项目与代码

### project-runner — 项目测试 {#project-runner}

在项目树中打开「项目测试」，选择检查并在系统窗口核对实际命令和目录，每次运行都需确认。

| 检查 | 范围 |
| --- | --- |
| Git | 暂存区空白问题及冲突标记（不含未暂存内容和单元测试） |
| Cargo | 项目根目录 `cargo test --locked --offline` |
| npm | 项目根目录 `npm --offline test` |
| Python | `python3 -B -m unittest discover -v` |

- 权限：`desktop.tasks.run`、`desktop.tasks.status`、`desktop.insertDraft`、`desktop.observeWorkspace`、`desktop.storage.get`、`desktop.storage.set`。
- 按节点和项目保存最近 10 次检查的摘要（不保存日志正文），支持与上次同项检查比较；单次上限 180 秒，stdout/stderr 各保留末尾 4 KiB。
- 失败时可筛选日志并「准备诊断」写入草稿（最多引用最后 800 字符，尝试隐藏常见密钥但不保证完全脱敏）。
- 只应在可信项目使用：测试脚本可以读写本机文件并访问网络。

### git-workbench — Git 变更审查 {#git-workbench}

只读审查 Git 状态、差异和文件历史，可把评审范围、分组提交建议写入草稿；不操作暂存区、不提交、不推送。

- 权限：四项（读取 Git 状态/差异/历史、追加草稿）。
- 已暂存和未暂存修改分别列出；大差异按 UTF-8 字节分页，预览约 256 KiB。
- 读完宿主返回的全部片段后可标记已读；切换分支、暂存或外部编辑后需刷新。
- 「准备评审」生成可编辑的路径/范围/差异摘要（不自动附补丁），草稿最多 4096 字节；写入前核对分支、路径、状态与暂存范围。
- 「准备分组提交建议」最多 12 项已读条目；任一项失效则整份草稿不写入。
- 需要 WorkrPi 0.1.x（最低 0.1.61）。

### prompt-manager — 提示词管理 {#prompt-manager}

在当前项目维护提示词模板、变量替换、收藏和最近三版历史。

- 权限：四项；数据按节点与项目保存在 15 KiB 内的插件存储中。
- 模板正文与最终草稿各最多 4096 UTF-8 字节；变量最多 16 个，只在本次预览存在。
- 编辑冲突时可「读取最新模板，保留编辑为新副本」；存储不适合保存密钥。
- 关闭或重载时未保存的编辑会丢失；卸载前如需清空模板需在各项目中删除。

### file-compare — 文件与目录对比 {#file-compare}

只读对比两个项目相对路径的文件或目录，并提供三方合并。

- 权限：文件列表、文本读取、追加草稿、本机文件保存。
- 文件模式每侧最多 256 KiB UTF-8 内容；目录模式每侧最多 300 条目，按相对路径与摘要比较。
- 三方合并：基于行比较基准/左侧/右侧（各最多 256 KiB），最多 100 处冲突；**保存会替换左侧文件**，保存前核对三份文件摘要与原生确认框。
- 合并结果最多 8192 字节才可保存；合并后建议运行项目测试。

### markdown-preview — Markdown 预览 {#markdown-preview}

预览、编辑并导出项目内 Markdown 文档。

- 权限：文件名搜索、读取文本、写入草稿、本机文件保存。
- 只显示 `.md`、`.mdown`、`.markdown`；支持目录、源码对照、标题/表格/引用/任务列表/代码块。
- 原始 HTML 按文本显示，不打开网页或下载图片；预览上限 128 KiB。
- 「导出静态 HTML」只包含正文与样式，外链/图片/原 HTML 保持文本。
- **保存会替换原文件全文**：先备份；保留统一 LF 或 CRLF；混合换行、旧式 CR 或超过 8192 字节时只能预览与复制。

### data-toolbox — JSON / YAML 工具箱 {#data-toolbox}

校验、格式化、JSON 与 YAML 互转，按 JSON Pointer 查找和提取。

- 权限：仅追加草稿；处理时不上传、不写文件、不持久化输入。
- 输入上限 128 KiB，输出 512 KiB，最多 48 层、10000 个节点。
- 支持缩进 JSON、紧凑 JSON、YAML（js-yaml 4.3.0 的 JSON_SCHEMA）；拒绝重复键、锚点、合并键、负零、非有限数和可能失真的长数字。
- 转换只保留解析后的数据值：注释、引号风格和字段顺序可能变化，不要直接覆盖原文件。
- 需要 WorkrPi 0.1.x（最低 0.1.61）。

### project-knowledge — 项目知识库 {#project-knowledge}

按需检索工作区（无向量索引），选择引用行并生成带引用的问题草稿。

- 权限：`desktop.files.search`、`desktop.files.read`、`desktop.insertDraft`。
- 关键词最多 256 字节；宿主结果上限 100 条；面板筛选 Markdown、MDX、TXT、RST、AsciiDoc。
- 最多选择 5 条引用，草稿总量 4096 字节；写入前复核 SHA-256，原文变化时提示。
- 原文移动后仅当完整行在同一文件中唯一匹配时提供新位置；原文已改或重复时停止。

### log-diagnostics — 日志诊断 {#log-diagnostics}

读取项目内单个 UTF-8 日志文件，筛选错误/警告、设置基线并复测。

- 权限：`desktop.files.read`、`desktop.insertDraft`。
- 单文件最多 512 KiB、5 万行；单行显示最多 500 字符。
- 常见凭据行自动隐藏，检测到私钥标记时停止；仍需使用脱敏样本。
- 可设置基线比较匹配行数；手动开启「跟踪变化」后每 3 秒核对摘要，最多 20 次；隐藏面板会停止跟踪。
- 草稿只包含统计，不包含路径、过滤词或原始内容。

## 外部系统

### api-client — API 调试 {#api-client}

仅支持公开、无需认证的 HTTPS GET 请求，校验状态码与 JSON 字段。

- 权限：`desktop.files.read`、`desktop.network.get`、`desktop.insertDraft`。
- URL 路径/查询参数可用 <code v-pre>{{变量}}</code>，最多 16 个变量，值只在当前面板保留；禁止在 URL 中放密钥。
- 最多 12 条不同 JSON Pointer 断言；预期值按 JSON 比较（数字 `42` 与字符串 `"42"` 不同）。
- 每次请求需本机原生确认；可保存项目检查配置（`checks/*.json`）复用模板与预期值。
- 未覆盖鉴权、POST、本机接口；超时或拒绝不会自动重试。

### database-manager — SQLite 查询 {#database-manager}

针对项目内 SQLite 数据库查看结构并写只读查询草稿，由随包技能 `work-sqlite-read-v2` 在会话中执行。

- 权限：面板仅 `desktop.insertDraft`；脚本需要 Python 3.11+、会话 `read` 与 `bash` 授权。
- 支持 `.db`、`.sqlite`、`.sqlite3`；列出表/视图、字段、索引、外键；`SELECT` / `WITH` 参数化查询（最多 32 个参数）和查询计划。
- 只读连接，拒绝符号链接、附加库、扩展加载和写操作；最多 100 行、64 列，长文本截到 512 字符，执行超过 3 秒中断。
- 建议对脱敏副本操作；活动 WAL 库可能涉及共享内存文件。仅支持 SQLite。

### docker-manager — Docker 检查 {#docker-manager}

查看本机 Docker Engine（Compose）中的服务状态、健康检查和日志，由 `work-compose-read-v2` 执行。

- 权限：面板 `desktop.insertDraft`；脚本需要 Python 3.11+、`read`、`bash`。
- 支持 Docker Desktop / 系统套接字，手动选择 Colima 时使用 `~/.colima/default/docker.sock`。
- 按 Compose 项目名和根目录标签筛选，最多 50 个容器；多副本需指定短容器 ID；仅 GET，不重启、不加载项目配置。
- 详情包含状态、健康、重启次数、OOM 标志与退出码；日志读取最近 1–100 行；请求超时 15 秒。
- 容器标签可伪造，仅对可信引擎使用。

### ssh-manager — SSH 诊断 {#ssh-manager}

对已授权主机执行固定只读检查，由 `work-ssh-check-v2` 执行。

- 权限：面板 `desktop.insertDraft`；脚本需要 Python 3.11+、`read`、`bash`。
- 检查：`uname -sr`、`uptime`、`df -Pk /`，以及可选单个 systemd 服务的 `systemctl show` 状态。
- 需要 POSIX OpenSSH、默认公钥或本机认证代理；忽略 SSH 配置，禁用转发、密码和交互授权。
- 连接超时 8 秒、整体 20 秒、输出上限 4 KiB / 10 行；主机密钥不符或失败即停止。
- 不提供交互终端，不能启停服务。

### forge-review — 托管平台审查 {#forge-review}

读取 GitHub / GitLab 的 Issue、PR / MR 与 CI 状态，由 `work-forge-read-v2` 执行。

- 权限：面板 `desktop.insertDraft`；脚本需要 Python 3.11+、`read`、`bash`。
- POSIX 系统使用已登录的 `gh`（github.com）或 `glab`（gitlab.com）；只用 GET，不发送评审或远端更改。
- 可粘贴标准 HTTPS 链接解析表单；PR/MR 可指定完整头提交 SHA；读取前后核对分支与提交，期间变化时停止。
- 每条 CLI 请求限 20 秒、1 MiB；检查截断时报告可见条数与总数；流水线版本不符或不可见时保留未知状态。
- 需要目标仓库授权；注意 API 限流。

### rpi-browser — Chromium 浏览器 {#rpi-browser}

在 WorkrPi 右栏使用本机 Chromium / Google Chrome 无窗口进程浏览网页，并按需授权当前会话查看或操作。

- 预览版本 0.4.0，需要包含 `browser.toolbar`、`desktop.chromium` 面板和 `chromium.*` 工具的 WorkrPi 构建；TAR 不包含浏览器二进制。
- 平台：macOS 需要 `/Applications/Chromium.app` 或 `Google Chrome.app`；Linux 查找 `/usr/bin/chromium` 等（未实机验证）；暂不支持 Windows。
- 账号资料保存在配置目录 `chromium-profiles`；最多 9 个账号，支持并排预览（2–4 个两列，5–9 个三列）。
- 「授权 AI」可选择「仅查看」或「允许操作」，仅对当前文档有效，空闲 15 分钟后过期；接管、刷新、切换标签或关闭视图会使授权失效。
- 附件每批最多 8 个、单个 ≤16 MiB、合计 ≤32 MiB；同源直链另存最多 4 MiB；默认阻止网页自行下载。
- 登录、密码、验证码、付款、发布和删除请人工处理。

## 协作与运行

### agent-group-chat — Agent 群聊 {#agent-group-chat}

在 WorkrPi 会话中让多个 Agent 讨论同一个问题，或连接已有的 `rpi-mess` 共享房间。

- 需要节点安装 `rpi-mess` 全局扩展（当前说明使用 0.1.1）并在资源配置中启用 `agent-group-chat-extension-0-3-2` 与 `rpi-mess`。
- 支持点名（`@critic` 等）选择本轮参与者；共享房间由 Mess 服务保存消息，可跨节点读写。
- 需要 WorkrPi 0.1.38+ 兼容版本和 rpi 0.36.0+。

### rpi-agent-flow — Agent Flow {#rpi-agent-flow}

把目标拆成多个任务，让独立 Agent 并行检查项目，再由后续任务汇总报告；支持计划审阅、手动分工与依赖。

- 从窗口最左侧「Bot 协作中心」图标进入；项目启动向导可选研发、产品迭代、代码审查、内容运营等场景。
- 包含 Bot 工作流、规划（项目总览/阶段/依赖）、收件箱与任务转派、团队组队、知识复盘等面板。
- 0.52.0 为增强预览，部分入口可通过「设置 → 集成 → 插件管理 → rpi-agent-flow → Bot 导航」调整。
- 依赖用于提示，不拦截其他面板的派发；任何派发前都需显式确认。

### review-workbench — 评审工作台 {#review-workbench}

在会话中拟定代码评审计划，或使用原生扩展查看评审清单。

- 输入框 `/review-plan` 把预期行为、边界条件和回归测试要求填入草稿。
- 在本机项目资源配置中启用评审 Package、Skill 和 `review-workbench-extension-0-1-2` 后，可在会话中运行 `/review-checklist`。
- 需要 WorkrPi 0.1.38+ 及就绪的本机 rpi 节点。

### token-usage — Token 用量 {#token-usage}

查看节点和会话的 Token 用量、缓存、费用趋势与会话明细。

- 需要支持增量用量查询和插件存储的 WorkrPi 桌面端及节点。
- 权限：`desktop.usageNodes`、`desktop.queryUsageEntries`、`desktop.storage.get`、`desktop.storage.set`、`desktop.storage.delete` 等（安装时确认）。
- 点击窗口最左侧图标栏的柱状图图标打开；演示截图使用虚构数据。

### session-trace — 会话调用链 {#session-trace}

按轮次查看会话的原生消息、模型请求、工具结果，并关联 Langfuse Trace 与 Observation（子 Agent、并行调用、耗时、Token、费用）。

- 需要 WorkrPi 0.1.52 或兼容版本；远程节点也需升级。
- 在持有会话的节点数据目录创建 `langfuse-read.json`（`baseUrl`、`publicKey`、`secretKey`），限制文件权限；面板读取时重新加载配置。
- 默认按 WorkrPi 会话 ID 匹配 Langfuse `sessionId`，可用 `sessionIds` 映射。
- 长内容以带截断提示的预览显示。

### job-scheduler — 定时任务 {#job-scheduler}

从最左侧时钟图标打开项目定时任务面板，支持固定间隔、指定时刻或 Cron 表达式配置任务并查看最近一次结果。

- 0.2.x 为桌面预览版，需要支持插件交互面板和 `node.scheduler.*` 能力的 WorkrPi 与节点；安装时需授权六项调度能力。
- 在已知的 WorkrPi 0.1.39 上，面板可打开但节点尚未支持 `node.scheduler.list`，新建任务不可用。请在具备完整节点调度能力的宿主中使用。
- 原生命令行的调度器见下文 `rpi-cron`。

## rpi-cron

位于 `rpi-plugins/crates/rpi-cron` 的原生扩展，让前台 rpi 进程按计划运行本地命令或发送提示词。

```sh
cargo build --locked -p rpi-cron
rpi --extension <动态库路径> --cron
rpi --cron-list
rpi --cron-run=git-status
rpi --cron=/path/to/jobs.json
```

配置 `.rpi/cron.json` 示例：

```json
{
  "jobs": [
    {
      "id": "weekday-digest",
      "schedule": { "type": "cron", "expression": "0 9 * * 1-5", "offset": "+08:00" },
      "action": { "type": "prompt", "text": "读取 TODO.md 并汇总未完成事项。", "tools": ["read"] },
      "timeoutSeconds": 120
    },
    {
      "id": "git-status",
      "schedule": { "type": "every", "seconds": 300 },
      "action": { "type": "command", "argv": ["git", "status", "--short"] },
      "timeoutSeconds": 30
    }
  ]
}
```

| 配置 | 含义 |
| --- | --- |
| `cron` | 五字段 Cron（分、时、日、月、星期），`offset` 为固定 UTC 偏移（默认 `+00:00`，无夏令时） |
| `every` | 按固定秒数重复，从首次保存调度状态起算 |
| `at` | 在 RFC 3339 指定时间执行一次 |
| `prompt` | 使用同一 rpi 和本机模型配置，每次启动独立临时会话；关闭扩展、技能和项目上下文；默认无工具，可用 `tools` 启用的内置工具；`model` 可省略 |
| `command` | 用参数数组直接执行，以启动用户权限运行 |

- `enabled` 默认 `true`；`cwd` 默认项目根目录；`timeoutSeconds` 默认 1800（1–86400）。
- 最多同时运行 4 个任务；同一任务同一时间只运行一份；执行期间经过的触发点会跳过。
- `catchUp` 默认 `true`：重启时把错过的触发合并成一次；设为 `false` 则跳过。
- 状态保存在配置旁的 `<配置文件名>.state/`，每个任务保留最近一次结果，stdout/stderr 各保留前 32 KiB。
- 崩溃后把运行中的任务标记为 `interrupted`，不会在重启后自动重跑；正常停止会取消在跑任务并终止进程树。
- 原生入口已在 rpi 0.36.0 验证；宿主启动需要有效模型配置，`command` 任务本身不发送模型请求。

## 相关阅读

- [插件编写与发布](./authoring.md)
- [WorkrPi 桌面使用指南：资源与插件](/workrpi/desktop/resources)
- [插件仓库交付清单](https://github.com/pi-rust/rpi-plugins/blob/main/docs/OFFICIAL_PLUGINS.md)
