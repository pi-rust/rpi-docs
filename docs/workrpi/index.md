# WorkrPi 文档

WorkrPi 是 rpi 的桌面工作台和移动客户端。它把项目、Agent 会话、文件与 Git 变更、内嵌浏览器、资源安装和工作协同放在同一个界面里。

- **WorkrPi 桌面端**：在 macOS、Windows 或 Linux 上打开本机项目，或连接另一台电脑上的节点。
- **WorkrPi 移动端**：Android 和 iOS 通过一次性二维码或共享密码连接节点，查看并继续同一批会话。
- **WorkrPi 节点（`rpi-work`）**：保存项目、会话和历史，负责 Agent 执行。桌面端、手机和 CLI 都可以连接它。

[下载最新版 WorkrPi](https://github.com/pi-rust/rpi-work/releases/latest) · [全部版本](https://github.com/pi-rust/rpi-work/releases) · [源码仓库](https://github.com/pi-rust/rpi-work)

## 从哪里开始

| 我想… | 阅读 |
| --- | --- |
| 安装 WorkrPi 并完成第一条对话 | [安装与开始](./getting-started.md) |
| 熟悉项目、会话、草稿、审批和快捷键 | [桌面工作台](./desktop/workspace.md) |
| 编辑文件、查看变更、提交与审阅代码 | [文件、Git 与审阅](./desktop/files-git.md) |
| 配置模型、思考等级和供应商订阅 | [模型与供应商](./desktop/models.md) |
| 切换 Claude、Codex、OpenCode 或 Pi 智能体 | [智能体与 ACP 后端](./desktop/agents.md) |
| 安装 Packages、技能、扩展和桌面插件 | [资源、扩展与插件](./desktop/resources.md) |
| 使用内嵌浏览器、多账号或网页自动化 | [内嵌浏览器](./desktop/browser.md) |
| 让手机或另一台电脑连接本机 | [工作协同与远程节点](./desktop/collaboration.md) |
| 在手机上继续工作 | [移动端指南](./mobile.md) |
| 无界面运行节点或使用命令行 | [无头节点与 CLI](./headless.md) |
| 配置更新源、下载加速与排查问题 | [更新、下载源与常见问题](./updates.md) |
| 从源码构建和参与开发 | [从源码构建](./development.md) |

## 产品组成

| 组件 | 作用 |
| --- | --- |
| 桌面工作台 | 原生桌面窗口。可直接使用本机工作区，也可作为客户端连接远程节点。 |
| 移动端（Android / iOS） | 连接节点，读取同一份项目和会话，支持离线缓存与断线恢复。 |
| 节点（node） | 项目、会话、运行任务与历史的唯一所有者。桌面本机、`rpi-work serve` 无头模式都会运行节点。 |
| `rpi-work` CLI | 连接现有节点执行脚本化操作，也可在前台启动无头节点。 |
| 桌面插件 | 在资源目录中安装的可选扩展面板，例如项目测试、Git 审阅、Token 用量、Agent Flow 等。 |

## 核心约定

- **同一数据目录只有一个 owner**：已运行无头节点时，桌面端请用 `--connect` 连接，不要再打开另一个默认 owner。
- **配置与草稿留在本机**：草稿、阅读位置、插件配置保存在 WorkrPi 配置目录；项目与会话记录保存在节点数据目录。
- **写操作先核对结果**：网络中断或回执丢失时，客户端不会自动重发消息或安装请求。先查看历史、队列或已安装列表，再手动重试。
- **默认只适合可信网络**：共享和 Web 监听涉及本机数据。公网使用请开启 HTTPS、严格安全模式并设置密码与两步验证。

## 相关项目

- [rpi CLI](/rpi/)：WorkrPi 默认驱动的终端 Agent，也是节点的执行宿主。
- [扩展目录](/extensions/)：`rpi-node`、`rpi-web`、`rpi-mcp-adapter`、`rpi-goal` 等扩展的安装与用法。
- [桌面插件](/plugins/)：WorkrPi 官方插件与插件开发规范。
- [Agent Packages](/packages/)：可安装的完整 Agent，例如开发工作流 `rpi-devflow` 和生态帮助助手 `rpi-help`。
