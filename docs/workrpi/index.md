---
title: "WorkrPi 桌面工作台与移动客户端"
description: "在 macOS、Windows 和 Linux 上用 WorkrPi 管理项目与 Agent 会话、查看 Git 差异，通过手机或另一台电脑连接同一节点。"
---

# WorkrPi

WorkrPi 是 rpi 的桌面工作台和移动客户端。它把项目、Agent 会话、文件与 Git 变更、内嵌浏览器、资源安装和工作协同放在同一个界面里；Agent 与任务执行始终由 rpi 节点负责。

[下载最新版](https://github.com/pi-rust/rpi-work/releases/latest) · [全部版本](https://github.com/pi-rust/rpi-work/releases) · [源码仓库](https://github.com/pi-rust/rpi-work)

<script setup>
import WorkrPiShowcase from '../.vitepress/theme/WorkrPiShowcase.vue'
</script>

<WorkrPiShowcase />

图片来源为 [WorkrPi 官网演示](https://rpi.bigfisharc.cn/workrpi.html)和[桌面插件验收截图](https://github.com/pi-rust/rpi-work/tree/v0.1.89/docs/reviews/desktop-plugin-platform)（[MIT 许可](/images/workrpi/LICENSE.txt)）。

## 产品组成

| 组件 | 作用 | 运行位置 |
| --- | --- | --- |
| **桌面工作台**（`apps/work-desktop`） | 原生桌面窗口：项目与会话、模型、智能体、文件/Git、内嵌浏览器、资源与插件、协同与后台 | macOS / Windows / Linux |
| **移动端**（`apps/work-mobile`） | Flutter 客户端：会话、草稿、附件、队列、Goal、离线缓存、平板多窗格 | Android / iOS |
| **节点（node）** | 项目、会话、任务与历史的唯一所有者；负责执行 Agent | 桌面本机、`rpi-work serve` 无头节点或远程电脑 |
| **`rpi-work` CLI**（`apps/work-cli`） | 连接已有节点执行脚本化操作，在前台启动无头节点，管理桌面插件 | 任意终端 |
| **跨网配对桥**（`work-pair-bridge`） | 跨网首次扫码绑定与自动重连的中转服务 | 自建或默认服务 |

```text
桌面端 / 手机 / CLI / 浏览器（rpi-web）
        │  HTTPS + WebSocket（登录、扫码票据、实时事件）
        ▼
WorkrPi 节点（工作区、项目、会话、资源、任务）
        │  rpi --mode rpc / ACP 子进程
        ▼
rpi 宿主 + 模型供应商 + 工具 + 扩展
```

**核心约定**：同一数据目录只有一个 owner；节点保存项目和会话，客户端只呈现与操作；两个客户端连接同一节点时看到同一份会话与历史。

## 你能用 WorkrPi 做什么

| 能力 | 说明 | 文档 |
| --- | --- | --- |
| 项目与会话 | 多节点项目树、会话标签、置顶/归档/隐藏、搜索（⌘K）、需要处理分组、用量与上下文、草稿恢复、后续消息队列 | [桌面工作台](./desktop/workspace.md) |
| 文件与 Git | 项目文件树、编辑器、Markdown/HTML 预览、文件搜索（⌘P / ⌘⇧F）、暂存/未暂存差异、批注、AI 提交说明、提交与推送、工作树审阅 | [文件、Git 与审阅](./desktop/files-git.md) |
| 模型与供应商 | 节点级供应商与全局默认模型、API Key / 订阅登录（OAuth）、自定义接口、模型测试、思考等级、批量编辑、凭据清理 | [模型与供应商](./desktop/models.md) |
| 智能体切换 | RPI、Claude、Codex、OpenCode、Pi（ACP）；一键安装与手动安装、登录与测试连接、Pi 模型来源复用 | [智能体与 ACP 后端](./desktop/agents.md) |
| 资源中心 | 发现/安装/更新 Packages、技能、扩展、桌面插件；节点全局与项目范围；项目默认配置与会话配置；在线目录与下载任务 | [资源、扩展与插件](./desktop/resources.md) |
| 内嵌浏览器 | 多账号容器、并排 2–9 个容器、网页元素批注、网页自动化的观察/交互/上传/下载/截图、控制台错误、Playwright 插件 | [内嵌浏览器](./desktop/browser.md) |
| 工作协同 | 本机协同、局域网发现、一次性扫码授权、共享密码、两步验证、严格安全模式、跨网配对与路由、设备隔离、浏览器访问 | [工作协同与远程节点](./desktop/collaboration.md) |
| 移动端 | 扫码或密码连接、模型与思考等级、草稿与附件、后续消息队列、离线与重连、Goal 栏、平板布局、应用更新 | [移动端指南](./mobile.md) |
| 无头节点与 CLI | `rpi-work serve`、就绪 JSON、正常停止、认证环境变量、CLI 命令集、插件命令 | [无头节点与 CLI](./headless.md) |
| 更新与排障 | 应用与宿主更新、下载源/镜像/代理、常见问题、平台注意事项 | [更新、下载源与常见问题](./updates.md) |
| 从源码构建 | 桌面与移动端构建、平台依赖、测试与打包、存储目录、扩展与插件入口 | [从源码构建](./development.md) |

## 平台与下载

| 平台 | 发布包 | 说明 |
| --- | --- | --- |
| macOS（Apple Silicon） | `WorkrPi-macos-arm64` / `WorkrPi.app` | 需要解压后启动；支持菜单栏后台模式与自动更新 |
| macOS（Intel） | `WorkrPi-macos-x64` | 同上 |
| Windows（x64） | `WorkrPi-windows-x64` / `WorkrPi.exe` | 关闭窗口默认最小化到托盘；需要 WebView2 运行时 |
| Linux | `WorkrPi-linux-*` | 中文界面需要系统 CJK 字体；Wayland 下内嵌浏览器使用系统默认浏览器 |
| Android（ARM64） | `WorkrPi-android-arm64.apk` | 固定签名正式包可与旧版 Android 客户端共存 |
| iOS | 由仓库的 **WorkrPi iOS signed IPA** 工作流导出 Ad Hoc IPA | 需要已登记设备与签名 |

## 快速开始

1. 下载并打开 WorkrPi，首次启动会检测本机 `rpi`，按提示下载或选择已有的 `rpi`，也可以直接连接已有节点。
2. 在左侧「项目」旁点「＋」添加项目文件夹（远程节点选择的是远端目录）。
3. 在输入栏选择模型与思考等级，输入任务发送；模型缺失时到「设置 → 模型 → 添加供应商」配置。
4. 需要手机或另一台电脑访问时，在「设置 → 工作协同」启用本机协同、准备 `rpi-node` 并重启，再开启「允许 WorkrPi 连接」。

完整步骤见 [安装与第一条对话](./getting-started.md)。

## 关键概念

### 节点与会话归属

- 节点保存项目、会话、历史、资源副本与运行任务；会话按节点、项目和工作目录归属。
- 桌面本机工作区、无头节点 `rpi-work serve`、远程电脑都是节点；CLI 默认连接 `http://127.0.0.1:13031/`。
- 手机连接节点后共享项目、会话与历史；离线时可以查看缓存，但不能推进任务。

### 模型、智能体与资源

- 每个节点独立保存供应商、凭据和全局默认模型；会话可记住自己的模型与思考等级。
- 默认智能体是 RPI；Claude、Codex、OpenCode、Pi 通过 ACP 运行在**节点宿主**，不在客户端启动。
- 资源分为 Package、技能、扩展与桌面插件；安装后还需在项目默认配置或会话配置中选择，才真正加载。

### 安全与隐私

- 默认只适合可信网络；公网访问请使用 HTTPS 同源入口、严格安全模式、共享密码与两步验证，并限制来源网络。
- 远程项目文件写入默认关闭，需要显式 `RPI_WORK_REMOTE_PROJECT_FILE_WRITES=1`。
- 一次性二维码是短期凭据；跨网设备可独立撤销；漫游隧道默认启用设备隔离。
- 桌面插件面板需要用户在安装预览中授权宿主能力，可随时撤销面板授权。

## 与其他项目的关系

- [rpi](/rpi/)：WorkrPi 的执行宿主，提供 Agent 循环、工具、会话、模型与扩展。
- [扩展](/extensions/)：`rpi-node`、`rpi-web`、`rpi-mcp-adapter`、`rpi-goal`、`rpi-im-message`、`rpi-provider` 等扩展在 WorkrPi 中按需安装。
- [桌面插件](/plugins/)：20 个可在 WorkrPi 中安装的插件面板与工具。
- [Agent Packages](/packages/)：`rpi-help`、`rpi-devflow`、`blogs` 与博客写作助手。
- [技能](/skills/)：可在「资源目录 → 已安装 → 技能」安装和选择。

## 文档地图

| 主题 | 页面 |
| --- | --- |
| 安装与第一条对话 | [getting-started](./getting-started.md) |
| 项目、会话、草稿、队列、审批、通知、后台、快捷键、存储 | [desktop/workspace](./desktop/workspace.md) |
| 文件、编辑器、Git 与审阅 | [desktop/files-git](./desktop/files-git.md) |
| 内嵌浏览器、多账号与网页自动化 | [desktop/browser](./desktop/browser.md) |
| 模型、思考等级与供应商 | [desktop/models](./desktop/models.md) |
| 智能体与 ACP 后端 | [desktop/agents](./desktop/agents.md) |
| 资源、扩展与插件 | [desktop/resources](./desktop/resources.md) |
| 工作协同与远程节点 | [desktop/collaboration](./desktop/collaboration.md) |
| 移动端 | [mobile](./mobile.md) |
| 无头节点与 CLI | [headless](./headless.md) |
| 更新、下载源与常见问题 | [updates](./updates.md) |
| 从源码构建与开发 | [development](./development.md) |
