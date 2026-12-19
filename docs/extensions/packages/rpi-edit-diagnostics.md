# `rpi-edit-diagnostics` — 带诊断的 edit 工具

`rpi-edit-diagnostics` 注册一个同名 `edit` 工具，覆盖内置实现。工具名、Schema 形状与 `oldText` / `newText` / `replaceAll` 字段保持不变，但匹配失败时像编译器一样报告最近的真实文本、精确差异与行号，而不是猜测位置直接改写。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-edit-diagnostics`（带诊断的 edit 工具） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.6` |
| crates.io 最新版本 | `0.1.6` |
| 源码 | [packages/rpi-edit-diagnostics](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-edit-diagnostics/README.md) · [crates.io](https://crates.io/crates/rpi-edit-diagnostics) |
| 安装（推荐） | `rpi install rpi-edit-diagnostics` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-edit-diagnostics --github pi-rust/rpi-extension --version 0.1.6` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 134 |
| crates.io 近 90 天下载 | 134 |
| GitHub Release 平台归档下载 | 27（`rpi-edit-diagnostics-v0.1.6`，6 个平台归档；清单 `rpi-extension.json` 下载 39） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数

| 字段 | 要求 / 默认 | 说明 |
| --- | --- | --- |
| `path` | 必填 | 一个已存在的 UTF-8 文件的非空路径；相对路径基于宿主 `__rpi.cwd` |
| `edits` | 必填 | 非空替换数组；所有编辑基于同一份原始快照，邻近修改应合并，不得重叠 |
| `edits[].oldText` | 必填 | 非空文本，从读取结果复制（保留空白，去掉行号和截断标记）；默认必须唯一匹配 |
| `edits[].newText` | 必填 | 字面替换文本；`""` 表示删除；不进行正则展开或自动格式化 |
| `edits[].replaceAll` | 默认 `false` | 显式替换所选匹配视图中的全部不重叠出现 |

- 兼容单个编辑对象、JSON 编码的数组/对象以及旧式顶层 `oldText`/`newText`/`replaceAll`，但推荐规范数组形式。
- 每个编辑必须实际改变至少一个解析出的区间，否则作为 no-op 失败。

## 匹配契约与写入行为

- **先精确后规范化**：先按原文精确匹配；只有该编辑没有精确匹配时才使用上游 Pi 的规范化层（NFKC、逐行尾部空白裁掉、排版引号/破折号/空格）。不会容忍不同缩进、转义或不同的中间行。
- 规范化匹配只替换被匹配到的字节并映射回原始文本；若匹配起止落在单个字符的 NFKC 展开内部（如 `ﬁ` 的一半），会按规范化文本重写所在行。
- 同一 `oldText` 出现多次时不会猜测，需使用 `replaceAll: true`。精确匹配优先，即使开启 `replaceAll` 也不会同时替换精确与规范等价的两组出现。
- 任意一个编辑失败时，**文件保持逐字节不变**，一次性报告全部失败编辑。
- 成功写入时：
  - 若 `oldText` 仅在规范化后匹配，追加 `note:` 提示；
  - 若替换改变了该编辑的 `{}`、`()`、`[]` 净平衡，追加 `warning:`（仅为净字符统计，不是语法解析）。
- 换行归一化后恢复为文件检测到的 LF/CRLF 风格（首个换行决定；无换行时用 LF）。
- 读取文件后立即写入，没有预览或 dry-run，也不做语法/类型检查；不能创建缺失文件或目录。取消只在执行前检查，不中断同步的读/匹配/写流水线。

## 失败报告与限制

匹配失败时工具不会修改文件，而是返回结构化诊断：

- 最近的真实文本所在行号和范围；
- 精确的差异（多余/缺失/不同字符）；
- 可供下次直接复制的原文片段。
- 括号警告仅用于提示，不代表代码有效或解析通过。
- 非原子硬链接写入期间发生 IO 失败不保证回滚。
- 安装后覆盖 `edit`，所有调用该工具的会话都会使用新的匹配与诊断行为；卸载恢复内置实现。
- 验证与归属：`cargo test --locked -p rpi-edit-diagnostics`；候选搜索逻辑改编自 pi-semantic-edit（MIT，见包内 `NOTICE`）。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-edit-diagnostics)
- [rpi 内置工具说明](/rpi/guide#内置工具)
- [rpi-edit-diagnostics README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-edit-diagnostics/README.md)
- [rpi-edit-diagnostics 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-edit-diagnostics)
- [crates.io: rpi-edit-diagnostics](https://crates.io/crates/rpi-edit-diagnostics)
- [GitHub Release: rpi-edit-diagnostics-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-edit-diagnostics-v0.1.6)
- [扩展目录](/extensions/catalog)

