---
layout: home
hero:
  name: rpi 文档
  text: 让 Agent 真正进入工作流
  tagline: 库优先的 Rust Agent 运行时：核心库、扩展、技能、提示词、Package、插件与完整 Agent。
  actions:
    - theme: brand
      text: 阅读 rpi
      link: /rpi/
    - theme: alt
      text: 从 WorkrPi 开始
      link: /workrpi/
    - theme: alt
      text: 如何收录
      link: /ecosystem/submit
features:
  - icon: ⌨️
    title: rpi
    details: 库优先的 Rust Agent 内核：终端界面、会话、模型配置、资源、远程模式、SDK 与排错。
    link: /rpi/
    linkText: 打开 rpi 文档
  - icon: 🧩
    title: 扩展
    details: 35 个可安装扩展：终端界面、服务入口、工作流、代码工具、模型与平台集成，每个都有详细介绍、源码与下载量。
    link: /extensions/
    linkText: 浏览扩展目录
  - icon: 📦
    title: Agent Packages
    details: 完整 Agent 包：rpi-help、rpi-devflow、blogs，以及商业产品博客写作助手。
    link: /packages/
    linkText: 查看 Packages
  - icon: 🛠️
    title: 技能
    details: 54 个官方技能：rpi、rust、writing 与 blogs 领域，支持按需发现与 /skill:名称 显式调用。
    link: /skills/
    linkText: 查看技能
  - icon: 🖥️
    title: WorkrPi
    details: 桌面工作台、移动端、内嵌浏览器、模型供应商、工作协同、无头节点与 CLI。
    link: /workrpi/
    linkText: 打开 WorkrPi 文档
  - icon: 🔌
    title: 桌面插件
    details: 20 个 WorkrPi 桌面插件：项目测试、Git 审查、Token 用量、Agent Flow、浏览器等。
    link: /plugins/
    linkText: 查看插件
  - icon: 🌐
    title: 生态与收录
    details: 官网与扩展市场，以及如何把扩展、技能包、插件或集合包提交到官网目录。
    link: /ecosystem/submit
    linkText: 了解如何收录
---

## 库优先（Library-first）：核心是什么？

**核心不是 CLI，而是一组可嵌入的 Rust 库。** `rpi-ai`、`rpi-agent`、`rpi-tools`、`rpi-harness` 与 `rpi-plugin-sdk` 构成 Agent 内核；`rpi` CLI、`rpi-tui`、`rpi-web`、RPC/HTTP 服务、ACP/MCP 适配器和 WorkrPi 桌面/移动端都是围绕这套内核的宿主外壳。

| 库优先带来的优势 | 说明 |
| --- | --- |
| **可嵌入** | 在自己的 Rust 程序里用 `AgentBuilder` 组装 Agent，无需启动 CLI，也不绑定某个界面。 |
| **一次编写，多处运行** | 同一个扩展、技能、Package 在终端、浏览器、WorkrPi、ACP 客户端、MCP 服务、机器人和远程 RPC 中复用。 |
| **扩展不靠 fork** | 稳定插件 ABI 加纯数据的技能/Package，升级核心无需重写扩展，能力可按需装入。 |
| **每一层都可替换** | 模型 Provider、执行环境、TUI/Web/桌面宿主、会话存储与部署方式均可独立选择。 |
| **可离线验证** | 内置 faux provider 与内存执行环境，无 API Key、无网络也能确定性测试 Agent 循环与工具调用。 |
| **组合式交付** | 从核心库出发，按「扩展 / 技能 / 提示词 → Package → 插件 → 完整 Agent」逐层组装，不写代码也能交付产品。 |

## 从积木到完整 Agent

```text
核心库（Library-first）
  rpi-ai · rpi-agent · rpi-tools · rpi-harness · rpi-plugin-sdk
        │
        ├─ 扩展 Extensions（工具 / Provider / 命令 / 服务）
        ├─ 技能 Skills（SKILL.md + references）
        └─ 提示词 Prompts（常驻指令 / 命令模板）
                 │  技能 + 扩展 + 提示词 组合
                 ▼
          Agent Package（可分发内核）
                 │  + 桌面 UI（面板 / 入口 / 权限）
                 ▼
          WorkrPi 桌面插件（TAR）
                 │
                 ▼
   所有加在一起 = 完整 Agent（终端 / 桌面 / 移动 / Web / IDE / 服务）
```

