---
date: '2026-12-27'
description: 从 Pi 的 Rust 重写起步，到 3R 特性、七仓生态、ABI 插件、库优先复用与社区贡献：一篇面向新读者的 rpi 全面介绍。
tags: [rpi, Rust, Agent, 生态, 架构]
cover: /images/blog/pi-rust-introduction.svg
---

# rpi——受 Pi（a coding agent）启发而创建的 Rust 原生 Agent

大家好，这是 `bigfish1913/pi-rust` 项目在 Reddit 上的第一篇文章，也可以说是本项目的里程碑。本篇将全面介绍 pi-rust（rpi）的生态及技术实现。如果你对项目还不了解，相信这篇介绍会对你有所帮助。

> 本文是项目介绍长文的中文版本，与 [English edition](/en/blog/posts/pi-rust-introduction) 对应。完整原稿、双语静态 HTML 页面及全部配图打包在 `pi-rust-introduction` 素材包（见 `/blog/materials/`） 中，数据快照截至 2026-12-20。

## 一、简介

rpi 是一个 Rust 原生的高性能编程 agent。维护者最早就是把 Pi 用 Rust 重写了一遍，摸着老前辈过河。随着项目发展，它长出了自己的插件系统和执行设施。实际上，它跟 TypeScript 那套已经没有代码上的关系。

和开源社区的其他 agent 实现相比，rpi 具有 3R 特性：

- **Rust**：使用高性能编程语言开发，甚至桌面端也跟进社区前沿，采用 GPUI 实现。
- **Rich**：rpi 使用应用二进制接口（ABI）实现插件系统，目前官网已发布 54 个包（其中 46 个扩展：官方 36 个、社区 10 个；另有技能 4 个、桌面插件 2 个、Agent Package 2 个），官方开发和社区贡献都有，开发氛围浓厚（官网实时接口 `/api/packages`，2026-12-20 查询；仓库 `catalog/packages.json` 是更严格的官方预编译目录，36 条）。
- **Reusable**：rpi 先是一套用 Rust 写的库（library-first），然后才在库上面搭了一个命令行程序。所以它有两种用法：一是你直接在终端里敲 `rpi`，把它当现成的 CLI agent 来用，或者通过扩展 rpi-web、原生桌面端 WorkrPi 获得 GUI 体验；二是把它当作一个零件，装进自己写的程序里，在自己的进程里运行 agent。当然，rpi 生态下也有现成的 MCP、A2A 插件，方便用户在自己的工作流中使用 rpi。

![rpi 扩展目录网页（中文）](/images/blog/intro/packages-zh.png)

*官网扩展目录页（中文，2026-12-21 截图；显示 54 个已发布包）。*

## 二、生态

### 官方七仓，社区若干

简言之，主仓 pi-rust 提供模型调用、工具执行和会话等核心能力，其他仓库探索不同的实现形式和增量补充。

| 仓库 | 谁维护 | 角色 |
| --- | --- | --- |
| **bigfish1913/pi-rust**（429★，2026-12-20） | 官方 | 运行时本体，11 个 crate，单一版本号。rpi 命令、SDK、插件 ABI |
| **pi-rust/rpi-extension** | 官方 | 官方扩展源码仓，当前扩展目录（catalog）也在这里 |
| **pi-rust/rpi-package** | 官方 | Agent 集合包仓：每个 `packages/<name>/` 是一个独立发布的 Agent（含扩展、技能、常驻指令），如 rpi-help、rpi-devflow、blogs |
| **pi-rust/rpi-work**（WorkrPi，22★） | 官方 | 桌面 GUI（Rust + GPUI）和手机端（Flutter：Android / iOS） |
| **pi-rust/rpi-skills** | 官方 | 技能仓，按 rpi、rust、writing、blogs 分域发布 |
| **pi-rust/rpi-plugins** | 官方 | WorkrPi 桌面插件仓，如 review-workbench、定时任务 |
| **pi-rust/rpi-docs** | 官方 | 文档站（VitePress，中英双语）：扩展、Package、Skill、桌面插件等文档 |

社区扩展不在官方 org 里。根据官方扩展仓的 README，扩展可以留在自己的 GitHub 仓库，catalog 收录不要求把源码搬进官方 workspace。此外，社区仓库要先通过官方审核才能被收录，以保障扩展的安全性和可靠性。下表列出部分社区扩展或 rpi 相关应用仓库，均由个人维护。

| 仓库 | 谁维护 | 角色 |
| --- | --- | --- |
| **DavidHinton-xcpc/WebrPi** | 社区个人 | Android WebView 壳，给 rpi-web 当手机 App（不是独立的原生聊天前端，只是便利远程遥控） |
| **sternelee/rpi-computer-use**、**rpi-swarm**、**rpi-webui** | 社区个人 | 桌面操作、并行 worker、独立 Web 工作区 |
| **dark-origin/jianjie-rpi-state**、**jianjie-rpi-notify** 等 | 社区个人 | 状态栏、群机器人通知；同账号另有 **jianjie-rpi-model-gateway** 做模型同步与代理 |
| **jixiuf/rpi-mesh**、**nsfoxer/rpi-opencode-extras**、**zyxisme/rpi-tavily** | 社区个人 | 多实例协同、opencode 请求头与套餐用量、Tavily 搜索 |
| **morler/rpi-anysearch**、**rpi-ihaveadhd**、**rpi-ponytail** | 社区个人 | 联网搜索、ADHD 友好输出规则、最小改动规则（提示词扩展） |
| **AleAndForCode/rpi-nix**、**Yourstandby/RPiForge** | 社区个人 | Nix 打包。Rust + Tauri 桌面外壳 |

