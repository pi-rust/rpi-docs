# 术语与标记说明

本页解释文档中反复出现的名称、缩写、状态词与标记，方便第一次接触 rpi 生态的读者查阅。

## 核心概念

| 术语 | 含义 |
| --- | --- |
| **rpi** | 用 Rust 编写的 coding-agent 运行时与终端程序（项目 `pi-rust`），既可作为 CLI，也可作为 SDK 嵌入，或通过 `cdylib` 扩展。 |
| **WorkrPi** | rpi 的桌面工作台和移动客户端（项目 `rpi-work`），通过节点连接 rpi 执行 Agent 任务。 |
| **宿主（Host）** | 加载扩展并执行 Agent 循环的 `rpi` 进程，或运行工作区的 WorkrPi 节点进程。 |
| **节点（Node）** | 保存项目、会话、历史与运行任务的 WorkrPi 数据所有者；桌面本机、`rpi-work serve` 无头模式和远程电脑都是节点。 |
| **会话（Session）** | 一次持续对话及其工具调用、思考、用量与结算记录；rpi 默认以 JSONL 保存。 |
| **工作区（Workspace）** | 启动会话时的当前目录或项目文件夹；Agent 的工具默认在此目录内工作。 |
| **资源（Resource）** | rpi 可安装和管理的内容总称：扩展、Agent Package、技能、提示词模板与主题。 |
| **扩展（Extension）** | 通过 `rpi-plugin-sdk` 构建的 Rust `cdylib` 动态库，为宿主增加工具、命令、事件处理、Provider、资源或服务入口。 |
| **Agent Package** | 把常驻指令、技能、提示词命令和可选扩展打包发布的完整 Agent（`rpi-package.json` + ZIP）。 |
| **技能（Skill）** | 包含 `SKILL.md` 与可选参考资料的说明型能力，可由模型自动发现或通过 `/skill:名称` 显式调用。 |
| **桌面插件（Plugin）** | WorkrPi 的 TAR 归档扩展（`plugin.json`），可组合桌面界面贡献及随包 Package、技能、扩展现。 |
| **主包（main package）** | 会话资源配置中选定的核心 Agent Package；再叠加技能、扩展与工具策略。 |
| **精确资源模式（exact resource config）** | 通过 `--resource-config` 等显式声明主包、指令与工具白名单的启动方式，不回退其他资源。 |
| **官方 / 社区** | 官方仓库列入目录可信名单并显示官方标记；社区仓库提交后进入审核队列。 |

## 协议与接口

| 术语 | 含义 |
| --- | --- |
| **ABI** | 应用二进制接口：宿主与扩展动态库之间稳定的调用约定，由 `rpi-plugin-sdk` 定义与检查。 |
| **cdylib** | Rust 生成的 C 风格动态库（macOS `.dylib`、Linux `.so`、Windows `.dll`），rpi 扩展的载体。 |
| **SDK** | 软件开发工具包；rpi SDK 包括 `rpi-agent`、`rpi-ai`、`rpi-tools`、`rpi-harness` 等 crate。 |
| **CLI / TUI / GUI** | 命令行界面 / 终端用户界面 / 图形用户界面；rpi 提供 `rpi`（默认 TUI）、`rpi --console` 与 WorkrPi（GUI）。 |
| **RPC** | 远程过程调用；rpi 的 `--mode rpc` 使用每行一个 JSON 对象的 JSONL 协议，`rpi-server` 在其上加 JSON-RPC 2.0 传输。 |
| **JSONL** | 每行一个 JSON 对象的文本格式，用于会话记录、事件流与 RPC 输入输出。 |
| **JSON-RPC 2.0** | 基于 JSON 的远程调用协议，rpi-server（TCP/WS/WSS）、MCP 与 A2A 均使用其请求/响应/通知结构。 |
| **SSE** | Server-Sent Events，服务器向浏览器单向推送事件流；rpi-web 与 rpi-http 用于实时回复与通知。 |
| **WebSocket / WSS** | 全双工长连接 / 基于 TLS 加密的 WebSocket；用于 WorkrPi 实时同步、rpi-server 与部分 MCP/A2A 场景。 |
| **TLS / HTTPS** | 传输层加密 / 基于 TLS 的 HTTP；公网部署、扫码授权、严格安全模式使用证书与指纹校验。 |
| **OAuth** | 第三方授权登录流程；`rpi-provider` 与 WorkrPi 订阅登录用它获取或交换令牌。 |
| **MCP** | Model Context Protocol：模型/Agent 与外部工具、资源服务器交互的协议；`rpi-mcp-adapter` 消费 MCP，`rpi-mcp-server` 发布 MCP。 |
| **ACP** | Agent Client Protocol：编辑器/客户端与 Agent 交互的协议；`rpi-acp` 让 rpi 作为 ACP Agent 运行在 Zed、Open WebUI Computer 等客户端。 |
| **A2A** | Agent-to-Agent 协议 1.0；`rpi-a2a` 通过 A2A JSON-RPC 提供文本任务。 |
| **API** | 应用程序编程接口；rpi-http 提供 `/api/v1` HTTP/SSE 接口，官网目录提供 `/api/packages`。 |
| **stdio** | 标准输入输出；扩展、MCP 客户端/服务端与 ACP 常用 stdio 传输数据。 |

