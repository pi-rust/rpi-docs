---
title: "rpi 运行时与终端编程智能体"
description: "rpi 是可嵌入的 Rust 编程智能体运行时。了解终端、SDK 和扩展三种使用方式，查阅核心库分工、安装方法和应用示例。"
---

# rpi

**rpi** 是一个用 Rust 编写的 coding-agent 运行时，也是一个开箱即用的终端编程 Agent。它把模型供应商适配、可中断恢复的 Agent 循环、工具执行、会话持久化、上下文压缩、终端界面和稳定的插件 ABI 拆成可独立替换的 Rust 层——既可以作为 CLI 直接使用，也可以嵌入自己的应用，或用 `cdylib` 扩展它。

[GitHub 仓库](https://github.com/bigfish1913/pi-rust) · [官网](https://rpi.bigfisharc.cn/) · [扩展目录](/extensions/catalog) · [Agent Packages](/packages/)

## 为什么是 rpi

| 特点 | 说明 |
| --- | --- |
| **Rust 原生，单一二进制** | 下载独立二进制即可运行，无 Node/运行时依赖；启动与工具循环开销低。 |
| **会话可恢复** | 会话以 JSONL 持久化，运行中途崩溃后从最后一个已提交帧恢复，而不是重放整轮。 |
| **[完整的 Agent 循环](/rpi/lifecycle)** | 流式模型响应、工具执行生命周期、取消与结算、重试、上下文压缩、Token 预算与错误处理。 |
| **稳定的插件 ABI** | `rpi-plugin-sdk` 暴露工具、事件、Provider、资源发现、命令、补全与 UI 组件；官方已发布 35 个扩展。 |
| **多供应商与多协议** | Anthropic、OpenAI-compatible、DeepSeek、OpenRouter、GitHub Copilot、OpenAI Codex、llama.cpp 等；通过扩展接入 MCP、ACP、远程 RPC、HTTP/SSE、A2A。 |
| **可嵌入的 SDK** | `rpi-agent`、`rpi-ai`、`rpi-tools`、`rpi-harness` 可单独依赖；内置 faux provider 支持无网络确定性测试。 |
| **开放生态** | 扩展目录、Agent Packages、技能库、WorkrPi 桌面/移动端、桌面插件与官网收录流程。 |

## 三种使用方式

| 目标 | 依赖 | 入口 |
| --- | --- | --- |
| 直接使用终端 Agent | 无（安装 `rpi`） | `rpi` |
| 在自己的进程中嵌入 Agent | `rpi-agent` + `rpi-ai` | `AgentBuilder` + 事件订阅 |
| 编写跨会话复用的扩展 | `rpi-plugin-sdk` | `cdylib` + `rpi install` / `rpi dev` |

三者共享同一套实现：先在嵌入的 Agent 中调试工具，再把同一份代码打包成 `cdylib` 供全局 `rpi` 加载。

## 核心功能

### 终端交互

- **推荐前端 `rpi-tui`**：编辑器、补全、会话选择与恢复、分叉、消息队列、草稿恢复、对话搜索、外部编辑器、扩展 UI。
- **模式丰富**：`rpi`（默认 TUI）、`rpi --console`（逐行对话）、`rpi -p`（单次）、`rpi --mode json`（事件流）、`rpi --mode rpc`（程序驱动）、`rpi --mini`（不保存会话）。
- **启动资源清单**：`/context` 查看实际加载的系统提示词、项目指令、技能与资源；`/reload` 重新加载；`/hotkeys` 查看快捷键。
- **数学公式与历史**：LaTeX 渲染为可读 Unicode 文本；`/history older|newer|latest` 翻页；`/changelog` 查看更新日志。
- 详见 [终端使用指南](/rpi/guide)。

### 模型与供应商

- 配置文件：`~/.rpi/agent/models.json`（Provider 与模型）、`auth.json`（登录凭据）、`settings.json`（全局设置）；项目 `.rpi/` 可覆盖。
- 凭据优先级：`--api-key` → `auth.json` → `models.json` → 环境变量。
- 支持 Anthropic、OpenAI-compatible、OpenAI Responses、自定义网关、本地服务；`rpi-provider` 扩展增加 DeepSeek、OpenRouter、OpenCode Go、GitHub Copilot、Antigravity、OpenAI Codex 等。
- 模型条目支持上下文窗口、最大输出、推理能力、输入类型、`cost` 价格与阶梯定价、`compat` 兼容参数（`thinkingFormat`、`requiresReasoningContent` 等）。
- 详见 [配置与模型](/rpi/configuration)。

### 会话与上下文

- 会话默认保存在 `<cwd>/.rpi/sessions`（JSONL），支持 `--continue`、`--resume`、`--session`、`--fork`、`--name`、`--session-dir`、`--export`。
- 崩溃恢复：从最后已提交帧恢复。
- 上下文压缩：`settings.json` 的 `compaction` 配置预留量、保留尾部预算与按模型覆盖，自动或手动压缩；原始历史仍保留在会话树中。
- 提示词与上下文文件：`SYSTEM.md`、`APPEND_SYSTEM.md`、`AGENTS.md`、`CLAUDE.md`；项目优先于全局。
- 详见 [配置与模型](/rpi/configuration#上下文压缩)。

### 内置工具与权限

- 内置工具：`read`、`bash`、`edit`、`write`、`docs`；Windows 上默认还有 `powershell`。
- 全局/项目 `settings.json` 的 `defaultTools` 可设置默认工具集；命令行 `--tools`、`--exclude-tools`、`--no-tools`、`--no-builtin-tools` 可覆盖。
- 扩展可增加确认门（`rpi-permission-gate`）、持久策略（`rpi-permissions`）、后台任务、交互提问等。
- 详见 [终端使用指南](/rpi/guide#内置工具) 与 [扩展目录](/extensions/catalog)。

### 资源管理

- 资源类型：扩展（Extension）、Agent Package、技能（Skill）、提示词模板、主题。
- 位置：项目 `.rpi/` 与全局 `~/.rpi/agent/`；同名资源项目优先。
- 安装已发布的扩展、包或技能用 `rpi install`，本地快照用 `rpi import`。预编译扩展与已发布的包安装到全局。技能可指定 `--scope project`，本地导入须显式给出作用域。
- 快照与事务：`rpi package list|inspect|update|reinstall|remove|recover`，带资源租约与回滚日志。
- 精确资源模式：`--resource-config FILE`、`main_package`、指令白名单和精确工具集。
- 详见 [资源管理](/rpi/resources)。

### 扩展生态

官方目录提供 35 个可安装扩展（统计快照：crates.io 累计下载 12,857 次，2026-12-20），分为：

- **终端、界面与服务入口**：`rpi-tui`、`rpi-run-stats`、`rpi-web`、`rpi-server`、`rpi-http`、`rpi-acp`、`rpi-ui-adapter`
- **任务、规划与协作**：`rpi-plan-mode`、`rpi-goal`、`rpi-todo`、`rpi-optchat`、`rpi-btw`、`rpi-ask-user`、`rpi-permissions`、`rpi-permission-gate`、`rpi-subagents`、`rpi-orchestrator`、`rpi-workflow`、`rpi-background-tasks`
- **代码、搜索与联网**：`rpi-codemode`、`rpi-codegraph`、`rpi-lens`、`rpi-edit-diagnostics`、`rpi-websearch`、`rpi-webfetch`
- **模型、消息与平台集成**：`rpi-mcp-adapter`、`rpi-mcp-server`、`rpi-im-message`、`rpi-provider`、`rpi-voice`、`rpi-office`、`rpi-langfuse`、`rpi-node`、`rpi-mess`、`rpi-a2a`

每个扩展都有独立详情页（功能、工具/参数、安装配置、示例、限制与安全、源码、下载量），见 [扩展目录](/extensions/catalog)。编写新扩展从 [扩展编写指南](/extensions/authoring) 开始。

### 通过扩展接入远程服务与协议

| 能力 | 入口 | 文档 |
| --- | --- | --- |
| 远程终端与 TCP/WS/WSS RPC | 扩展 `rpi-server` | [远程会话指南](/extensions/guides/remote) · [rpi-server](/extensions/packages/rpi-server) |
| HTTP/SSE API | 扩展 `rpi-http`、`rpi --http`、`rpi-http-service` | [rpi-http](/extensions/packages/rpi-http) |
| 浏览器工作区 | 扩展 `rpi-web`、`rpi --webserver` | [rpi-web](/extensions/packages/rpi-web) |
| ACP 客户端 | 扩展 `rpi-acp`、`rpi --acp` | [rpi-acp](/extensions/packages/rpi-acp) |
| MCP 客户端 / 服务端 | `rpi-mcp-adapter` / `rpi-mcp-server` | [MCP 集成](/extensions/guides/integrations) |
| A2A 任务服务 | 扩展 `rpi-a2a` | [rpi-a2a](/extensions/packages/rpi-a2a) |

### SDK

<!-- #region crates -->
[rpi v1.6.0 的 11 个产品 crate](/rpi/sdk#crate-地图) 可按用途选用。详细依赖见 [SDK 直接依赖表](/rpi/sdk#dependencies)。

| 用途 | Crate | 职责 |
| --- | --- | --- |
| 模型 | `rpi-ai`、`rpi-runtime` | 前者定义消息、Provider 和流式事件，后者解析模型目录与凭据 |
| 执行 | `rpi-agent`、`rpi-tools` | Agent 循环和工具接口，内置工具及 `ExecutionEnv` |
| 会话 | `rpi-harness`、`rpi-durable` | 前者管理会话、压缩和恢复，后者负责检查点与日志存储 |
| 原生扩展 | `rpi-plugin-sdk`、`rpi-extensions` | 扩展侧 C ABI 与注册接口，宿主侧加载器与调用桥接 |
| 终端 | `rpi-tui`、`rpi-cli` | 终端组件库与 `rpi` 命令行宿主。[同名终端扩展](/extensions/packages/rpi-tui) 独立发布 |
| 遥测 | `rpi-telemetry` | 独立的 span 和事件接口，默认空操作 |
<!-- #endregion crates -->

## 安装速览

**选择一种方式安装 rpi。** Apple 芯片的 Mac 和 Linux 可用 Homebrew，Windows x64 可用 Scoop。已有 Node.js 20+ 可选 npm，已有 Rust 1.88+ 可选 Cargo。Intel Mac 可选 macOS / Linux 脚本。

<!-- @include: @/.vitepress/includes/install.md -->

Homebrew 和 Scoop 使用各自仓库的版本，其他示例固定为 rpi 1.5.0。安装后用 `rpi --version` 确认。脚本安装的 `PATH` 设置见[安装与第一次运行](/rpi/getting-started)。

## 文档地图

| 主题 | 页面 |
| --- | --- |
| 安装与首次运行 | [getting-started](/rpi/getting-started) |
| 终端使用（命令、模式、斜杠命令、工具、主题、历史） | [guide](/rpi/guide) |
| 会话、运行、回合、消息和工具事件 | [运行生命周期](/rpi/lifecycle) · [扩展生命周期与事件钩子](/extensions/lifecycle) |
| 模型、凭据、settings.json、压缩、超时、诊断 | [configuration](/rpi/configuration) |
| 资源安装、更新、本地导入、快照与精确资源 | [resources](/rpi/resources) |
| SDK 集成与 crate 地图 | [sdk](/rpi/sdk) |
| 故障排查与诊断开关 | [troubleshooting](/rpi/troubleshooting) |
| 扩展详解、编写与发布 | [扩展](/extensions/) · [编写](/extensions/authoring) · [发布](/extensions/publishing) |
| 官方 Agent Packages | [Packages](/packages/) |
| 官方技能库 | [Skills](/skills/) |
| WorkrPi 桌面与移动端 | [WorkrPi](/workrpi/) |

## 相关项目

- [WorkrPi](/workrpi/)：桌面工作台、移动客户端与节点服务，默认把 rpi 作为执行宿主。
- [扩展目录](/extensions/catalog)：35 个可安装扩展的详细介绍与下载量。
- [Agent Packages](/packages/)：`rpi-help`、`rpi-devflow`、`blogs` 与博客写作助手。
- [技能](/skills/)：4 个领域共 54 个官方技能。
- [桌面插件](/plugins/)：20 个 WorkrPi 插件。
- [生态与收录](/ecosystem/)：官网与扩展市场、提交审核流程与文档站维护。
