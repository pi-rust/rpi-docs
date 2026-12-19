# Agent Packages

Agent Package 是一个独立发布的完整 Agent：把常驻指令、技能（Skills）、提示词命令和可选的预构建原生扩展打成一个包。安装后，宿主从包中读取这些资源；会话按包名、版本和工作目录保存。启动时的当前目录就是工作区。

[`rpi-package` 仓库](https://github.com/pi-rust/rpi-package) · [官方包目录](#官方-package) · [打包与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 官方 Package

| 包 | 说明 | 文档 |
| --- | --- | --- |
| `rpi-help` | rpi 生态帮助助手：离线查阅官方文档、技能、源码索引与工具目录，解答 CLI、扩展、Package、技能、WorkrPi 和插件问题 | [rpi-help](./rpi-help.md) |
| `rpi-devflow` | 协作开发工作流：澄清需求 → 只读规划 → 并行委派 → 按证据验收 | [rpi-devflow](./rpi-devflow.md) |
| `blogs` | 博客写作、内容规划与审稿的 Agent 集合包，含写作技能、审稿命令和 4 个预构建扩展 | [blogs](./blogs.md) |
| `blog-writer` | 商业产品「博客写作助手」：独立客户端、WorkrPi 写作面板与原生 Package | [blog-writer](./blog-writer.md) |

## 安装 Package

```sh
# 从已发布版本安装（默认全局作用域）
rpi install NAME --kind package
rpi package install NAME

# 指定版本或发行清单
rpi package install NAME --version 0.1.0
rpi package install NAME --manifest https://example.com/release.json

# 从本地源码安装
rpi package install rpi-help --path "$PWD/packages/rpi-help" --scope global --version 0.1.0
```

管理已安装的 Package：

```sh
rpi package list --scope global
rpi package inspect NAME --scope global
rpi package update NAME --scope global
rpi package uninstall NAME --scope global
rpi package recover --scope global
```

`rpi install NAME` 不指定 `--kind` 时会同时查询 Package 和扩展；两者都有同名发布时用 `--kind package` 或 `--kind extension` 指定。

## 运行 Package

### WorkrPi

在 WorkrPi 的「设置 → 集成 → 资源配置」中，为项目默认配置或会话配置选择：

- **主包**：已安装的 Agent Package
- **常驻指令**：包内指令文件（例如 `instructions/SYSTEM.md`）
- **技能与扩展**：按需勾选

保存并在新会话或已空闲会话中应用。也可以从「当前会话能力 → 查看已加载项」核对实际加载的包、技能、指令和工具。

### `rpi run package`

支持 Agent Package 的宿主提供 JSONL RPC：

```sh
rpi run package rpi-help
```

客户端可以通过聊天提问，或调用包内命令，例如：

```json
{"id":4,"type":"invoke_package_command","command":"rpi-help","args":{"question":"WorkrPi 在哪里管理桌面插件？"}}
```

仓库提供终端 RPC 客户端 `scripts/package_command.py`：

```sh
python3 scripts/package_command.py --rpi "$(command -v rpi)" rpi-help rpi-help \
  --args '{"question":"如何检查一个扩展已被会话加载？"}'
```

部分早期 rpi 版本的 `rpi run package` 使用固定资源配置，会拒绝规划模式切换工具集；此时可在目标项目目录启动普通 rpi 会话，加载已安装包并传入包指令（示例见 [rpi-devflow](./rpi-devflow.md)）。

## Package 与扩展、技能的区别

| 概念 | 内容 | 安装方式 |
| --- | --- | --- |
| Agent Package | 主包：指令、技能、提示词命令、可选扩展的组合 | `rpi install NAME --kind package` / `rpi package install` |
| Skill | 单个技能目录（`SKILL.md` + 资源） | `rpi skills install NAME` / `rpi import skill` |
| Extension | Rust `cdylib`，增加工具、供应商或服务入口 | `rpi install NAME` |

一个 Package 可以内置扩展（通过 `extensions.lock.json` 按平台装入预编译库），也可以只包含文本资源（通用 ZIP，无平台区分）。

## 相关阅读

- [rpi 资源管理](/rpi/resources)：安装、导入、快照与恢复
- [Agent Package 打包与发布](./authoring.md)
- [技能](/skills/)：按领域打包的技能库
- [扩展目录](/extensions/)：Package 可携带的官方扩展
- [如何收录](/ecosystem/submit)：把公开 Agent Package 收录到官网目录