## 模型、用量与语音

| 术语 | 含义 |
| --- | --- |
| **Provider / 供应商** | 模型服务提供商或兼容网关，例如 Anthropic、OpenAI-compatible、DeepSeek、OpenRouter。 |
| **Token** | 模型计费与上下文计量单位；输入、输出、缓存读取与缓存写入分别统计。 |
| **上下文窗口** | 模型单次请求可容纳的最大 Token 数；接近上限时触发上下文压缩。 |
| **上下文压缩（compaction）** | 把较早对话摘要化并保留最近消息原文，以继续会话；原始历史仍保存在会话树中。 |
| **思考等级（thinking level）** | 模型推理投入档位，标准档位为 `off`、`minimal`、`low`、`medium`、`high`、`xhigh`、`max`，也可为模型声明的原生档位。 |
| **TPM** | Tokens Per Minute，最近 60 秒完成请求的 Token 总和（`rpi-run-stats` 显示）。 |
| **TTFT** | Time To First Token，从请求发出到首个非空输出增量的时间。 |
| **tok/s** | 输出 Token 速度：最近一次响应输出 Token ÷ 总请求时间。 |
| **STT / TTS / PTT** | 语音转文本 / 文本转语音 / Push-To-Talk（按住说话）。 |
| **SenseVoice** | 离线多语言语音识别模型，`rpi-voice` 默认使用（首次约 240 MB 下载）。 |
| **Compact deltas / Snapshot** | `--mode rpc` 的消息更新模式：前者只发送增量，后者携带累计快照；旧客户端按 `snapshot` 理解。 |

## 工作流与任务

| 术语 | 含义 |
| --- | --- |
| **Plan mode / 只读规划** | 只允许调查与提交计划、不修改代码的规划模式（`rpi-plan-mode`）。 |
| **Goal 模式** | 给会话分支设置持久目标并在结算后自动继续推进（`rpi-goal`）。 |
| **子 Agent** | 由父 Agent 委派、有独立回合与预算的代理；`rpi-subagents` 使用宿主内存子会话，`rpi-orchestrator` 使用 `rpi -p` 子进程。 |
| **DAG** | 有向无环图；`rpi-orchestrator` 的 `plan` 用 DAG 表达任务依赖，再按就绪波次 `dispatch`。 |
| **工作流（Workflow）** | `rpi-workflow` 的版本化多步骤定义，保存在 `.rpi/workflows/`，按顺序调用普通工具。 |
| **检查点（Checkpoint）** | 工作流/目标/队列持久化的进度记录；`outcome_unconfirmed` 表示步骤可能已有副作用，需要用户核对。 |
| **Worktree** | Git 工作树；多个工作者可各自检出独立工作树以避免相互影响（`rpi-intercom`）。 |
| **Sidecar** | 宿主为子会话保存状态或进程的旁路文件/组件，例如 ACP 会话绑定文件与 WorkrPi 的 `rpi-node` 服务。 |
| **Hook / 钩子** | 宿主在工具调用前等生命周期点触发的事件处理；`rpi-permissions` 依赖 `before_tool_call` 钩子执行策略。 |
| **Veto** | 事件处理器返回 `EVENT_HANDLER_ABORT` 阻止当前操作；`rpi-permission-gate` 用它拦截被拒绝的工具。 |

