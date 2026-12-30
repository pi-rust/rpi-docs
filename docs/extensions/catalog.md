---
title: "rpi 原生扩展目录与安装命令"
description: "按用途查找 rpi 原生扩展，核对各自的发行版本、安装命令、平台、源代码和下载统计。"
---

# 扩展目录

本页是官方 `pi-rust/rpi-extension` 目录中全部 **35 个可安装扩展**的总览。每个扩展名称链接到详细介绍页（含完整功能说明、工具/参数、安装配置、使用示例、限制与安全、源码地址、crates.io 与 GitHub Release 下载量）；本页也汇总版本、下载量与源码入口。

## 快速安装

下面示例安装 `rpi-todo`。其他扩展请打开下表的详情页，复制对应的安装命令。

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

`--github` 直接指定扩展仓库，`--version` 使用扩展自己的版本号。安装器读取对应标签的 `rpi-extension.json`，选择当前平台并校验归档、动态库和 SDK ABI。重启 rpi 后加载。省略版本时只选择稳定标签，安装 `rpi-web` 预览版需保留版本号。详见[扩展安装机制](./index.md#安装机制)。

## 目录统计快照

| 指标 | 数值 |
| --- | --- |
| 可安装扩展 | 35 个，分布在 4 个分类 |
| crates.io 累计下载合计 | 12,857 |
| crates.io 近 90 天下载合计 | 12,066 |
| 当前版本 GitHub Release 平台归档下载合计 | 1,356 |
| 官方构建平台 | Windows x64、Linux GNU x64 / ARM64、Linux x64 musl（部分 GNU-only 除外）、macOS Intel / Apple Silicon |
| 统计日期 | 2026-12-20（数据来自 crates.io API 与 GitHub Releases API，实时值会变化） |

> 版本说明：下表「目录版本」来自官方 `catalog/packages.json`；crates.io 最新版本通常与之一致，个别扩展（如 `rpi-tui`、`rpi-web`）在 crates.io 上领先或使用预览线，详见各自详情页。下载量单位：crates.io 为累计 / 近 90 天；GitHub 为当前版本的平台归档下载合计（不含清单 JSON）。

## 终端、界面与服务入口

| 扩展 | 目录版本 | crates.io 下载（总 / 近 90 天） | GitHub 归档下载 | 源码 | 简介 |
| --- | --- | --- | --- | --- | --- |
| [`rpi-tui`](/extensions/packages/rpi-tui) | `0.24.4` | 3,216 / 2,866 | 60（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-tui-v0.24.4)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui) · [crates.io](https://crates.io/crates/rpi-tui) | 原生 rpi RPC 会话的终端前端：编辑器、补全、会话恢复与扩展界面 |
| [`rpi-run-stats`](/extensions/packages/rpi-run-stats) | `0.1.10` | 243 / 243 | 37（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-run-stats-v0.1.10)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats) · [crates.io](https://crates.io/crates/rpi-run-stats) | 在终端页脚下方显示实时统计：轮次、请求、工具、速度、Token 与费用 |
| [`rpi-web`](/extensions/packages/rpi-web) | `0.2.4-preview` | 956 / 956 | 25（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-web-v0.2.4-preview)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web) · [crates.io](https://crates.io/crates/rpi-web) | 浏览器工作区：项目与会话、流式回复、工具交互、文件预览与 Git 差异 |
| [`rpi-server`](/extensions/packages/rpi-server) | `0.3.15` | 373 / 332 | 14（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-server-v0.3.15)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-server) · [crates.io](https://crates.io/crates/rpi-server) | 通过 TCP、WebSocket 或 WSS 提供原生 RPC 会话与实时事件订阅 |
| [`rpi-http`](/extensions/packages/rpi-http) | `0.2.16` | 753 / 753 | 19（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-http-v0.2.16)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http) · [crates.io](https://crates.io/crates/rpi-http) | 以 HTTP/SSE API 提供共享运行时（无前端） |
| [`rpi-acp`](/extensions/packages/rpi-acp) | `0.2.29` | 739 / 739 | 40（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-acp-v0.2.29)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp) · [crates.io](https://crates.io/crates/rpi-acp) | 在 Zed、Open WebUI Computer 等 ACP 客户端中使用 rpi |
| [`rpi-ui-adapter`](/extensions/packages/rpi-ui-adapter) | `0.1.6` | 154 / 154 | 18（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ui-adapter-v0.1.6)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter) · [crates.io](https://crates.io/crates/rpi-ui-adapter) | 通过受管 Pipe 与 ACP 把 rpi 连接到现有 Open WebUI 实例 |

## 任务、规划与协作

| 扩展 | 目录版本 | crates.io 下载（总 / 近 90 天） | GitHub 归档下载 | 源码 | 简介 |
| --- | --- | --- | --- | --- | --- |
| [`rpi-plan-mode`](/extensions/packages/rpi-plan-mode) | `0.2.6` | 245 / 245 | 47（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-plan-mode-v0.2.6)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-plan-mode) · [crates.io](https://crates.io/crates/rpi-plan-mode) | 只读规划模式：调查需求并提交 Markdown 计划供审阅，不执行修改 |
| [`rpi-goal`](/extensions/packages/rpi-goal) | `0.2.8` | 372 / 353 | 53（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-goal-v0.2.8)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-goal) · [crates.io](https://crates.io/crates/rpi-goal) | 会话级持久目标：跨结算持续推进，直到完成、受阻、等待或触发限制 |
| [`rpi-todo`](/extensions/packages/rpi-todo) | `0.3.7` | 407 / 338 | 82（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-todo-v0.3.7)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-todo) · [crates.io](https://crates.io/crates/rpi-todo) | 当前会话的待办清单，跟踪待处理、进行中与已完成任务 |
| [`rpi-optchat`](/extensions/packages/rpi-optchat) | `0.1.5` | 33 / 33 | 26（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-optchat-v0.1.5)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-optchat) · [crates.io](https://crates.io/crates/rpi-optchat) | 会话记忆：有界摘要视图与 zoom / search 回忆工具，可导入历史 |
| [`rpi-btw`](/extensions/packages/rpi-btw) | `0.1.5` | 165 / 165 | 39（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-btw-v0.1.5)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-btw) · [crates.io](https://crates.io/crates/rpi-btw) | /btw 只读旁问：不打断主对话，也不写入主对话记录 |
| [`rpi-ask-user`](/extensions/packages/rpi-ask-user) | `0.1.14` | 334 / 285 | 72（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ask-user-v0.1.14)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ask-user) · [crates.io](https://crates.io/crates/rpi-ask-user) | 交互式提问：文本、选项或确认对话框，返回结构化答案 |
| [`rpi-permissions`](/extensions/packages/rpi-permissions) | `0.1.13` | 270 / 242 | 22（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permissions-v0.1.13)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions) · [crates.io](https://crates.io/crates/rpi-permissions) | 存储和检查工具允许 / 拒绝规则（.pi/permissions.json） |
| [`rpi-permission-gate`](/extensions/packages/rpi-permission-gate) | `0.1.8` | 215 / 215 | 33（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permission-gate-v0.1.8)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permission-gate) · [crates.io](https://crates.io/crates/rpi-permission-gate) | 在危险的 bash、write、edit 前通过 UI 对话框请求确认 |
| [`rpi-subagents`](/extensions/packages/rpi-subagents) | `0.1.21` | 400 / 383 | 70（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-subagents-v0.1.21)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-subagents) · [crates.io](https://crates.io/crates/rpi-subagents) | delegate_task：宿主管理的子 Agent，流式进度与结构化报告 |
| [`rpi-orchestrator`](/extensions/packages/rpi-orchestrator) | `0.1.21` | 292 / 292 | 36（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-orchestrator-v0.1.21)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-orchestrator) · [crates.io](https://crates.io/crates/rpi-orchestrator) | subagent / plan / dispatch：子进程委派与会话级任务图编排 |
| [`rpi-workflow`](/extensions/packages/rpi-workflow) | `0.1.1` | 16 / 16 | 28（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-workflow-v0.1.1)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-workflow) · [crates.io](https://crates.io/crates/rpi-workflow) | 创建、修订、检查和运行版本化的项目工作流，支持检查点 |
| [`rpi-background-tasks`](/extensions/packages/rpi-background-tasks) | `0.1.6` | 72 / 54 | 34（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-background-tasks-v0.1.6)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-background-tasks) · [crates.io](https://crates.io/crates/rpi-background-tasks) | 后台命令与 jobs 检查器：启动、查看输出、停止任务 |

## 代码、搜索与联网

| 扩展 | 目录版本 | crates.io 下载（总 / 近 90 天） | GitHub 归档下载 | 源码 | 简介 |
| --- | --- | --- | --- | --- | --- |
| [`rpi-codemode`](/extensions/packages/rpi-codemode) | `0.1.21` | 127 / 127 | 34（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codemode-v0.1.21)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode) · [crates.io](https://crates.io/crates/rpi-codemode) | 在受限 JavaScript（QuickJS）中组合调用当前激活的原生工具 |
| [`rpi-codegraph`](/extensions/packages/rpi-codegraph) | `0.1.13` | 271 / 250 | 37（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codegraph-v0.1.13)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph) · [crates.io](https://crates.io/crates/rpi-codegraph) | 通过本地 CodeGraph CLI 索引项目，查询符号、调用关系与影响范围 |
| [`rpi-lens`](/extensions/packages/rpi-lens) | `0.1.20` | 368 / 350 | 27（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-lens-v0.1.20)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens) · [crates.io](https://crates.io/crates/rpi-lens) | 运行白名单内的 diff、Cargo check、格式或 Clippy 检查并返回诊断 |
| [`rpi-edit-diagnostics`](/extensions/packages/rpi-edit-diagnostics) | `0.1.6` | 134 / 134 | 27（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-edit-diagnostics-v0.1.6)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics) · [crates.io](https://crates.io/crates/rpi-edit-diagnostics) | 替换 edit：精确 / 规范化匹配，失败时给出编译器风格诊断 |
| [`rpi-websearch`](/extensions/packages/rpi-websearch) | `0.1.13` | 304 / 273 | 85（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-websearch-v0.1.13)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch) · [crates.io](https://crates.io/crates/rpi-websearch) | 无 API Key 搜索公开网页与 GitHub 结果 |
| [`rpi-webfetch`](/extensions/packages/rpi-webfetch) | `0.1.13` | 299 / 260 | 86（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-webfetch-v0.1.13)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch) · [crates.io](https://crates.io/crates/rpi-webfetch) | 抓取公开 HTTP(S) 页面的有限文本，不执行 JavaScript |

## 模型、消息与平台集成

| 扩展 | 目录版本 | crates.io 下载（总 / 近 90 天） | GitHub 归档下载 | 源码 | 简介 |
| --- | --- | --- | --- | --- | --- |
| [`rpi-mcp-adapter`](/extensions/packages/rpi-mcp-adapter) | `0.2.17` | 377 / 358 | 88（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-adapter-v0.2.17)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter) · [crates.io](https://crates.io/crates/rpi-mcp-adapter) | 作为 MCP 客户端连接 stdio / Streamable HTTP 服务器，调用工具与资源 |
| [`rpi-mcp-server`](/extensions/packages/rpi-mcp-server) | `0.1.11` | 59 / 59 | 23（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-server-v0.1.11)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-server) · [crates.io](https://crates.io/crates/rpi-mcp-server) | 把 rpi 发布为 MCP 服务器（stdio / Streamable HTTP / 私有 WS） |
| [`rpi-im-message`](/extensions/packages/rpi-im-message) | `0.1.21` | 383 / 311 | 16（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-im-message-v0.1.21)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-im-message) · [crates.io](https://crates.io/crates/rpi-im-message) | 飞书 / 企业微信机器人长连接：收发消息、卡片与自动回复 |
| [`rpi-provider`](/extensions/packages/rpi-provider) | `0.1.17` | 22 / 22 | 35（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-provider-v0.1.17)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider) · [crates.io](https://crates.io/crates/rpi-provider) | 一个扩展接入多个模型供应商，并支持浏览器登录与令牌登录 |
| [`rpi-voice`](/extensions/packages/rpi-voice) | `0.3.20` | 398 / 398 | 17（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-voice-v0.3.20)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice) · [crates.io](https://crates.io/crates/rpi-voice) | 语音输入、按键说话（PTT）、语音回复与宠物模式 |
| [`rpi-office`](/extensions/packages/rpi-office) | `0.1.4` | 28 / 28 | 32（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-office-v0.1.4)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office) · [crates.io](https://crates.io/crates/rpi-office) | 通过 pi-for-office 任务窗格读写打开中的 Excel / Word / PowerPoint |
| [`rpi-langfuse`](/extensions/packages/rpi-langfuse) | `0.4.11` | 366 / 366 | 19（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-langfuse-v0.4.11)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-langfuse) · [crates.io](https://crates.io/crates/rpi-langfuse) | 把 Agent 追踪上报 Langfuse，并提供评分、Prompt 与 Trace 工具 |
| [`rpi-node`](/extensions/packages/rpi-node) | `0.1.7` | 403 / 403 | 36（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-node-v0.1.7)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node) · [crates.io](https://crates.io/crates/rpi-node) | 发现附近节点、建立连接代理并监督本地节点服务 |
| [`rpi-mess`](/extensions/packages/rpi-mess) | `0.1.6` | 38 / 38 | 20（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.6)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess) · [crates.io](https://crates.io/crates/rpi-mess) | 面向人与 Agent 的自托管群聊：房间、任务分派与实时订阅 |
| [`rpi-a2a`](/extensions/packages/rpi-a2a) | `0.1.5` | 25 / 25 | 19（[Release](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-a2a-v0.1.5)） | [源码](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-a2a) · [crates.io](https://crates.io/crates/rpi-a2a) | 使用隔离原生会话通过 A2A 1.0 JSON-RPC 提供文本任务 |

## 内部与源码构建包

以下包不在 crates.io 与目录安装列表中，需要从源码构建或本地加载，详见各自源码目录：

| 包 | 说明 |
| --- | --- |
| `rpi-intercom` | 在独立 Git worktree 中编辑、检查并合并多个工作者的改动，恢复工作者并连接 Mess 同伴 |
| `rpi-host` | 显式配置共享 Host 的 `host` 工具：查询、提交/回执与受保护的生命周期控制 |
| `rpi-extcore`、`rpi-httpcore`、`rpi-mcp-core`、`rpi-node-core`、`rpi-node-discovery`、`rpi-mess-client`、`rpi-a2a-core`、`rpi-stdio`、`rpi-tts` | 共享库或内部支撑 crate，由其他扩展使用 |

## 相关阅读

- [扩展概览与安装](/extensions/)：安装机制、兼容性、分类与选型
- [扩展编写指南](/extensions/authoring)：ABI、工具生命周期、本地调试与发布检查
- [扩展打包与发布](/extensions/publishing)：预编译协议、manifest、CI 与 CDN 镜像
- [如何收录](/ecosystem/submit)：提交到官网扩展目录

