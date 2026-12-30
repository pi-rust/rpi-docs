---
title: "rpi 文档｜Rust 编程智能体、SDK 与 WorkrPi"
description: "从安装 rpi、配置模型和运行终端会话开始，学习使用 Rust SDK、原生扩展、技能与 Agent Package，并用 WorkrPi 在电脑和手机上接续项目。"
titleTemplate: false
layout: home
hero:
  name: '<img src="/logo.png" alt="" class="hero-logo">rpi 文档'
  text: 用 Rust 构建编程智能体
  tagline: rpi 是库优先的 Rust 编程智能体运行时。你可以直接使用终端工具，通过 SDK 嵌入应用，或用 WorkrPi 在桌面和手机间接续会话。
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
    details: 库优先的 Rust Agent 内核：终端界面、会话、模型配置、资源、SDK 与排错。
    link: /rpi/
    linkText: 打开 rpi 文档
  - icon: 🧩
    title: 扩展
    details: 35 个可安装扩展：终端界面、远程会话、服务入口、工作流、代码工具、模型与平台集成，每个都有详细介绍、源码与下载量。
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
  - icon: 🗓️
    title: 最近更新
    details: 汇总 rpi、扩展、Packages、技能、WorkrPi、桌面插件和文档的更新，按仓库查阅版本变化、兼容要求与升级提示。
    link: /updates/
    linkText: 查看更新日志
  - icon: ✍️
    title: 博客
    details: 分享 rpi 和 WorkrPi 的开发手记、使用技巧和可以动手复现的实验。
    link: /blog/
    linkText: 阅读博客
---

## 库优先（Library-first）：核心是什么？