## 目录、发布与统计

| 术语 | 含义 |
| --- | --- |
| **扩展目录** | 官网 `/packages` 对应的目录记录；公开 API 只返回已上架条目。 |
| **topic** | GitHub 仓库主题标签，用于目录发现（`rpi-extension`、`rpi-package`、`rpi-skills`、`rpi-plugins`）。 |
| **manifest / 清单** | 描述版本、平台、文件路径与哈希的 JSON 文件，如 `rpi-extension.json`、`release.json`、`rpi-package.json`、`plugin.json`。 |
| **预编译（prebuilt）** | 发布者为各目标平台提前构建好的动态库归档，安装器校验后直接安装。 |
| **Source-only / `build: source`** | 只发布源码，由安装器检出提交并用 `rpi install --path .` 构建。 |
| **目标三元组（target triple）** | Rust 平台标识，如 `aarch64-apple-darwin`、`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`。 |
| **musl / GNU** | Linux 的两种 C 运行库 ABI；宿主与扩展必须匹配，GNU 归档不能替代 musl。 |
| **SHA-256** | 文件完整性哈希；清单记录 64 位小写十六进制摘要，安装与镜像同步前后校验。 |
| **CDN / RustFS** | 内容分发网络 / S3 兼容对象存储；国内镜像存放在 `assets.bigfisharc.cn` 对应标签路径下，GitHub 仍是权威来源。 |
| **目录 MCP** | 官网提供的免登录 Streamable HTTP MCP：`/api/agent/mcp`，用于查重、预检与提交审核。 |
| **预检（preview）** | 提交前由目录校验仓库元数据、Release 资产与安装信息，返回 `previewId` 与修复建议。 |
| **crates.io** | Rust 包注册表；显示扩展最新版本与下载量（累计 / 近 90 天）。 |
| **GitHub Release 下载量** | 当前版本 `<name>-v<version>` Release 中各平台归档资产的累计下载次数（文档统计时不含清单 JSON）。 |
| **PWA** | 渐进式 Web 应用；文档站与 WorkrPi Web 支持安装到主屏幕/桌面并使用 Service Worker 缓存。 |

## 状态词

| 状态 | 所在场景 | 含义 |
| --- | --- | --- |
| **已安装 / 未登录 / 可用** | WorkrPi 智能体（ACP） | 找到启动程序 / 需要先登录或配置模型 / 测试连接通过 |
| **已安装 / 未上架 / 待审核 / 已驳回 / 已下架** | 目录后台 | 包在目录中的审核状态；公开 API 只读 `published` |
| **active / waiting / paused / blocked / usage_limited / budget_limited / complete** | Goal 模式 | 推进中 / 等待外部事件 / 暂停 / 阻塞 / 配额限制 / 预算耗尽 / 完成 |
| **completed / error / cancelled / timed_out / terminated** | Code Mode 结果摘要 | 脚本执行结果状态 |
| **pending / in_progress / completed** | Todo 清单 | 待处理 / 进行中 / 已完成 |
| **outcome_unconfirmed / between_steps / failed / stopped / completed** | Workflow 检查点 | 步骤结果未确认 / 步骤间 / 失败 / 停止 / 完成 |
| **本机待发送 / 节点已排队 / 已发送 · 等待处理 / 本机 · 待核对** | WorkrPi 后续消息 | 本机暂存 / 节点排队 / 已交给节点 / 重启后需先核对 |

## 相关阅读

- [生态与收录](./index.md)
- [如何收录](./submit.md)
- [rpi 文档](/rpi/) · [扩展目录](/extensions/catalog) · [WorkrPi](/workrpi/)
