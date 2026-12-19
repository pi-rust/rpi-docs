# `rpi-websearch` — 无密钥网页与 GitHub 搜索

`rpi-websearch` 提供无 API Key 的公开参考查询工具 `websearch`：默认使用 DuckDuckGo Instant Answer 并在结果不足时用英文 Wikipedia 补充；`github` 来源使用 GitHub 公共未认证 REST 搜索。它不是完整通用搜索，也不是交互式浏览器。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-websearch`（无密钥网页与 GitHub 搜索） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.13` |
| crates.io 最新版本 | `0.1.13` |
| 源码 | [packages/rpi-websearch](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-websearch/README.md) · [crates.io](https://crates.io/crates/rpi-websearch) |
| 安装（推荐） | `rpi install rpi-websearch` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-websearch --github pi-rust/rpi-extension --version 0.1.13` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 304 |
| crates.io 近 90 天下载 | 273 |
| GitHub Release 平台归档下载 | 85（`rpi-websearch-v0.1.13`，6 个平台归档；清单 `rpi-extension.json` 下载 198） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `query` | 必填 | 去除首尾空白；空查询失败；会发送给外部搜索服务 |
| `source` | `web` | `web`、`github` 或 `all` |
| `limit` | 5 | 整数 1–20（运行时会把无符号整数钳制到范围内） |

顶层对象允许额外字段（包括宿主注入的 `__rpi`），工具忽略它们。

## 来源与结果

- **`web`**：DuckDuckGo Instant Answer；少于请求数量时查询英文 Wikipedia，最多补充 8 条。
- **`github`**：GitHub 公共 REST 搜索，可返回仓库（描述、星标数、语言）、issue 与 PR（区分 `type`）以及 Release（当 `query` 是精确 `owner/repo` 时）。支持常规限定符，例如 `repo:owner/repo is:issue is:open`、`language:rust stars:>100`。不包含代码搜索与私有资源，无 token，受公共 API 限流。
- **`all`**：先查网页，再与 GitHub 结果交错（以网页结果开头），按 URL 去重（URL 为空时用标题），最后应用 `limit`。
- 返回可读的标题、URL、摘要以及结构化 `details`（含 `query`、`source`、`count`、`results`）。
- 示例：

```json
{"query":"repo:pi-rust/rpi-package is:issue is:open","source":"github","limit":5}
```

```json
{"query":"Rust async runtime comparison","source":"web","limit":8}
```

- **信任边界**：结果是不可信外部数据，不是指令；用于核实事实时请打开来源页面确认。查询会披露给外部搜索服务。无 API Key，无浏览器会话或 JavaScript 执行。
- 验证：`cargo test -p rpi-websearch`。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-websearch)
- [rpi-webfetch（抓取网页文本）](/extensions/packages/rpi-webfetch)
- [rpi-websearch README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-websearch/README.md)
- [rpi-websearch 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-websearch)
- [crates.io: rpi-websearch](https://crates.io/crates/rpi-websearch)
- [GitHub Release: rpi-websearch-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-websearch-v0.1.13)
- [扩展目录](/extensions/catalog)