| 组合 | 由什么组成 | 产物与入口 |
| --- | --- | --- |
| **核心** | Rust 库 | [SDK 集成](/rpi/sdk)：作为依赖嵌入，或由 CLI/WorkrPi 加载 |
| **扩展** | Rust `cdylib`，增加工具、Provider、命令、事件或服务 | `rpi install <名称>`，见 [扩展目录](/extensions/catalog) |
| **技能** | `SKILL.md` + 参考资料/脚本 | `rpi skills install`，见 [技能目录](/skills/catalog) |
| **提示词** | 常驻指令（`SYSTEM.md`/`AGENTS.md`）、prompt commands | 项目 `.rpi/` 或随 Package 分发，见 [资源管理](/rpi/resources) |
| **Agent Package** | **技能 + 扩展 + 提示词（+ 常驻指令）** | ZIP + `rpi-package.json`；`rpi package install` 或在 WorkrPi 选择主包，见 [Packages](/packages/) |
| **WorkrPi 桌面插件** | **Package + UI**（面板、入口、命令模板、面板权限） | TAR + `plugin.json`；WorkrPi 导入 TAR 或 `rpi-work install`，见 [桌面插件](/plugins/) |
| **完整 Agent** | **所有加在一起**：核心库 + 模型 + 工具 + 技能 + 扩展 + 提示词 + Package + 插件 + UI + 会话/协同 | WorkrPi 桌面/移动、`rpi` CLI、Web、IDE、MCP/A2A 服务、聊天机器人 |

**一句话理解**：核心库是引擎，扩展/技能/提示词是积木，**Package 是可分发内核，插件是桌面产品化，全部组合起来就是完整 Agent**。

## rpi 是什么

**rpi** 是一个用 Rust 编写的 coding-agent 运行时，也是一个开箱即用的终端编程 Agent。它把模型供应商适配、可中断恢复的 Agent 循环、工具执行、会话持久化、上下文压缩、终端界面和稳定的插件 ABI 拆成可以独立使用的 Rust 层。

- **终端里直接用**：在项目目录运行 `rpi`，让它读代码、改文件、执行命令、规划任务、安装扩展。
- **嵌入自己的程序**：依赖 `rpi-agent`、`rpi-ai`、`rpi-tools`，在自己的 Rust 应用里构建 Agent。
- **写作原生扩展**：用 `rpi-plugin-sdk` 编译 `cdylib`，为所有会话增加工具、命令、Provider 或服务入口。
- **组合成完整 Agent**：把指令、技能、命令与扩展打包为 Agent Package，或在 WorkrPi 桌面中日常使用。
- **接入现有工具链**：MCP 客户端/服务端、ACP（Zed、Open WebUI）、HTTP/SSE API、RPC 服务、飞书/企业微信机器人、A2A、Langfuse 等。

