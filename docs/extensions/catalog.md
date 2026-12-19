# 扩展目录

本页列出 `pi-rust/rpi-extension` 目录中可安装的全部 35 个扩展。安装命令统一为：

```sh
rpi install <名称>
# 或显式从官方仓库安装 / 指定版本：
rpi install <名称> --github pi-rust/rpi-extension --version <版本>
```

版本与下载清单以仓库中的 [`catalog/packages.json`](https://github.com/pi-rust/rpi-extension/blob/main/catalog/packages.json) 为准。

## 终端、界面与服务入口

| 扩展 | 作用 |
| --- | --- |
| [`rpi-tui`](#rpi-tui) | 原生 rpi RPC 会话的终端前端：编辑器、补全、会话恢复和扩展界面 |
| [`rpi-run-stats`](#rpi-run-stats) | 在终端页脚下方显示实时统计：轮次、LLM 调用、工具执行、速度、Token 与费用 |
| [`rpi-web`](#rpi-web) | 浏览器工作区：项目与会话、流式回复、工具交互、文件预览与 Git 差异 |
| [`rpi-server`](#rpi-server) | 通过 TCP、WebSocket 或 WSS 提供原生 RPC 会话与实时事件订阅 |
| [`rpi-http`](#rpi-http) | 以 HTTP/SSE API 提供共享运行时（无前端） |
| [`rpi-acp`](#rpi-acp) | 在 Zed、Open WebUI Computer 等 ACP 客户端中使用 rpi |
| [`rpi-ui-adapter`](#rpi-ui-adapter) | 通过 ACP 把 rpi 连接到现有 Web 界面（Open WebUI） |

## 任务、规划与协作

| 扩展 | 作用 |
| --- | --- |
| [`rpi-plan-mode`](#rpi-plan-mode) | 只读规划模式：调查需求、提交 Markdown 计划供审阅，不执行修改 |
| [`rpi-goal`](#rpi-goal) | 会话级持久目标：跨多次结算持续推进，直到完成、受阻、等待或触发限制 |
| [`rpi-todo`](#rpi-todo) | 当前会话的待办清单，跟踪待处理、进行中和已完成任务 |
| [`rpi-optchat`](#rpi-optchat) | 会话记忆：有限摘要视图与 `zoom` / `search` 回忆工具 |
| [`rpi-btw`](#rpi-btw) | `/btw` 只读旁问：不打断主对话，也不写入主对话记录 |
| [`rpi-ask-user`](#rpi-ask-user) | 交互式提问：文本、选项或确认对话框，返回结构化答案 |
| [`rpi-permissions`](#rpi-permissions) | 存储和检查工具允许/拒绝规则 |
| [`rpi-permission-gate`](#rpi-permission-gate) | 在危险的 `bash`、`write`、`edit` 前请求用户确认 |
| [`rpi-subagents`](#rpi-subagents) | `delegate_task`：由宿主管理的子 Agent，返回进度与结构化报告 |
| [`rpi-orchestrator`](#rpi-orchestrator) | `subagent`、`plan`、`dispatch`：子进程委派和会话级任务图编排 |
| [`rpi-workflow`](#rpi-workflow) | 创建、修改、检查和运行版本化的项目工作流 |
| [`rpi-background-tasks`](#rpi-background-tasks) | 启动后台命令，查看状态、读取输出或停止任务 |
| [`rpi-intercom`](#source-only-扩展) | 在独立 Git worktree 中编辑、检查和合并多个工作者的改动（源码构建） |
| [`rpi-host`](#source-only-扩展) | 连接显式配置的共享 Host 的工具（源码构建） |

## 代码、搜索与联网

| 扩展 | 作用 |
| --- | --- |
| [`rpi-codemode`](#rpi-codemode) | 在受限 JavaScript 中组合调用当前可用的原生工具 |
| [`rpi-codegraph`](#rpi-codegraph) | 通过本地 CodeGraph CLI 索引项目，查询符号、调用关系和依赖影响 |
| [`rpi-lens`](#rpi-lens) | 运行白名单内的 diff、Cargo check、格式或 Clippy 检查并返回诊断 |
| [`rpi-edit-diagnostics`](#rpi-edit-diagnostics) | 替换 `edit` 工具：精确匹配，失败时给出编译器风格的诊断 |
| [`rpi-websearch`](#rpi-websearch) | 无 API Key 查询公开网页和 GitHub 结果 |
| [`rpi-webfetch`](#rpi-webfetch) | 抓取公开 HTTP(S) 页面的有限文本，不执行 JavaScript |

## 模型、消息与平台集成

| 扩展 | 作用 |
| --- | --- |
| [`rpi-mcp-adapter`](#rpi-mcp-adapter) | 连接 MCP 服务器（stdio / Streamable HTTP），调用工具和资源 |
| [`rpi-mcp-server`](#rpi-mcp-server) | 把 rpi 发布为 MCP 服务器（stdio / Streamable HTTP） |
| [`rpi-im-message`](#rpi-im-message) | 飞书/Lark 与企业微信机器人长连接：接收消息并发送文本、Markdown 或卡片 |
| [`rpi-provider`](#rpi-provider) | 集成 DeepSeek、OpenRouter、OpenCode Go、llama.cpp、Proxy、Antigravity、OpenAI Codex 等模型供应商 |
| [`rpi-voice`](#rpi-voice) | 语音输入、按键说话（PTT）和可选语音回复 |
| [`rpi-office`](#rpi-office) | 通过 pi-for-office 任务窗格读写打开的 Excel、Word、PowerPoint 文档 |
| [`rpi-langfuse`](#rpi-langfuse) | 将 Agent 轨迹上报 Langfuse，并提供评分、Prompt 与 Trace 工具 |
| [`rpi-node`](#rpi-node) | 发现附近节点、连接远程节点、监督本地节点服务 |
| [`rpi-mess`](#rpi-mess) | 面向人与 Agent 的自托管群聊：局域网发现、任务分派、备用复制 |
| [`rpi-a2a`](#rpi-a2a) | 使用隔离的 rpi 会话通过 A2A 1.0 JSON-RPC 提供文本任务 |

## 各扩展说明

### rpi-tui

终端前端。安装一次后，在项目目录运行 `rpi` 即使用新界面。

```sh
rpi install rpi-tui
rpi
```

详见[界面与服务入口](./guides/frontends.md#rpi-tui)。

### rpi-run-stats

在终端页脚下方增加实时监控行，显示轮次、LLM 调用、工具执行、输出速度、首 Token 时间、响应时间、60 秒 TPM、输入/输出/缓存 Token、错误和美元费用。使用 `/stats on`、`/stats off`、`/stats` 或 `F8` 切换。

### rpi-web

浏览器工作区，支持项目会话、流式回复、工具交互、文件预览和 Git 差异。预览版本 `0.2.x-preview`，支持原生扩展入口和独立可执行文件两种方式。

```sh
rpi install rpi-web
rpi --webserver=init
rpi --webserver
```

详见[界面与服务入口](./guides/frontends.md#rpi-web)。

### rpi-server

通过 TCP JSONL、WebSocket 或 WSS 提供原生 RPC 会话和事件订阅；提供 `rpc_server` / `rpc_client` 工具，也可用 `rpi --server` 启动。

### rpi-http

仅 API 的 HTTP/SSE 服务，可与 `rpi-http-service` 独立可执行文件共用 `rpi-httpcore`。通过 `rpi --http --bind 127.0.0.1 --port 3030` 启动。

### rpi-acp

在 Zed、Open WebUI Computer 和其他 ACP 客户端中运行 rpi。支持流式回复、工具交互、权限请求和会话恢复。

### rpi-ui-adapter

通过 ACP 把 rpi 连接到现有 Web 界面，目前提供 Open WebUI 适配器（`--webui=openwebui`）。

### rpi-plan-mode

只读规划模式。使用 `/plan <请求>` 或 `plan_mode_start` 进入，规划期间只允许 `read`、`bash`、`docs` 和 `plan_mode_complete`；用 `plan_mode_complete` 提交计划并恢复原工具集。它不授予批准，也不执行计划。

### rpi-goal

给会话设置一个目标，Agent 在每次结算后自动继续，直到完成、受阻、等待外部事件或达到预算。支持 `/goal`、`/goal pause`、`/goal resume`、`/goal stop`、`/goal clear` 以及轮次、时间、Token 预算。

### rpi-todo

当前会话的待办清单，工具为 `todo`（`list` / `add` / `update` / `toggle` / `clear`），ID 从 0 开始，状态为 `pending`、`in_progress`、`completed`。命令 `/todos` 可查看。

### rpi-optchat

会话级持久记忆。把消息与工具活动记录为会话分支条目，折叠成有限摘要视图，提供 `zoom`、`search` 工具与 `/optchat view|zoom|search|note|import|profile` 命令；支持导入 Claude Code、ChatGPT、JSONL 和文本历史。

### rpi-btw

使用 `/btw <问题>` 发起只读侧聊，回答独立显示，不进入主对话记录。支持多轮、队列、隐藏和取消。需要 rpi 0.6.0+ 的 SideQuestion 协议。

### rpi-ask-user

交互式 `ask_user` 工具，可提出单个问题或最多 3 个顺序问题，支持选项、多选、自由文本和确认。问题文字 1–500 字符，选项最多 5 个（多选 6 个）；开放式问题不要设置 `timeout`。

### rpi-permissions

读写 `.pi/permissions.json`（项目）和 `~/.pi/agent/permissions.json`（全局回退）中的 `Tool(pattern)` 规则，提供 `list`、`check`、`grant`、`revoke`。`deny` 优先；存在允许列表时未匹配的调用会被拒绝。宿主需接入 `before_tool_call` 钩子执行决策。

### rpi-permission-gate

在 `bash`、`write`、`edit` 前通过宿主 UI 请求确认，拒绝时阻止工具执行。默认关闭，用 `rpi --permission-gate` 或 `RPI_PERMISSION_GATE=1` 启用；`--bypass` 可跳过。`rpi-acp` 默认给子会话启用。

### rpi-subagents

`delegate_task` 工具创建由宿主管理的内存子会话，继承父会话的模型、资源、工作区和审批钩子；返回进度快照和结构化报告。子 Agent 不能继续委派；共享工作区，不是文件系统沙箱。

### rpi-orchestrator

提供 `subagent`（启动独立 `rpi -p` 子进程）、`plan`（会话级 DAG）和 `dispatch`（按依赖波次执行）。节点可声明 `expectFile` 或 `verify` 作为验收证据。与 `rpi-plan-mode` 的只读设计审批流程不同。

### rpi-workflow

版本化项目工作流：`create`、`update`、`list`、`get`、`check`、`run`、`status`。定义保存在项目 `.rpi/workflows/`，支持输入引用与上一步输出引用、检查点与中断恢复；最长 32 步，定义/输入/参数 64 KiB，默认 30 秒、最多 120 秒。

### rpi-background-tasks

`background` 启动后台命令并立即返回任务 ID；`jobs` 以 `list` / `tail` / `kill` 管理。任务归创建它的会话所有，fork 出的会话不能访问或停止原任务。终端命令 `/jobs` 打开任务检查器。

### rpi-codemode

在 QuickJS 中执行受限 JavaScript 异步函数体，通过 `tools.<name>(args)` 调用当前调用中可用的原生工具；`list` 动作列出可用工具。要求宿主支持 ToolProgram v1 及六项能力，旧宿主会直接失败。

### rpi-codegraph

需要本机安装上游 CLI：`npm install -g @colbymchenry/codegraph`。每次调用会先初始化/同步索引，再通过 `codegraph_*` 八个工具查询符号、节点、调用者、被调用者、影响范围、探索、文件树和状态。自动索引会写项目文件。

### rpi-lens

`code_lens` 运行白名单检查：`diff`、`cargo`、`fmt`、`clippy`，可指定 `cwd` 和 1–120 秒超时。不运行测试、不修改代码、不自动格式化。

### rpi-edit-diagnostics

提供同名 `edit` 工具，覆盖内置实现。要求 `oldText` 原样存在或仅经过上游 Pi 的规范化匹配；失败时不猜测位置，而是报告最近的真实文本、差异和行号。支持多个编辑、`replaceAll`、LF/CRLF 保持，成功写入时对规范化匹配添加提示、对括号平衡变化添加警告。

### rpi-websearch

`websearch` 工具：`web` 来源使用 DuckDuckGo Instant Answer 和 Wikipedia 补充；`github` 来源使用 GitHub 公共 REST 搜索；`all` 合并并按 URL 去重。`limit` 1–20，默认 5。无需 API Key，有速率限制。

### rpi-webfetch

`webfetch` 工具：抓取公开 HTTP(S) 页面，20 秒超时、最多 5 次重定向、响应体上限 1 MiB、`maxChars` 256–50000。拒绝私有/本地地址，不执行 JavaScript、不提供 PDF 提取或分页续读。

### rpi-mcp-adapter

消费 MCP 服务器：`mcp_list`、`mcp_call`、`mcp_forget`、`mcp_resource`、`mcp_request`。支持 stdio 与 Streamable HTTP 长连接，配置文件按 `mcp.json` 约定查找，可为服务器设置 `timeout`、`startupTimeout` 和 `toolPolicy` 读写白名单/拒绝规则。

### rpi-mcp-server

把 rpi 发布为 MCP 服务器：推荐 `rpi-mcp-bridge` 可执行文件（stdio 或 `--http` Streamable HTTP），也可使用 `rpi --mcp`。提供 `rpi_prompt`、`rpi_state`、`rpi_available_models`、`rpi_thinking_levels`、`rpi_set_model`、`rpi_set_thinking_level`、`rpi_compact`、`rpi_abort` 工具和会话资源。

### rpi-im-message

通过飞书/Lark 或企业微信官方机器人长连接收发消息。提供 `im_message_server` 工具（`start`、`status`、`list`、`receive`、`send`、`stop`），支持文本、Markdown、交互卡片与自动回复；可用 `rpi --im-message-server` 无头运行。配置位于 `RPI_IM_CONFIG`、项目 `.rpi/im.json` 或 `~/.rpi/agent/im.json`。

### rpi-provider

一个扩展注册八个推理供应商和 OpenAI Responses 的浏览器登录：`github-copilot`、`deepseek`、`openrouter`、`opencode-go`、`llama-cpp`、`proxy`、`antigravity`、`openai-codex`。使用 `/providers` 查看 ID、维护者与协议；在 WorkrPi 的模型设置中也可直接安装。

### rpi-voice

语音输入与语音回复：默认嵌入式 SenseVoice 离线识别（约 240 MB，首次使用时下载），也支持 OpenAI 兼容 STT；TTS 使用 Edge TTS。命令包括 `/voice`、`/voice auto`、`/voice ptt`、`/voice on|off`、`/voice model` 等，以及宠物模式 `/pet`。

### rpi-office

通过 pi-for-office 任务窗格桥接（回环 WebSocket，默认端口 38617）读写打开的 Excel、Word、PowerPoint 文档。运行 `/office connect` 启动桥接，在任务窗格设置连接端口；注册 32 个操作和 `office_list_documents`。需单独安装或旁加载 pi-for-office 加载项。

### rpi-langfuse

把会话、模型、工具、轮次和压缩事件以 OTLP/HTTP JSON 上报 Langfuse。配置 `LANGFUSE_PUBLIC_KEY`、`LANGFUSE_SECRET_KEY`、`LANGFUSE_BASE_URL`，或使用 `.rpi/langfuse.json` / `~/.rpi/agent/langfuse.json`。提供 `langfuse_score`、`langfuse_prompt`、`langfuse_trace` 工具。

### rpi-node

节点相关能力：`rpi --node=discovery` 通过 stdio 报告节点就绪；`rpi --node=browse` 浏览局域网节点；`rpi --node=connect` 连接指定目标并建立本地回环 SOCKS5 代理；`rpi --node=service` 监督本地服务可执行文件。WorkrPi 使用它托管本机协同。

### rpi-mess

自托管群聊。`rpi-mess serve` 运行回环 HTTP 监听和 SQLite 房间历史，`rpi-mess agent` 作为 Agent 成员回复或执行任务；插件提供 `/mess` 命令、`mess_read`、`mess_send` 工具和侧栏房间视图。状态目录默认 `~/.rpi/mess`。

### rpi-a2a

通过 A2A 1.0 JSON-RPC 提供文本任务，使用隔离的临时工作区和精确资源选择启动原生 Agent。需要 `RPI_A2A_TOKEN`、`RPI_A2A_PROVIDER`、`RPI_A2A_MODEL`；默认监听 `127.0.0.1:17841`，最多 4 个并发工作者，每个任务 90 秒运行超时，保留 256 条任务记录。

### Source-only 扩展 {#source-only-扩展}

以下包不在 crates.io 与目录安装列表中，需要从源码构建或本地加载：

| 包 | 说明 |
| --- | --- |
| `rpi-intercom` | 在独立 Git worktree 中编辑、检查、合并多个工作者的改动，恢复工作者并连接 Mess 同伴 |
| `rpi-host` | 显式配置共享 Host 的 `host` 工具：查询、提交/回执与受保护的生命周期控制；不提供子进程回退 |
| `rpi-extcore`、`rpi-httpcore`、`rpi-mcp-core`、`rpi-node-core`、`rpi-node-discovery`、`rpi-mess-client`、`rpi-a2a-core`、`rpi-stdio`、`rpi-tts` | 共享库或内部支撑 crate，由其他扩展使用 |

## 从 WorkrPi 安装

在 WorkrPi 中打开「设置 → 集成 → 资源目录 → 发现资源」，选择扩展，核对来源与范围后安装。纯界面插件则位于「发现资源 → 插件」。详见 [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)。
