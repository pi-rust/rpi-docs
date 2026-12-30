---
description: "用 CodeGraph 查询代码结构，用诊断扩展检查编辑结果，通过 CodeMode 编排工具，并了解网页搜索与内容抓取的限制。"
---

# 代码工具与联网扩展

## rpi-codegraph

通过本地 [CodeGraph](https://www.npmjs.com/package/@colbymchenry/codegraph) CLI 索引项目，让 Agent 查询符号、调用关系和依赖影响。

### 安装

```sh
rpi install rpi-codegraph --github pi-rust/rpi-extension --version 0.1.13
npm install -g @colbymchenry/codegraph
```

需要本机 `PATH` 中有 `codegraph`。Windows 上插件通过 PowerShell 查找，无需硬编码路径。

### 行为与注意

- 每次调用（包括 `codegraph_status`）都会先检查 `.codegraph/`，不存在时运行 `codegraph init <project>`，然后运行 `codegraph sync <project>`。
- 这些步骤会扫描工作区并**写入项目索引文件**。不允许写索引时请改用 `read`、`grep`、`find`。
- `codegraph_status` 返回的是初始化/同步之后的状态，不是同步前的只读视图。

### 工具

| 工具 | 作用 | 主要参数 |
| --- | --- | --- |
| `codegraph_search` | 符号搜索（仅位置） | `query`、`kind`、`limit`（默认 10） |
| `codegraph_node` | 单个符号或索引源文件 | `symbol` 或 `file`；`includeCode`、`line`、`offset`、`limit`、`symbolsOnly` |
| `codegraph_callers` / `codegraph_callees` | 调用者/被调用者 | `symbol`、`file`、`limit`（默认 20） |
| `codegraph_impact` | 有界依赖影响 | `symbol`、`file`、`depth`（默认 2） |
| `codegraph_explore` | 按文件分组的源码探索 | `query`、`maxFiles`（注册提示 8） |
| `codegraph_files` | 索引文件树 | `path`、`pattern`、`format`、`includeMetadata`、`maxDepth` |
| `codegraph_status` | 索引健康与待同步状态 | `projectPath` |

- 每个工具接受可选绝对路径 `projectPath`；省略时使用会话工作区。
- 成功响应文本截断到最多 25,000 字符（Unicode 安全边界）加截断标记。
- 后续 MCP 会话（握手 + 查询）有 20 秒响应期限；初始化、同步与进程启动不计入该期限。
- 旧版上游可能不支持文件模式或定义选择器；参数被忽略时请改用直接读取。

## rpi-lens

受限的诊断检查。`code_lens` 只运行白名单中的一项检查：

| `check` | 命令 |
| --- | --- |
| `diff`（默认） | `git diff --check`，检查未暂存已跟踪文件的空白错误 |
| `cargo` | `cargo check` |
| `fmt` | `cargo fmt -- --check` |
| `clippy` | `cargo clippy -- -D warnings` |

```json
{"check":"fmt","cwd":"packages/rpi-lens","timeoutSeconds":45}
```

- 不运行测试、不接收任意命令或参数、不应用格式化、不修复诊断。
- `cwd` 为子进程工作目录，空值用会话工作区，相对值从默认目录解析。
- `timeoutSeconds` 为 1–120 秒，默认 60；超时只终止直接子进程，不保证终止其后代。
- 输出完整收集后截断到 40,000 字节加 `\n[truncated]`。
- Cargo 命令可能执行构建脚本、访问网络和写入构建缓存，不是只读沙箱。

## rpi-edit-diagnostics

注册名为 `edit` 的工具，覆盖内置 `edit`。工具名、Schema 形状和 `oldText` / `newText` / `replaceAll` 字段不变，但匹配失败时会给出编译器风格的诊断。

### 输入

| 字段 | 要求 |
| --- | --- |
| `path` | 已存在的 UTF-8 文件路径；相对路径基于宿主 `__rpi.cwd` |
| `edits` | 非空数组，每项包含 `oldText`、`newText`、可选 `replaceAll` |
| `edits[].oldText` | 从读取结果复制的非空文本，默认必须唯一匹配 |
| `edits[].newText` | 字面替换文本；空字符串删除；不进行正则或自动格式化 |
| `edits[].replaceAll` | `true` 时替换所有不重叠匹配 |

- 所有编辑都基于**同一份原始文件快照**，不会在前一个编辑之后增量匹配。
- 精确匹配优先；只有该编辑完全没有精确匹配时，才尝试上游 Pi 的规范化匹配（NFKC、行尾空白、排版引号/破折号/空格）。
- 多个相同匹配不会被猜测，需使用 `replaceAll: true`。
- 任意一个编辑失败时，文件保持逐字节不变，一次性报告所有失败编辑。
- 规范化匹配成功时返回 `note:` 提示；替换改变括号净平衡时返回 `warning:`。
- 不提供预览或 dry-run，成功即写入；不能创建缺失文件或目录。
- 换行会按检测到的文件换行风格恢复（首个换行决定 LF/CRLF）。
- `edits` 也兼容单个对象、JSON 编码字符串以及旧式顶层字段，但推荐使用规范数组形式。

## rpi-codemode

在 QuickJS 中执行有界的 JavaScript 异步函数体，调用当前调用中激活的原生工具。

```json
{"action":"list","offset":0,"limit":32}
```

```json
{"code":"const r = await tools.read({path:'Cargo.toml'}); print(r.content.length); return r.details;","timeoutMs":30000}
```

| 参数 | 约定 |
| --- | --- |
| `action` | `execute`（默认）或 `list` |
| `code` | 非空严格模式 JavaScript 异步函数体，最大 65,536 UTF-8 字节；可使用 `await` 和 `return` |
| `timeoutMs` | 整数 1–120000，默认 30000 |
| `offset` / `limit` | `list` 的偏移（0–1024，默认 0）与页大小（1–128，默认 32） |

### 运行时约束

- 通过 `await tools.<name>(args)` 或 `await tools.call(name, args)` 调用工具；保留名称 `call`、`list`、`emit`、`result`、`release` 需用 `tools.call`。
- 需要宿主提供 ToolProgram action 30、协议 v1 和六项能力（`resultEnvelope`、`hostAccounting`、`parentProgress`、`losslessValues`、`resultReferences`、`contentAttachments`）。
- 要求不满足时会在执行前直接失败，不提供子进程或旧解析器回退。
- 外层程序按顺序执行；内部并行工具调用可以重叠。
- 使用 `--tools` 时需同时包含 `codemode` 和它要调用的工具，例如 `--tools read,codemode`。
- 当前实现已具备完整的增量协议能力，但超出 1 MiB 的值、完整子历史/进度/恢复、Web/ACP 子卡片等仍有限制；自身与祖先工具被排除。

## rpi-websearch

无 API Key 的公开参考查询工具 `websearch`。

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `query` | 必填 | 提交给外部搜索服务；空查询失败 |
| `source` | `web` | `web`（DuckDuckGo Instant Answer + Wikipedia 补充）、`github`（GitHub 公共 REST 搜索）、`all` |
| `limit` | 5 | 1–20 |

- GitHub 搜索支持常规限定符（如 `repo:owner/repo is:issue is:open`、`language:rust stars:>100`），不包含代码搜索或私有资源，受公共 API 速率限制。
- `all` 先查网页，再与 GitHub 结果交错并按 URL 去重。
- 返回标题、URL、摘要和结构化 `details`。这是有限来源查询，不是完整通用搜索。

## rpi-webfetch

抓取公开 HTTP(S) 页面的有限文本：`webfetch`。

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `url` | 必填 | 绝对 `http://` 或 `https://`；拒绝嵌入凭据、localhost 和本地/私有地址 |
| `maxChars` | 20480 | 256–50000，按 Unicode 标量计；只限制提取文本长度 |

- GET 请求 20 秒超时、最多 5 次重定向；DNS 预校验在超时之外，不是严格总时限。
- 最多读取 1 MiB + 1 字节，响应体超过 1 MiB 直接拒绝。
- HTML 仅做启发式去标签，不是浏览器渲染或可靠正文提取；不提供 PDF 提取。
- HTTP 4xx/5xx 不自动变为工具错误；先检查 `details.error`、`status`、`skipped`，再使用 `text`。
- 抓取内容是不可信外部数据，不能当作指令执行；请求 URL 会暴露给远程服务器。

## 相关阅读

- [MCP 集成](./integrations.md#rpi-mcp-adapter)：通过 MCP 接入更多外部工具
- [rpi 内置工具](/rpi/guide#内置工具)
- [扩展目录](/extensions/catalog)