[GitHub 仓库](https://github.com/bigfish1913/pi-rust) · [官网与扩展目录](https://rpi.bigfisharc.cn/) · [WorkrPi 仓库](https://github.com/pi-rust/rpi-work)

## 为什么选择 rpi

| 特点 | 说明 |
| --- | --- |
| **库优先** | 核心是可嵌入的 Rust 库，CLI/TUI/Web/WorkrPi 只是可替换宿主；从 SDK 到扩展再到完整 Agent 逐层组合。 |
| **Rust 原生** | 单一二进制、启动开销低、内存安全；核心运行时既是 CLI 也是可嵌入的库。 |
| **会话可恢复** | 会话以 JSONL 持久化，运行中途崩溃后从最后一个已提交帧恢复，而不是重放整轮；支持继续、恢复、分叉与导出 HTML。 |
| **可靠 Agent 循环** | 工具调用有明确生命周期（执行、轮询、取消、销毁），运行支持结算、重试、上下文压缩与 token 预算。 |
| **稳定插件 ABI** | `rpi-plugin-sdk` 以 C ABI 暴露工具、事件、Provider、资源发现、命令与 UI 组件，官方已发布 35 个扩展。 |
| **多模型与多协议** | Anthropic、OpenAI-compatible、DeepSeek、OpenRouter、GitHub Copilot、OpenAI Codex、本地 llama.cpp 等；支持自定义网关、OAuth 登录与模型定价。 |
| **不只属于终端** | 同一运行时可通过 TUI、浏览器工作区、WorkrPi 桌面/移动端、ACP、MCP、HTTP 和 RPC 使用。 |
| **开源与可扩展** | MIT 许可；技能库、Agent Package、桌面插件、扩展目录与官网提交流程全部开放。 |

## 核心能力一览

| 能力 | 说明 | 文档 |
| --- | --- | --- |
| 终端界面 | `rpi-tui` 提供编辑器、补全、会话选择、分叉、队列、草稿恢复与扩展 UI；`rpi --console` 提供逐行对话 | [rpi-tui](/extensions/packages/rpi-tui) · [终端指南](/rpi/guide) |
| 会话与上下文 | JSONL 会话、恢复/分叉/导出、上下文压缩、AGENTS.md/CLAUDE.md/SYSTEM.md 提示词文件 | [配置与模型](/rpi/configuration) |
| 模型与供应商 | `models.json`、`auth.json`、环境变量凭据优先级、自定义网关、模型价格与 `compat` 兼容参数 | [模型配置](/rpi/configuration#模型和凭据) |
| 内置工具 | `read`、`bash`、`edit`、`write`、`docs`，Windows 额外提供 `powershell`；可限制或禁用工具集 | [内置工具](/rpi/guide#内置工具) |
| 资源管理 | 扩展、Agent Package、技能、提示词、主题；项目级优先于全局；安装/导入/更新/恢复快照 | [资源管理](/rpi/resources) |
| 远程与集成 | `--server` / `--connect` 远程 TUI、TCP/WS/WSS RPC、HTTP/SSE、MCP、ACP、A2A | [远程模式](/rpi/remote) · [扩展](/extensions/) |
| 扩展开发 | `rpi dev` 热重载、`rpi dev-local` 隔离调试、`rpi package link` 项目链接、`rpi install --build` | [扩展编写](/extensions/authoring) |
| SDK | `AgentBuilder`、Provider、工具、`rpi-harness` 会话与压缩、离线 faux provider 示例 | [SDK 集成](/rpi/sdk) |
| 桌面与移动 | WorkrPi 桌面工作台、Android / iOS 客户端、节点共享、内嵌浏览器、桌面插件 | [WorkrPi](/workrpi/) |
| 生态与发布 | 官网扩展目录、审核后台、Agent Package 镜像、技能发布流水线、桌面插件 Release | [生态与收录](/ecosystem/) |

## 三种使用方式

| 目标 | 依赖 | 入口 |
| --- | --- | --- |
| 直接使用终端 Agent | 安装 `rpi-cli`（npm、预编译脚本、Cargo、Homebrew、Scoop） | `rpi` |
| 在自己的进程中嵌入 Agent | `rpi-agent` + `rpi-ai` + `rpi-tools`（+ `rpi-harness`） | `AgentBuilder` / 事件订阅 |
| 编写跨会话复用的扩展 | `rpi-plugin-sdk` | `cdylib` + `rpi install` / `rpi dev` |

三者共享同一套实现：先在嵌入的 Agent 中调试工具，再把同一份代码打包成 `cdylib` 供全局 `rpi` 加载。

## 快速开始

```sh
# 1. 安装 rpi（任选其一）
curl -fsSL https://raw.githubusercontent.com/bigfish1913/pi-rust/main/scripts/install.sh | sh
cargo install rpi-cli
npm install -g --foreground-scripts @bigfishnpm/rpi

# 2. 安装推荐终端界面（可选但推荐）
rpi install rpi-tui

# 3. 配置模型（或使用 rpi auth login）
export ANTHROPIC_API_KEY='your-api-key'
# 或 OPENAI_API_KEY='your-api-key'，或参考「配置与模型」使用自定义网关

# 4. 在项目目录开始会话
rpi
rpi -p "总结这个项目的目录结构"
rpi --mode json -p "列出项目的风险"
```

更完整的安装方式、自定义 Provider、Windows 安装与首次运行说明见 [安装与第一次运行](/rpi/getting-started) 和 [安装 WorkrPi](/workrpi/getting-started)。

## 架构分层

rpi 采用分层 crate 架构，依赖方向单一，核心库保持轻盈：

| 层 | Crate | 职责 |
| --- | --- | --- |
| 遥测 | `rpi-telemetry` | 追踪与诊断基础 |
| 模型接入 | `rpi-ai` | Provider 抽象、模型定义、消息与流式事件 |
| Agent 循环 | `rpi-agent` | Agent、工具调用、事件、取消与结算 |
| 工具与执行 | `rpi-tools` | `read`/`write`/`edit`/`bash` 与 `ExecutionEnv` 隔离 |
| 运行时编排 | `rpi-harness` | 会话、压缩、技能、上下文文件与资源管理 |
| 插件边界 | `rpi-plugin-sdk` / `rpi-extensions` | 稳定 ABI 与动态库加载 |
| 终端界面 | `rpi-tui` | 终端前端（也可替换为内置界面或控制台） |
| 入口 | `rpi-cli` | `rpi` 命令、模式分发与远程支持 |

在此之上，生态项目分别负责：

| 项目 | 作用 |
| --- | --- |
| `rpi-extension` | 官方 Rust 扩展包（35 个可安装扩展）及预编译分发 |
| `rpi-package` | 官方 Agent Package（`rpi-help`、`rpi-devflow`、`blogs`）与镜像发布 |
| `rpi-skills` | 官方技能库（4 个领域、54 个技能）与按领域 ZIP 发布 |
| `rpi-work` | WorkrPi 桌面、移动端、节点服务与 `rpi-work` CLI |
| `rpi-plugins` | WorkrPi 桌面插件源码、构建与发布 |
| `rpi-portal` | 官网与扩展市场、审核后台、目录 MCP |
| `rpi-agents` | 商业 Agent 产品（博客写作助手） |
| `rpi-docs` | 本资料站（VitePress），部署到 NAS RustFS |

## 扩展生态

官方扩展目录收录 35 个可安装扩展，覆盖 4 个分类。截止 2026-12-20 的统计快照：crates.io 累计下载 12,857 次、近 90 天下载 12,066 次、当前版本 GitHub Release 平台归档下载 1,356 次。下载量最高的扩展包括 `rpi-tui`、`rpi-web`、`rpi-http`、`rpi-acp`、`rpi-todo`、`rpi-node`、`rpi-subagents` 与 `rpi-voice`。

- **每个扩展都有详细介绍页**：功能、工具与参数、安装配置、使用示例、限制与安全、源码地址、crates.io 与 GitHub 下载量、支持平台，见 [扩展目录](/extensions/catalog)。
- **一键安装**：`rpi install <名称>` 从 crates.io 解析版本并通过 GitHub Release 校验安装预编译库。
- **可组合**：扩展可以随 Agent Package 或 WorkrPi 桌面插件一起分发。
- **可收录**：第三方扩展可提交到官网目录，流程见 [如何收录](/ecosystem/submit)。

## WorkrPi 桌面与移动端

WorkrPi 把 rpi 带进图形工作台：

- **桌面工作台**：项目与会话管理、模型与思考等级、多智能体（Claude / Codex / OpenCode / Pi，经 ACP）、文件与 Git 差异、内嵌浏览器与多账号容器、资源与插件中心。
- **工作协同**：局域网发现、一次性扫码授权、共享密码、两步验证、严格安全模式、跨网配对与自动重连、设备隔离。
- **移动端**：Android / iOS 扫码或密码连接节点，离线缓存、断线恢复、后续消息队列、Goal 栏、平板多窗格。
- **节点与 CLI**：`rpi-work serve` 无头节点、`rpi-work` CLI 脚本化控制、插件管理命令。
- **桌面插件**：20 个可选面板与工具，覆盖项目测试、Git 审查、提示词、文件对比、数据库、Docker、SSH、浏览器、Agent Flow、Token 用量等。

从 [WorkrPi 概览](/workrpi/) 或 [安装与第一条对话](/workrpi/getting-started) 开始。

## 按项目查阅

| 项目 | 适合谁 | 入口 |
| --- | --- | --- |
| rpi | 终端用户、Rust SDK 开发者、扩展作者 | [概览](/rpi/) · [安装](/rpi/getting-started) · [终端指南](/rpi/guide) · [配置与模型](/rpi/configuration) · [资源管理](/rpi/resources) |
| 扩展 | 想给 rpi 增加工具或服务的用户与作者 | [概览](/extensions/) · [目录](/extensions/catalog) · [编写指南](/extensions/authoring) · [发布](/extensions/publishing) |
| Agent Packages | 想直接使用完整 Agent 或打包自己的 Agent | [概览](/packages/) · [rpi-devflow](/packages/rpi-devflow) · [rpi-help](/packages/rpi-help) · [blog-writer](/packages/blog-writer) · [打包发布](/packages/authoring) |
| 技能 | 想复用或编写技能的用户与作者 | [概览与安装](/skills/) · [技能目录](/skills/catalog) · [编写与发布](/skills/authoring) |
| WorkrPi | 桌面与移动端用户、协作与部署管理员 | [概览](/workrpi/) · [安装与第一条对话](/workrpi/getting-started) · [桌面工作台](/workrpi/desktop/workspace) · [移动端](/workrpi/mobile) · [无头节点](/workrpi/headless) |
| 桌面插件 | 想扩展 WorkrPi 桌面的用户与开发者 | [概览与安装](/plugins/) · [插件目录](/plugins/catalog) · [编写与发布](/plugins/authoring) |
| 生态与收录 | 开源作者、运营与维护者 | [生态地图](/ecosystem/) · [如何收录](/ecosystem/submit) · [官网与市场](/ecosystem/portal) · [文档站维护](/ecosystem/docs-site) |

## 常用入口

- **第一次使用**：[安装 rpi](/rpi/getting-started) · [安装 WorkrPi](/workrpi/getting-started)
- **常用扩展**：[rpi-tui](/extensions/packages/rpi-tui) · [rpi-web](/extensions/packages/rpi-web) · [rpi-mcp-adapter](/extensions/packages/rpi-mcp-adapter) · [rpi-subagents](/extensions/packages/rpi-subagents) · [rpi-im-message](/extensions/packages/rpi-im-message)
- **安装资源**：[rpi 资源管理](/rpi/resources) · [WorkrPi 资源中心](/workrpi/desktop/resources)
- **发布与收录**：[扩展打包](/extensions/publishing) · [Package 打包](/packages/authoring) · [插件发布](/plugins/authoring) · [提交到官网目录](/ecosystem/submit)