> 本站仓库地址：[github.com/pi-rust/rpi-docs](https://github.com/pi-rust/rpi-docs)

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

下图展示一条从资源打包到桌面交付的路径。终端会话也可以直接加载原生扩展，WorkrPi 插件也可以只提供面板。

<CompositionDiagram />

| 组合 | 由什么组成 | 产物与入口 |
| --- | --- | --- |
| **核心** | Rust 库 | [SDK 集成](/rpi/sdk)：作为依赖嵌入，或由 CLI/WorkrPi 加载 |
| **扩展** | Rust `cdylib`，增加工具、Provider、命令、事件或服务 | `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7`，见 [扩展目录](/extensions/catalog) |
| **技能** | `SKILL.md` + 参考资料/脚本 | `rpi install rust-borrow-triage --kind skill --version 0.1.7 --scope project`，见 [技能目录](/skills/catalog) |
| **提示词** | 常驻指令（`SYSTEM.md`/`AGENTS.md`）、prompt commands | 项目 `.rpi/` 或随 Package 分发，见 [资源管理](/rpi/resources) |
| **Agent Package** | **技能 + 扩展 + 提示词（+ 常驻指令）** | ZIP + `rpi-package.json`；`rpi package install rpi-help --version 0.1.0` 或在 WorkrPi 选择主包，见 [Packages](/packages/) |
| **WorkrPi 桌面插件** | **桌面 UI**（入口、面板、模板），可附带或引用 Package、技能和原生扩展 | TAR + `plugin.json`；WorkrPi 导入 TAR 或 `rpi-work install review-workbench`，见 [桌面插件](/plugins/) |
| **完整 Agent** | 运行时 + 模型 + 会话，按任务选用工具、技能、扩展、提示词和界面 | WorkrPi 桌面/移动、`rpi` CLI、Web、IDE、MCP/A2A 服务、聊天机器人 |

**如何选型**：要复用一套指令、技能和工具配置，用 [Agent Package](/packages/)。要增加运行时能力或桌面交互，参看[两种扩展机制](#extension-mechanisms)。

## rpi 是什么

**rpi** 是一个用 Rust 编写的 coding-agent 运行时，也是一个开箱即用的终端编程 Agent。它把模型供应商适配、可中断恢复的 Agent 循环、工具执行、会话持久化、上下文压缩、终端界面和稳定的插件 ABI 拆成可以独立使用的 Rust 层。

- **终端里直接用**：在项目目录运行 `rpi`，让它读代码、改文件、执行命令、规划任务、安装扩展。
- **嵌入自己的程序**：依赖 `rpi-agent`、`rpi-ai`、`rpi-tools`，在自己的 Rust 应用里构建 Agent。
- **编写原生扩展**：使用 `rpi-plugin-sdk` 开发 `cdylib`，为加载它的宿主注册工具、命令、Provider 或服务入口。
- **组合成完整 Agent**：把指令、技能、命令与扩展打包为 Agent Package，或在 WorkrPi 桌面中日常使用。
- **接入现有工具链**：MCP 客户端/服务端、ACP（Zed、Open WebUI）、HTTP/SSE API、RPC 服务、飞书/企业微信机器人、A2A、Langfuse 等。

[rpi 仓库](https://github.com/bigfish1913/pi-rust) · [官网与扩展目录](https://rpi.bigfisharc.cn/) · [WorkrPi 仓库](https://github.com/pi-rust/rpi-work) · [本站仓库](https://github.com/pi-rust/rpi-docs)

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
| 远程与集成 | `rpi-server` 远程终端与 TCP/WS/WSS RPC、HTTP/SSE、MCP、ACP、A2A | [远程会话指南](/extensions/guides/remote) · [扩展](/extensions/) |
| 扩展开发 | `rpi dev` 热重载、`rpi dev-local` 隔离调试、`rpi package link` 项目链接、`rpi install rpi-todo --build` | [扩展编写](/extensions/authoring) |
| 运行生命周期 | 启动与会话、模型回合、工具审批、重试与中止、运行结果、扩展清理 | [运行生命周期](/rpi/lifecycle) · [扩展生命周期与事件钩子](/extensions/lifecycle) |
| SDK | `AgentBuilder`、Provider、工具、`rpi-harness` 会话与压缩、离线 faux provider 示例 | [SDK 集成](/rpi/sdk) |
| 桌面与移动 | WorkrPi 桌面工作台、Android / iOS 客户端、节点共享、内嵌浏览器、桌面插件 | [WorkrPi](/workrpi/) |
| 生态与发布 | 官网扩展目录、审核后台、Agent Package 镜像、技能发布流水线、桌面插件 Release | [生态与收录](/ecosystem/) |

## 三种使用方式

| 目标 | 依赖 | 入口 |
| --- | --- | --- |
| 直接使用终端 Agent | 安装 `rpi` 可执行文件 | `rpi` |
| 在自己的进程中嵌入 Agent | `rpi-agent` + `rpi-ai` + `rpi-tools`（+ `rpi-harness`） | `AgentBuilder` / 事件订阅 |
| 编写跨会话复用的扩展 | `rpi-plugin-sdk` | `cdylib` + `rpi install` / `rpi dev` |

三者共享同一套实现：先在嵌入的 Agent 中调试工具，再把同一份代码打包成 `cdylib` 供全局 `rpi` 加载。

## 快速开始

**选择一种方式安装 rpi。** Apple 芯片的 Mac 和 Linux 可用 Homebrew，Windows x64 可用 Scoop。已有 Node.js 20+ 可选 npm，已有 Rust 1.88+ 可选 Cargo。Intel Mac 可选 macOS / Linux 脚本。

<!-- @include: @/.vitepress/includes/install.md -->

Homebrew 和 Scoop 使用各自仓库的版本，其他示例固定为 rpi 1.5.0。安装后用 `rpi --version` 确认。脚本安装的 `PATH` 设置见[安装与第一次运行](/rpi/getting-started)。

可选，安装官方终端扩展。

```sh
rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4
```

运行 `rpi auth login` 登录，或通过 `ANTHROPIC_API_KEY`、`OPENAI_API_KEY` [配置模型](/rpi/configuration)。在项目目录运行 `rpi` 开始交互，单次提问可以用 `-p`。

```sh
rpi -p "总结这个项目的目录结构"
```

需要 JSON 事件流时，可用 `rpi --mode json -p "列出项目的风险"`。桌面用户可直接[安装 WorkrPi](/workrpi/getting-started)。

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
| 入口 | `rpi-cli` | `rpi` 命令、模式分发与 `--connect` 终端客户端 |

在此之上，生态项目分别负责：

| 项目 | 作用 |
| --- | --- |
| `rpi-extension` | 官方 Rust 扩展包（35 个可安装扩展）及预编译分发 |
| `rpi-package` | 官方 Agent Package（`rpi-help`、`rpi-devflow`、`blogs`）与镜像发布 |
| `rpi-skills` | 官方技能库（4 个领域、54 个技能）与按领域 ZIP 发布 |
| `rpi-work` | WorkrPi 桌面、移动端、节点服务与 `rpi-work` CLI |
| `rpi-plugins` | WorkrPi 桌面插件源码、构建与发布 |
| `rpi-docs` | 本资料站（VitePress），部署到 NAS RustFS |

## 扩展生态

官方扩展目录收录 35 个可安装扩展，覆盖 4 个分类。截止 2026-12-20 的统计快照：crates.io 累计下载 12,857 次、近 90 天下载 12,066 次、当前版本 GitHub Release 平台归档下载 1,356 次。下载量最高的扩展包括 `rpi-tui`、`rpi-web`、`rpi-http`、`rpi-acp`、`rpi-todo`、`rpi-node`、`rpi-subagents` 与 `rpi-voice`。

- **每个扩展都有详细介绍页**：功能、工具与参数、安装配置、使用示例、限制与安全、源码地址、crates.io 与 GitHub 下载量、支持平台，见 [扩展目录](/extensions/catalog)。
- **安装官方扩展**：参考[扩展目录](/extensions/catalog)中每个扩展对应的版本和仓库。示例 `rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7`。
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

## 使用 rpi 和 WorkrPi 的常见问题 {#faq}

### 在终端使用 rpi，必须安装 WorkrPi 吗？ {#terminal-or-desktop}

可以单独使用 rpi。[安装 rpi](/rpi/getting-started) 并配置模型后，在项目目录运行 `rpi` 即可开始会话。需要图形化审阅 Git 改动或从手机继续对话时，可以用 [WorkrPi 桌面工作台](/workrpi/)。

### 给 Agent 增加能力，应该用技能、扩展还是插件？ {#choose-a-resource}

把操作步骤和参考资料写成 [SKILL.md](/skills/authoring)。要让模型调用新工具，编写 [rpi 原生扩展](/extensions/first-tool)。要在 WorkrPi 中增加按钮、模板或交互面板，编写[桌面插件](/plugins/authoring)。需要一起分发指令、技能和可选扩展时，用 [Agent Package](/packages/authoring)。

### 远程操作项目时，命令在哪台电脑执行？ {#execution-node}

命令在项目所在的执行节点上运行。终端用户在开发机运行 `rpi-server` 扩展，在客户端用 [rpi --connect](/extensions/guides/remote#quick-start)。WorkrPi 用户通过[工作协同](/workrpi/desktop/collaboration#connect)连接项目节点。操作前先核对节点和项目路径。

### 怎样确认 Agent 真的调用了工具？ {#verify-tool-call}

在 JSON 事件流里查找 `tool_execution_end`，核对工具名、`isError` 和返回的 `details`。最终状态 `completed` 只说明运行已完成。参见[离线对照实验](/blog/posts/tool-events)和[运行结算说明](/rpi/lifecycle#wire)。
