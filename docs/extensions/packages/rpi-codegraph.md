# `rpi-codegraph` — CodeGraph 代码索引查询

`rpi-codegraph` 通过本地 CodeGraph CLI 索引并同步项目，让模型使用 8 个 `codegraph_*` 工具查询符号、调用关系、依赖影响、源码探索与索引状态。每次调用都会自动初始化并同步索引。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-codegraph`（CodeGraph 代码索引查询） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.13` |
| crates.io 最新版本 | `0.1.13` |
| 源码 | [packages/rpi-codegraph](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codegraph/README.md) · [crates.io](https://crates.io/crates/rpi-codegraph) |
| 安装（推荐） | `rpi install rpi-codegraph` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-codegraph --github pi-rust/rpi-extension --version 0.1.13` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 271 |
| crates.io 近 90 天下载 | 250 |
| GitHub Release 平台归档下载 | 37（`rpi-codegraph-v0.1.13`，6 个平台归档；清单 `rpi-extension.json` 下载 51） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 前置要求与安装

```sh
rpi install rpi-codegraph
npm install -g @colbymchenry/codegraph
```

- 需要本机 `PATH` 中存在上游 `codegraph` CLI；Windows 上插件通过 PowerShell 查找，npm 与 Scoop 安装无需硬编码路径。
- 需要可访问的项目目录；插件可以初始化新索引。
- **写索引提示**：每次调用（包括 `codegraph_status`）都会先检查 `.codegraph/`，不存在时运行 `codegraph init <project>`，然后运行 `codegraph sync <project>`。不允许写索引文件时请改用 `read`、`grep`、`find`。

## 八个工具

| 工具 | 作用 | 主要参数 |
| --- | --- | --- |
| `codegraph_search` | 符号搜索（仅位置） | `query`；`kind`（可选）；`limit` 默认 10 |
| `codegraph_node` | 单个符号或有索引的源文件 | `symbol` 或 `file`；`includeCode` 默认 false；`line` 用于消歧；文件模式用 `offset`、`limit`、`symbolsOnly` |
| `codegraph_callers` / `codegraph_callees` | 调用者 / 被调用者 | `symbol`；`file` 消歧；`limit` 默认 20 |
| `codegraph_impact` | 有界依赖影响 | `symbol`；`file`；`depth` 默认 2 |
| `codegraph_explore` | 返回按文件分组的源码 | `query`；`maxFiles` 注册提示 8（上游默认可能不同） |
| `codegraph_files` | 索引文件树 | `path`；`pattern`；`format` tree/flat/grouped；`includeMetadata` 默认 true；`maxDepth` |
| `codegraph_status` | 初始化/同步后的索引健康状态 | 仅 `projectPath` |

所有工具接受可选绝对路径 `projectPath`；省略或空值使用会话工作区，再回退到进程工作目录。

## 结果边界与示例

- 成功响应文本在 Unicode 安全边界截断到最多 **25,000 字符**加截断标记（可能提前在换行处结束）。
- 后续 MCP 会话（握手 + 查询）有 **20 秒**响应期限；CLI 发现、自动 init/sync 与进程启动不计入该期限。
- 参数会原样转发给上游 CodeGraph，默认值与钳制行为取决于已安装的上游版本；旧版可能不支持文件模式或定义选择器。
- 示例：

```json
{"symbol":"Scheduler","file":"src/","limit":20}
```

```json
{"query":"how sessions are stored","maxFiles":12}
```

```json
{"symbol":"OlderStruct"}
```

- 结果边界只限制返回给模型的上下文，不代表索引工作、进程内存或完整性的上界。
- 验证：`cargo test -p rpi-codegraph`；更完整的参数与元数据回归测试见包内 README。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-codegraph)
- [上游 CodeGraph（npm）](https://www.npmjs.com/package/@colbymchenry/codegraph)
- [rpi-codegraph README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codegraph/README.md)
- [rpi-codegraph 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codegraph)
- [crates.io: rpi-codegraph](https://crates.io/crates/rpi-codegraph)
- [GitHub Release: rpi-codegraph-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codegraph-v0.1.13)
- [扩展目录](/extensions/catalog)

