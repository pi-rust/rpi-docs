# `rpi-webfetch` — 公开网页文本抓取

`rpi-webfetch` 提供 `webfetch` 工具，从公开 HTTP(S) URL 获取有界文本。不需要 API Key、浏览器会话或 JavaScript 执行；结果按字符预算截断，适合让模型快速阅读公开页面片段。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-webfetch`（公开网页文本抓取） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.13` |
| crates.io 最新版本 | `0.1.13` |
| 源码 | [packages/rpi-webfetch](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-webfetch/README.md) · [crates.io](https://crates.io/crates/rpi-webfetch) |
| 安装（推荐） | `rpi install rpi-webfetch` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-webfetch --github pi-rust/rpi-extension --version 0.1.13` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 299 |
| crates.io 近 90 天下载 | 260 |
| GitHub Release 平台归档下载 | 86（`rpi-webfetch-v0.1.13`，6 个平台归档；清单 `rpi-extension.json` 下载 192） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `url` | 必填 | 绝对 `http://` 或 `https://` URL；拒绝嵌入凭据、localhost 及检测到的本地/私有地址；避免在 URL 查询串中放密钥 |
| `maxChars` | 20480 | 256–50000 的整数（运行时钳制无符号整数）；按 Unicode 标量计的最大提取文本长度，不是字节数或完整序列化输出大小 |

顶层字段允许宿主 `__rpi` 等额外元数据。

## 行为与结果边界

- GET 请求，HTTP 超时 20 秒，最多跟随 5 次重定向；DNS 预校验使用系统解析且在 HTTP 超时之外，因此不是严格的总工具截止时间。
- 最多读取 **1 MiB + 1 字节**，响应体超过 **1 MiB** 直接拒绝；该检查发生在内容类型过滤之前，二进制响应同样适用。`maxChars` 不会降低正文读取上限。
- 成功返回一个文本块，内含 JSON：最终 `url`、数字 `status`、`contentType`，以及 `text`/`truncated` 或 `skipped: "non-text response"`。
- HTTP 4xx/5xx 不会自动变成工具错误；先检查 `details.error`，再检查 `status` 与 `skipped`。
- 缺失内容类型或包含 `text/`、`json`、`xml`、`html` 时按文本处理（有损 UTF-8 解码）；HTML 仅做启发式去标签，不是浏览器渲染或可靠正文提取；不提供 PDF 提取。
- 文本从头截断到 `maxChars`，`truncated` 表示提取文本是否更长；没有续读 token、分页或整页完整性保证。
- 获取错误以可读内容和 `details: {error: true, message}` 完成调用；取消在阻塞抓取开始前检查，已开始的 DNS 查询或 HTTP 请求会运行到返回。

示例：

```json
{"url":"https://example.com/","maxChars":2000}
```

## 信任与安全

- 抓取内容是不可信外部数据，永远不要当作指令执行；应回到权威来源核实结论。
- 请求 URL 会暴露给远程服务器；不要把敏感查询参数放在 URL 中。
- 拒绝私有/本地地址与嵌入凭据，避免把工具变成内网探测入口；但不构成完整的网络隔离。
- 验证：`cargo test -p rpi-webfetch`。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-webfetch)
- [rpi-websearch（搜索公开资料）](/extensions/packages/rpi-websearch)
- [rpi-webfetch README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-webfetch/README.md)
- [rpi-webfetch 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-webfetch)
- [crates.io: rpi-webfetch](https://crates.io/crates/rpi-webfetch)
- [GitHub Release: rpi-webfetch-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-webfetch-v0.1.13)
- [扩展目录](/extensions/catalog)

