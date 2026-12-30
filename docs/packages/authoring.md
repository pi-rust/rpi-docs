---
description: "编写 rpi-package.json，组织技能和提示词，锁定可选扩展，构建 ZIP 并用发行清单验证安装。"
---

# Agent Package 打包与发布

`rpi-package` 仓库中每个 `packages/<name>/` 是一个独立发布的 Agent。本页说明包清单、资源布局、构建脚本、发行清单与镜像发布流程。

## 目录结构

```text
packages/<name>/
├── rpi-package.json            # 包清单（必需）
├── rpi-package.catalog.json    # 官网目录收录信息
├── instructions/               # 常驻指令（SYSTEM.md 等）
├── skills/                     # 默认技能
├── optional-skills/            # 按需技能（可选）
├── commands/                   # 提示词命令模板
├── extensions.lock.json        # 可选：精确锁定并随包分发原生扩展
└── extensions/                 # 构建时按平台装入扩展库（构建产物）
```

构建脚本会把 `instructions/`、`skills/`、`optional-skills/`、`commands/` 下的所有普通文件打进 ZIP；拒绝符号链接、路径穿越和缺失的必需文件。

## `rpi-package.json`

```json
{
  "schema_version": 1,
  "name": "rpi-devflow",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": [
      "read", "bash", "edit", "write", "docs",
      "ask_user", "plan_mode_start", "plan_mode_complete", "delegate_task"
    ]
  },
  "commands": {
    "om": {
      "description": "通过对话澄清开发任务，规划、并行执行并验收",
      "kind": "prompt",
      "template": "commands/om.md",
      "args": {
        "task": { "type": "string" }
      }
    }
  }
}
```

| 字段 | 说明 |
| --- | --- |
| `schema_version` | 固定为 `1` |
| `name` | 小写字母开头，允许小写字母、数字、下划线和连字符，最长 64 字符；与目录名一致 |
| `version` | 语义化版本，例如 `0.1.0` 或 `0.1.0-preview` |
| `agent.instructions` | 包内指令文件相对路径列表 |
| `agent.tools` | 该 Agent 使用/允许的工具名列表 |
| `commands` | 提示词命令映射；键是命令名，值包含 `description`、`kind: "prompt"`、`template` 路径和 `args` 参数定义 |

命令模板是 Markdown 文本，使用 <code v-pre>{{参数名}}</code> 占位符，例如 `commands/om.md` 中的 <code v-pre>{{task}}</code>。

## 目录收录文件 `rpi-package.catalog.json`

```json
{
  "name": "rpi-devflow",
  "nameEn": "rpi DevFlow",
  "description": "用于协作开发的 Agent 包，先通过对话澄清需求，再规划任务、并行委派并按证据验收。",
  "descriptionEn": "A collaborative development agent package that clarifies requirements in chat, plans work, delegates in parallel, and verifies the results against acceptance criteria."
}
```

- `description`（中文简介）与 `descriptionEn`（英文简介）必须是非空字符串。
- `nameEn` 可选，用于英文显示名称。
- 单包仓库也可以把该文件放在仓库根目录。详见 [如何收录](/ecosystem/submit)。

## 可选：随包分发原生扩展

`extensions.lock.json` 锁定本包需要的扩展、精确版本和平台归档：

```json
{
  "targets": ["aarch64-apple-darwin", "x86_64-pc-windows-msvc"],
  "extensions": [
    {
      "name": "rpi-ask-user",
      "version": "0.1.12",
      "repository": "pi-rust/rpi-extension",
      "targets": {
        "aarch64-apple-darwin": {
          "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-ask-user-v0.1.12/rpi-ask-user-0.1.12-aarch64-apple-darwin.tar.gz",
          "sha256": "<archive sha256>",
          "size": 596888,
          "format": "tar.gz",
          "library": {
            "path": "librpi_ask_user.dylib",
            "sha256": "<library sha256>"
          }
        },
        "x86_64-pc-windows-msvc": {
          "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-ask-user-v0.1.12/rpi-ask-user-0.1.12-x86_64-pc-windows-msvc.zip",
          "sha256": "<archive sha256>",
          "size": 1441358,
          "format": "zip",
          "library": {
            "path": "rpi_ask_user.dll",
            "sha256": "<library sha256>"
          }
        }
      }
    }
  ]
}
```

