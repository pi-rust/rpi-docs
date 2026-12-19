# `rpi-codemode` — Code Mode（受限 JavaScript 编排工具）

`rpi-codemode` 在当前调用的工具目录上执行有界的 JavaScript 异步函数体：QuickJS 运行在扩展内部，通过宿主 ToolProgram 桥调用原生工具，用代码组合多步探索、并行读取与结构化汇总。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-codemode`（Code Mode（受限 JavaScript 编排工具）） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.21` |
| crates.io 最新版本 | `0.1.21` |
| 源码 | [packages/rpi-codemode](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codemode/README.md) · [crates.io](https://crates.io/crates/rpi-codemode) |
| 安装（推荐） | `rpi install rpi-codemode` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-codemode --github pi-rust/rpi-extension --version 0.1.21` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 127 |
| crates.io 近 90 天下载 | 127 |
| GitHub Release 平台归档下载 | 34（`rpi-codemode-v0.1.21`，6 个平台归档；清单 `rpi-extension.json` 下载 43） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数与动作

| 参数 | 约定 |
| --- | --- |
| `action` | `execute`（默认）或 `list` |
| `code` | 非空严格模式 JavaScript 异步函数体，可使用 `await` 与 `return`；最大 65,536 UTF-8 字节 |
| `timeoutMs` | 严格整数 1–120000，默认 30000；执行计时包含工具目录发现 |
| `offset` | `list` 偏移 0–1024，默认 0 |
| `limit` | `list` 页大小 1–128，默认 32 |

`list` 返回 `{protocolVersion:1, capabilities:{...}, tools:[{name, description, parameters}], nextOffset}`：目录覆盖当前调用有效的工具，排除自身与祖先工具；`nextOffset` 为 `null` 时结束。

## Guest API 与执行模型

```js
const [a, b] = await Promise.all([
  tools.read({ path: 'Cargo.toml' }),
  tools.read({ path: 'packages/rpi-codemode/Cargo.toml' })
]);
return { a: a.content, b: b.content };
```

- `await tools.<name>(args)` 或 `await tools.call(name, args)` 调用原生工具，参数必须是 JSON 对象。名称与辅助函数冲突（`call`、`list`、`emit`、`result`、`release`）时使用 `tools.call`。
- `tools.list()` 返回当前冻结目录的新 JSON 副本，每次执行期间目录跟随宿主批次边界并冻结。
- `tools.result(nativeResultOrErrorResult)` 精确选择单个原生结果（包括权威 `isError`），不注入 Code Mode 摘要；`tools.emit(...)` 选择内联文本/图片块或大型回执；`tools.release(nativeResult)` 释放大型回执。
- `print`、`console.log/info/warn/error` 每程序共享 256 条 / 64 KiB UTF-8 预算；超限会使程序失败。非字符串值序列化为 JSON，可能抛错。
- 环境不提供文件系统、网络、进程、`require`、定时器、模块加载器或环境变量；只能通过已激活的原生工具获得能力。
- 最多同时启动 8 个独立调用；超出请分批。不要并行执行相互冲突的写操作。

## 结果封套与大小边界

- 普通内联结果使用 `{"$rpiToolResult":1, "isError":false, "result":{...}, "terminate":false}` 封套：`result` 包含 `content` 与 `details`（status、result、error、logs、calls、durationMs、terminate、isError），顶层还有 `terminate`；示例中的 `...` 表示按实际字段展开。
- 最终封套上限 **1 MiB**（含框架）；超限会压缩为 Done 错误封套，而不是截断成成功。
- 非终态原生结果 ≤1 MiB 会物化为可变 guest 对象；>1 MiB 变为冻结的惰性回执（私有 WeakMap 标识来源），首次字段检查会分块读取并在 32 MiB guest 堆内解析并深冻结。
- 终态子结果无论大小都由宿主附加原始回执，并在 JS 恢复前取消和释放其他调用。
- 内联生成/发送/小型精确结果限制为 **128 块 / 1 MiB**，另有独立的 1 MiB 最终封套限制。
- `tools.result(...)`、`tools.emit(...)` 只允许一次一致选择；重复、伪造或冲突选择会失败，且即使被 `try/catch` 捕获也保持粘性错误。

## 宿主要求与兼容性

- 要求宿主提供 ToolProgram action **30**、协议 v1，并将六项能力设为整数 1：`resultEnvelope`、`hostAccounting`、`parentProgress`、`losslessValues`、`resultReferences`、`contentAttachments`。
- 宿主缺失、版本不匹配或能力缺失会在 guest 执行或返回 `list` 之前失败；没有直接调用、子进程或旧解析器回退。
- 桥接使用宿主注入的每次调用 `runtimeHandle` 与 `runtimeKey` 认证；注册时设置 `x-rpi-execution-mode: sequential` 与 `x-rpi-result-envelope: 1`，外层程序需要顺序准入。
- 使用 `--tools` 时同时包含 `codemode` 与它要调用的工具，例如 `--tools read,codemode`。
- 已在 macOS arm64 与 Windows 原生宿主上完成协议与封套烟雾验证；超过 1 MiB 的值、完整子历史/进度/恢复、Web/ACP 子卡片等仍有已知限制。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-codemode)
- [扩展编写指南（宿主能力检测）](/extensions/authoring)
- [rpi-workflow（版本化工作流）](/extensions/packages/rpi-workflow)
- [rpi-codemode README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-codemode/README.md)
- [rpi-codemode 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-codemode)
- [crates.io: rpi-codemode](https://crates.io/crates/rpi-codemode)
- [GitHub Release: rpi-codemode-v0.1.21](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-codemode-v0.1.21)
- [扩展目录](/extensions/catalog)

