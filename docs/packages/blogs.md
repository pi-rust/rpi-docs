---
description: "安装 blogs 写作包，调用 review 命令审阅 Markdown 文章，核对默认技能、按需技能和原生扩展。"
---

# blogs 博客写作包

`blogs` 是一个用于博客写作、内容规划和审稿的 Agent 集合包。资源来自相邻 `blogs` 项目的固定提交（`36ac7055fd7489db2aae17d1e1fc41ddec51fd54`），沿用同一套写作和验收流程；`review` 入口把审稿指令接到原有写作路由和审稿方法。

## 安装与使用

发行版支持 Apple Silicon macOS 和 Windows x64。请先在文章项目目录中打开终端。

```sh
rpi package install blogs --version 0.1.0
```

如果 GitHub 下载超时，可改用该版本的官方镜像清单。

```sh
rpi package install blogs --manifest https://assets.bigfisharc.cn/rpi-package/releases/blogs-v0.1.0/release.json
```

网络较慢时，也可从 [blogs-v0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/blogs-v0.1.0) 单独下载 `release.json` 和匹配平台的 ZIP。将这两个文件原名放入空目录，在该目录执行 `python3 -m http.server 8000 --bind 127.0.0.1`。在项目终端执行 `rpi package install blogs --manifest http://127.0.0.1:8000/release.json`，安装成功后关闭本地服务。

安装成功后检查并启动 JSONL RPC 会话。

```sh
rpi package inspect blogs --scope global
rpi run package blogs
```

或在 WorkrPi 资源配置中选择主包 `blogs` 与所需技能。

审稿命令：

```sh
python3 /path/to/rpi-package/scripts/package_command.py \
  --rpi /path/to/demo/rpi blogs review \
  --args '{"path":"content/blog/ddd-architecture.md"}'
```

创作和验收所需的文章、Zola 站点、项目脚本以及用户自己的 MCP 配置由工作区与运行环境提供。

## 包内容

| 路径 | 内容 |
| --- | --- |
| `instructions/SYSTEM.md` | 原项目 `.rpi/SYSTEM.md`，逐字节保留 |
| `skills/` | 11 个默认 Skills，含 `write-router` 的 6 个按需题材模式及配套文件 |
| `optional-skills/` | 13 个按需 Skills 及配套文件 |
| `extensions.lock.json` | 4 个扩展的正式版本、归档和库文件校验值 |
| `extensions/` | 构建时按目标平台装入的原生库 |
| `commands/review.md` | 把 `review` 指令接到原有博客审稿流程 |

预构建扩展包括 `rpi-mcp-adapter`、`rpi-voice`、`rpi-webfetch`、`rpi-websearch`。新版 MCP adapter 的工具名为 `mcp_list`、`mcp_call`、`mcp_resource`、`mcp_request`。`skills/.ignore` 保留 `skills/README.md` 的索引用途，使精确发现只注册实际 Skills。

| 配置 | 内容 |
| --- | --- |
| 工具 | `read`、`bash`、`edit`、`write`、`docs`、`websearch`、`webfetch`、`mcp_list`、`mcp_call`、`mcp_resource`、`mcp_request` |
| 命令 | `review`（`path` 字符串参数） |
| 发布 | 推送 `blogs-v0.1.0` 标签触发 GitHub Release；产出发行清单与 Apple Silicon macOS、Windows x64 两份 ZIP |

## 本地验证

```sh
python3 scripts/build_package.py blogs --out dist
python3 scripts/smoke_blogs.py \
  --rpi /path/to/rpi \
  --blogs /path/to/blogs
```

`smoke_blogs.py` 会逐字节核对归档中的 Skills 和系统提示词，校验 4 个平台扩展的 SHA-256，并通过本机 HTTP 安装、使用测试模型驱动宿主读取已安装的写作路由与审稿规则，同时验证会话恢复。

## 相关阅读

- [技能目录：blogs 领域](/skills/catalog#blogs)
- [rpi-package 打包与发布](./authoring.md)