- 示例中 `<archive sha256>`、`<library sha256>`、`<zip sha256>` 等尖括号内容在真实清单里必须替换为对应的 64 位小写十六进制 SHA-256 值；`bytes` / `size` 是最终文件的精确字节数。
- 构建脚本当前支持 `aarch64-apple-darwin`（`.dylib`）和 `x86_64-pc-windows-msvc`（`.dll`）。
- 构建时下载归档，校验大小与 SHA-256，解压声明的库文件并校验库文件 SHA-256，再放入 ZIP 的 `extensions/<library.path>`。
- URL 必须严格匹配 `<repository>/releases/download/<name>-v<version>/<name>-<version>-<target>.<format>`。
- 有 `extensions.lock.json` 的包按平台生成多个 ZIP；没有锁定文件的纯资源包生成一个通用 ZIP。

## 构建

```sh
python3 scripts/build_package.py rpi-help --out dist/rpi-help
python3 scripts/build_package.py rpi-devflow --out dist/rpi-devflow
python3 scripts/build_package.py blogs --out dist
```

可选参数：

- `--target <triple>`：只构建指定平台（可重复）。
- `--tag <name>-v<version>`：要求发布标签与清单一致。

输出目录包含 `release.json` 和 ZIP 归档。`release.json` 示例（纯资源包）：

```json
{
  "schema_version": 1,
  "name": "rpi-help",
  "version": "0.1.0",
  "asset": "rpi-help-0.1.0.zip",
  "bytes": 123456,
  "sha256": "<zip sha256>"
}
```

带扩展的包使用 `targets` 映射，每个平台记录各自的 `asset`、`bytes`、`sha256`。

构建脚本会检查：文件名/版本格式、必需资源存在、无符号链接、ZIP 路径无重复、单文件不超过 64 MiB。

## 本地安装与验证

以 `rpi-help` 为例，在 `rpi-package` 仓库根目录中从源码导入。

```sh
rpi import package rpi-help --path ./packages/rpi-help --scope global --version 0.1.0
```

要测试发行归档，可改为在含 `release.json` 与 ZIP 的构建目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，再在另一终端安装。

```sh
rpi package install rpi-help --manifest http://127.0.0.1:8000/release.json
```

用 `rpi package inspect rpi-help --scope global` 检查结果。完成后关闭本地服务。

仓库提供终端 RPC 客户端 `scripts/package_command.py` 与冒烟脚本（如 `scripts/smoke_blogs.py`）。测试模型驱动的端到端验证时使用隔离的临时项目和会话，不要调用真实付费模型。

## 发布与国内镜像

推送 `<name>-v<version>` 标签后，GitHub Actions 的 **Build agent package**：

1. 构建并发布 GitHub Release；
2. 把已发布的 ZIP 和 `release.json` 同步到 `https://assets.bigfisharc.cn/rpi-package/releases/<tag>/`；
3. 逐个核对文件大小与 SHA-256，所有 ZIP 通过公网回读校验后才发布清单；
4. 同一版本已有文件只能复用，内容不一致时任务失败。

补发历史版本或重试镜像：在 Actions 中选择 **Build agent package → Run workflow**，分支选 `main`，填写 `mirror_tag`（例如 `rpi-devflow-v0.1.0`）。此时忽略 `package`，不会重新构建、打标签或改写 GitHub Release。留空 `mirror_tag` 则按原流程构建指定包。

镜像 Secrets：`RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY`、`RPI_RUSTFS_SECRET_KEY`；公网校验地址可用 `RPI_CDN_BASE_URL` 覆盖。

发布后按包名安装：

```sh
rpi package install NAME
```

## 相关阅读

- [Agent Package 概览](./index.md)
- [rpi 资源管理](/rpi/resources)
- [如何收录](/ecosystem/submit)
- [官方 Package：rpi-help](./rpi-help.md) · [rpi-devflow](./rpi-devflow.md) · [blogs](./blogs.md)