### 六个入口，一个核心

可以说，六个入口共用一个核心：执行永远在 rpi 宿主上，外面这层壳只负责显示和交互。这与仓库的分工是一致的。

![六扇门，一个后台](/images/blog/intro/shells.svg)

*同一个后台撑起所有入口。执行在节点上，壳只管显示和交互。*

## 三、技术实现

### 分层与仓库结构

主仓 `bigfish1913/pi-rust` 是一个 Cargo workspace，按运行时、SDK、CLI 与 UI 能力划分 crate。核心是 Agent 循环、Provider 抽象、工具执行和会话管理；终端 CLI、TUI 和 SDK 都建立在这些库之上。这种 library-first 的组织方式，让 rpi 既能作为现成命令行工具使用，也能作为 Rust 库嵌入其他进程。

![rpi crate 结构](/images/blog/intro/crates.svg)

*图为 v1.4.0 快照，箭头从依赖项指向使用它的 crate。v1.6.0 已将 `rpi-telemetry` 独立出来，详见 [SDK 直接依赖表](/rpi/sdk#dependencies)。*

### 插件 ABI 与事件流

rpi 插件以动态库形式加载，通过统一的 C ABI 与宿主通信。扩展可以注册工具、Provider、事件处理器和资源发现入口；宿主负责生命周期、权限和资源协调。这种方式让官方扩展与社区扩展可以独立仓库维护、独立发布，而不必修改主仓。

![MCP 调用路径](/images/blog/intro/mcp-call.svg)

*扩展、宿主与外部客户端之间的调用关系。*

### 会话与资源

会话是 rpi 的核心抽象之一：消息、工具调用记录和运行事件都会持久化，便于恢复、分叉和审计。宿主对资源 lease、扩展加载与子进程执行做集中管理，不同前端看到的都是同一套会话状态。

### 模型与工具调用

Provider 抽象把不同模型服务的请求与响应差异封装在统一接口后面，工具执行则由宿主按统一事件流记录开始与结束。这样，TUI、Web 和桌面端可以复用同一套运行语义，而测试可以只检查事件流中的工具调用证据。

## 四、横向对照

![按设备形态的内存对比](/images/blog/intro/memory-comparison-device.svg)

*不同设备形态下的内存占用对比示意；具体测量条件见下方基准文章。*

## 五、UI 与桌面端

rpi 生态提供多个入口：终端里的 `rpi`、Web 扩展 rpi-web、原生桌面端 WorkrPi（Rust + GPUI）以及移动端壳。它们共用同一个 rpi 宿主，显示层只负责交互与渲染。

![rpi 扩展目录页英文版](/images/blog/intro/packages-en.png)

![rpi-web 界面](/images/blog/intro/rpi-web.png)

![WorkrPi 桌面端](/images/blog/intro/rpi-work-desktop.png)

![UI 演示首页](/images/blog/intro/ui-demo-home-zh.png)

## 六、社区与贡献

项目不是一个人撑起来的。GitHub 的贡献者接口（2026-12-20 03:31 UTC 查询）返回 24 条记录（其中一个是自动化 bot，共 23 位用户），合计 1523 次提交，维护者 bigfish1913 占 1224 次（80.4%），其余来自社区。按提交数排序，靠前的社区贡献者有 DavidHinton-xcpc（76）、yansigit（64）、zji996（32）、xiaozou-second（29）、robinwlive（18）、giovannirandykusuma（12）、HQZ1111（9）、gqf2008（6）、jnrobin139（5，直接推送未走 PR）等；此外，还有一些只提过一两个 PR 的朋友。

这些贡献分布在各个层面。xiaozou-second 主要修复安装脚本、Host socket 路径、扩展目录警告和 TUI 输出清理；giovannirandykusuma 做了 RPC 的 `requireActive` 语义、按模型开启 Responses reasoning summaries，以及 CLI/TUI 测试；zji996 负责 TUI 的排版、Markdown 标题和表格、help 与快捷键；yansigit 在 OAuth 刷新、凭据脱敏和插件 OAuth 取消方面提交了不少修复；robinwlive 为插件 SDK 添加了 `ReloadModels`、`StopRound` 等能力，还处理了 macOS 原生件的重签名；HQZ1111 做了 JSONL 行级存储和分页读取等存储层改进；gqf2008 修复了 Anthropic 工具 schema、工具结果相邻性和补全以及 provider 热切换等问题；DavidHinton-xcpc 则长期在 TUI 主题、欢迎页、窗口恢复和各种细节方面提交改动。这里只列了一部分，完整名单可以在 GitHub 的[贡献者页面](https://github.com/bigfish1913/pi-rust/graphs/contributors)和每个 release 的说明中看到。

## 七、结语

最后，谢谢 Mario Zechner 和 Pi 的贡献者们打下的起点，也谢谢每一位给 rpi 提过 PR、报过 bug、写过文档、在群里回答问题、在 WorkrPi 内测中帮忙 debug 的朋友。是这些代码、issue 和讨论让一个 8 月才开的仓库走到今天。rpi 还年轻，还没有形成无法撼动的大 ego，插件 ABI、桌面端、文档和扩展生态都有大量可以做的事；不管你是想找一个轻量的编程 agent 自用，还是想用 Rust 写自己的 agent 或插件，都欢迎来仓库看看，点个 star，开一个 issue 或 PR，或者到 README 里的微信群、Telegram 群里打个招呼。期待在社区里见到你。

## 附：原始素材

- `article.zh-CN.md` 与 `article.en.md`
- `html/index.html`（含全部离线配图与视频 poster）
- 数据快照与配图均保存在同一素材目录，便于离线查阅与复核。
