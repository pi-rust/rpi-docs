---
title: "Agent Package 安装、运行与管理"
description: "Agent Package 将常驻指令、技能、提示词命令和可选扩展打成 ZIP。了解如何安装发行版、导入本地包并在 rpi 或 WorkrPi 中使用。"
---

# Agent Packages

Agent Package 是一个独立发布的完整 Agent：把常驻指令（instructions）、技能（Skills）、提示词命令（commands）和可选的预构建原生扩展打成一个 ZIP。安装后，宿主从包中读取这些资源；会话按包名、版本和工作目录保存。启动时的当前目录就是工作区。

[`rpi-package` 仓库](https://github.com/pi-rust/rpi-package) · [官方包目录](#官方-package) · [打包与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 为什么需要 Agent Package

单装扩展或技能时，用户需要自己组合指令、工具与资源。Agent Package 把一套经过验证的组合固定下来：

- **可复现**：明确版本、指令、技能、命令与所需工具；可选锁定扩展的精确版本与哈希。
- **独立发行**：每个包拥有自己的标签（`<name>-v<version>`）、ZIP 与 `release.json`，并同步到国内镜像。
- **跨平台**：纯文本资源包使用通用 ZIP；携带原生扩展时按平台三元组分发。
- **易安装**：`rpi install NAME --kind package` / `rpi package install NAME`；社区包通过 `--manifest <URL>` 安装。
- **可在 WorkrPi 中使用**：在「资源配置」里选择主包、常驻指令与工具即可开新会话。

## 官方 Package

| 包 | 版本 | 类型 | 作用 | 文档 |
| --- | --- | --- | --- | --- |
| `rpi-help` | 0.1.0 | 通用 ZIP（资源型） | rpi 生态帮助助手：离线查阅官方文档、技能、源码索引与工具目录，回答 CLI、扩展、Package、技能、WorkrPi 和插件问题 | [rpi-help](./rpi-help.md) |
| `rpi-devflow` | 0.1.0 | 分平台 ZIP（携带扩展） | 协作开发工作流：澄清需求 → 只读规划 → 并行委派 → 按证据验收；携带 `rpi-ask-user`、`rpi-plan-mode`、`rpi-subagents` | [rpi-devflow](./rpi-devflow.md) |
| `blogs` | 0.1.0 | 分平台 ZIP（携带扩展） | 博客写作、内容规划与审稿集合包：11 个默认技能、13 个按需技能、审稿命令与 4 个扩展 | [blogs](./blogs.md) |
| `blog-writer` | 1.0.1 | 商业 Agent 产品 | 博客写作助手：独立客户端、WorkrPi 写作面板与原生 Package 三种形态 | [blog-writer](./blog-writer.md) |

### rpi-help

- 内容：`instructions/SYSTEM.md`、`commands/rpi-help.md`、技能 `rpi-help`（含 `references/SOURCES.md`、`HELP.md`、`TOOLS.md`）。
- 工具：`read`、`docs`、`bash`；命令：`rpi-help`（`question` 参数）。
- 安装发行版用 `rpi package install rpi-help --version 0.1.0`。
- 维护：用 `python3 scripts/sync_help_reference.py --workspace /path/to/rpi-projects` 更新上游文档与源码索引快照。

### rpi-devflow

- 四阶段工作流：`ask_user` 澄清 → `plan_mode_start` / `plan_mode_complete` 只读规划 → `delegate_task` 并行委派 → 父 Agent 检查产物并验收。
- 工具：`read`、`bash`、`edit`、`write`、`docs`、`ask_user`、`plan_mode_start`、`plan_mode_complete`、`delegate_task`。
- 命令：`/om {"task":"实现登录失败重试并补齐测试"}`（`task` 为字符串参数）；分平台归档支持 Apple Silicon macOS 与 Windows x64。
- 注意：`delegate_task` 共享工作区、不是沙箱；并行任务必须写入范围互不重叠；`completed` 或退出码 0 不等于验收通过。

### blogs

- 包内容：11 个默认 Skills（含 `write-router` 的 6 个题材模式）、13 个按需 Skills、`commands/review.md`、`extensions.lock.json` 与 4 个预构建扩展（`rpi-mcp-adapter`、`rpi-voice`、`rpi-webfetch`、`rpi-websearch`）。
- 命令：`review`（`path` 参数）；工具覆盖 `read`、`bash`、`edit`、`write`、`docs`、`websearch`、`webfetch` 与 MCP 工具。
- 需要工作区提供文章、Zola 站点、项目脚本与用户自己的 MCP 配置。

### blog-writer（商业产品）

- 面向有想法或素材、想直接拿到文章的作者；支持 `blog`、`outline`、`research`、`revise` 四种模式、本地作者档案与离线图文排版。
- 形态：WorkrPi 插件 TAR（右侧写作面板，权限 `desktop.insertDraft`）、独立客户端 `blog-writer-1.0.1.pyz`（Python 3.10+，调用 rpi 1.1.1）、原生 Agent Package。
- 从产品详情页获取交付 ZIP 后核对 SHA-256；联网调研与生成可能产生模型费用。

## 安装与管理

下面以 `rpi-help` 为例。选择一种安装来源。

```sh
rpi package install rpi-help --version 0.1.0
```

如果 GitHub 下载超时，可改用该版本的官方镜像清单。

```sh
rpi package install rpi-help --manifest https://assets.bigfisharc.cn/rpi-package/releases/rpi-help-v0.1.0/release.json
```

若已经检出 [rpi-package](https://github.com/pi-rust/rpi-package)，可从仓库根目录导入本地快照。

```sh
rpi import package rpi-help --path ./packages/rpi-help --scope global --version 0.1.0
```

安装后检查资源和版本。

```sh
rpi package inspect rpi-help --scope global
```

- 按名称安装和 `--manifest` 都写入全局。`--manifest` 与 `--version` 互斥。按名称安装后用 `rpi package update rpi-help --scope global` 更新，来自自定义清单的包更新时需要再次指定 `--manifest`。
- 本地快照重装需要源目录，例如 `rpi package reinstall rpi-help --path ./packages/rpi-help --scope global --version 0.1.0`。
- 卸载用 `rpi package uninstall rpi-help --scope global`。仅当事务中断时使用 `rpi package recover --scope global`。
- `rpi install NAME` 不指定 `--kind` 时会同时查询 Agent Package 与扩展；两者都有同名发布时使用 `--kind package` 或 `--kind extension`。
- Package 快照是不可变复制副本，安装/更新/移除带租约与回滚日志；资源变更只影响之后的启动。
- 作用域：`--scope global` 安装到 `~/.rpi/agent/packages/NAME/`；`project` 安装到 `<cwd>/.rpi/packages/NAME/`。
- 社区集合包需要 rpi 0.33.0 或更新版本使用 `--manifest`；官方集合包可直接按名称安装。

## 运行 Package

### WorkrPi

1. 打开「设置 → 集成 → 资源配置」。
2. 为「项目默认配置」或某个会话选择主包（例如 `rpi-devflow`）、常驻指令与技能/扩展。
3. 保存后新建会话或应用到空闲会话。
4. 打开「当前会话能力 → 查看已加载项」核对实际加载的包、指令、技能与工具。

### JSONL RPC

支持 Agent Package 的宿主提供 `rpi run package NAME`，返回 JSONL RPC 会话：

```sh
rpi run package rpi-help
```

客户端可以通过聊天提问，或调用包内命令。命令请求示例：

```json
{"id":4,"type":"invoke_package_command","command":"rpi-help","args":{"question":"WorkrPi 在哪里管理桌面插件？"}}
```

等待相同 `requestId` 的 `agent_settled` 并读取 `finalText`。仓库脚本 `scripts/package_command.py` 提供终端体验：

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"如何检查一个扩展已被会话加载？"}'
```

部分早期 rpi 版本（如 0.34.0）的 `rpi run package` 使用固定资源配置，会拒绝规划模式切换工具集；此时在目标项目启动普通 rpi 会话并加载已安装包（示例见 [rpi-devflow](./rpi-devflow.md)）。

## 包结构概览

```text
packages/<name>/
├── rpi-package.json            # 运行时清单：指令、工具、命令
├── rpi-package.catalog.json    # 官网目录收录信息（name、description、descriptionEn）
├── instructions/               # 常驻指令
├── skills/                     # 默认技能（skills/<skill>/SKILL.md）
├── optional-skills/            # 按需技能
├── commands/                   # 提示词命令模板（参数占位符，见 commands/ 说明）
├── extensions.lock.json        # 可选：精确锁定并按平台分发原生扩展
└── extensions/                 # 构建时按平台装入扩展库
```

`rpi-package.json` 最小结构（schema_version 1）：

```json
{
  "schema_version": 1,
  "name": "example-agent",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": ["read", "docs"]
  }
}
```

完整字段、`extensions.lock.json`、构建脚本（`scripts/build_package.py`）、`release.json` 格式、镜像发布与收录说明见 [打包与发布](./authoring.md)。

## 发布与镜像

- 推送 `<name>-v<version>` 标签后，GitHub Actions **Build agent package** 发布 GitHub Release，并把 ZIP 与 `release.json` 同步到 `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`。
- 每个文件都校验 SHA-256 与长度；所有 ZIP 通过公网回读校验后才发布清单；同版本内容不可变。
- 补发历史版本或重试镜像：Actions 中选择 **Build agent package → Run workflow**，分支 `main`，填写 `mirror_tag`（如 `rpi-devflow-v0.1.0`）。
- 官网收录：仓库添加 `rpi-package` topic，默认分支提供 `rpi-package.catalog.json`（中英文简介非空），见 [如何收录](/ecosystem/submit)。

## 与其他资源类型的关系

| 概念 | 内容 | 安装方式 | 使用位置 |
| --- | --- | --- | --- |
| Agent Package | 主包：指令、技能、命令、可选扩展的组合 | `rpi install NAME --kind package` / `rpi package install NAME` | rpi 会话、WorkrPi 资源配置、`rpi run package` |
| Skill | 单个 `SKILL.md` 技能目录 | `rpi install NAME --kind skill --version 0.1.7` / `rpi import skill` | 会话中自动/显式调用 |
| Extension | Rust `cdylib`，增加工具/命令/Provider/服务 | `rpi install NAME --kind extension` | 全局预编译扩展 |
| WorkrPi 桌面插件 | TAR 归档：桌面界面贡献 + 可选资源 | WorkrPi 导入 TAR / `rpi-work install ./plugin.tar` | WorkrPi 桌面工作台 |

## 相关阅读

- [打包与发布](./authoring.md)
- [rpi 资源管理](/rpi/resources)
- [技能](/skills/)：官方技能库与领域包
- [扩展目录](/extensions/)：Package 可携带的官方扩展
- [如何收录](/ecosystem/submit)
- [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)
