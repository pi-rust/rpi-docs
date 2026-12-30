---
description: "安装 rpi-help 生态帮助助手，通过包内命令和离线资料查询 rpi、SDK、扩展、WorkrPi 及其发布流程。"
---

# rpi-help 生态帮助助手

`rpi-help` 回答关于 rpi 生态的使用、开发、发布与排障问题：

- rpi 与 SDK
- 原生扩展（rpi-extension）
- Agent Package 与 Skill
- WorkrPi 桌面和移动端
- 节点与桌面插件

包内保存了官方文档、技能资料、工具目录、插件清单，以及指向固定提交的源码索引，因此可以离线查阅。运行时使用宿主的 `read`、`docs` 和 `bash` 工具；发行包是通用 ZIP，不绑定特定平台。

## 安装与运行

```sh
rpi package install rpi-help --version 0.1.0
```

如果 GitHub 下载超时，可改用该版本的官方镜像清单。

```sh
rpi package install rpi-help --manifest https://assets.bigfisharc.cn/rpi-package/releases/rpi-help-v0.1.0/release.json
```

安装完成后切换到要查看的工作区，检查并运行包。

```sh
rpi package inspect rpi-help --scope global
rpi run package rpi-help
```

`rpi run package` 提供 JSONL RPC。客户端可以直接聊天提问，或调用包内命令：

```text
/rpi-help {"question":"WorkrPi 在哪里管理桌面插件？"}
```

用仓库内终端客户端体验：

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"如何检查一个扩展已被会话加载？"}'
```

在 WorkrPi 中，可在资源配置里选择主包 `rpi-help`，再开始新会话提问。

## 包内容

```text
packages/rpi-help/
├── rpi-package.json              # Agent 清单：指令、工具和命令
├── rpi-package.catalog.json      # 官网目录收录信息
├── instructions/SYSTEM.md        # 常驻指令
├── commands/rpi-help.md          # /rpi-help 提示词模板
└── skills/rpi-help/
    ├── SKILL.md
    └── references/
        ├── SOURCES.md            # 源码与资料索引
        ├── HELP.md               # 帮助资料
        └── TOOLS.md              # 工具目录
```

| 配置 | 内容 |
| --- | --- |
| 工具 | `read`、`docs`、`bash` |
| 命令 | `rpi-help`（`question` 字符串参数，默认空） |
| 版本 | `0.1.0` |

## 维护资料

包内保存的是上游仓库快照。更新步骤：

1. 更新上游 checkout 的 `origin/main`。
2. 运行同步脚本，读取 Git 对象并更新 `references/upstream` 和各仓库索引：

```sh
python3 scripts/sync_help_reference.py --workspace /path/to/rpi-projects
```

构建直接使用仓库中已保存的快照。资料清单见 [SOURCES.md](https://github.com/pi-rust/rpi-package/blob/main/packages/rpi-help/skills/rpi-help/references/SOURCES.md)。

## 构建与发布

开发时从 `rpi-package` 仓库根目录导入本地版本，或单独运行打包命令。

```sh
rpi import package rpi-help --path ./packages/rpi-help --scope global --version 0.1.0
```

```sh
python3 scripts/build_package.py rpi-help --out dist/rpi-help
```
