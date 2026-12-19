# `rpi-lens` — 代码诊断检查

`rpi-lens` 提供有界诊断工具 `code_lens`，只运行白名单中的一项检查：`git diff --check`、`cargo check`、`cargo fmt -- --check` 或 `cargo clippy -- -D warnings`。它不运行测试、不接收任意命令或参数、不应用格式化、不修复诊断。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-lens`（代码诊断检查） |
| 分类 | 代码、搜索与联网 |
| 官方目录版本 | `0.1.20` |
| crates.io 最新版本 | `0.1.20` |
| 源码 | [packages/rpi-lens](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-lens/README.md) · [crates.io](https://crates.io/crates/rpi-lens) |
| 安装（推荐） | `rpi install rpi-lens` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-lens --github pi-rust/rpi-extension --version 0.1.20` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 368 |
| crates.io 近 90 天下载 | 350 |
| GitHub Release 平台归档下载 | 27（`rpi-lens-v0.1.20`，6 个平台归档；清单 `rpi-extension.json` 下载 51） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 参数与检查项

| 参数 | 默认 | 约定 |
| --- | --- | --- |
| `check` | `diff` | 可选 `diff`、`cargo`、`fmt`、`clippy` |
| `cwd` | 会话工作区（回退进程目录） | 子进程工作目录；空值使用默认，相对路径从默认目录解析 |
| `timeoutSeconds` | 60 | 整数 1–120；非整数/无效值回退 60 |

| `check` | 执行命令 | 说明 |
| --- | --- | --- |
| `diff` | `git diff --check` | 检查未暂存已跟踪文件的空白错误，不检查已暂存、未跟踪文件或完整 Diff |
| `cargo` | `cargo check` | 需要 Cargo 项目 |
| `fmt` | `cargo fmt -- --check` | 需要安装 rustfmt 组件 |
| `clippy` | `cargo clippy -- -D warnings` | 需要安装 clippy 组件 |

示例（从仓库根目录检查指定 Cargo 目录的格式）：

```json
{"check":"fmt","cwd":"packages/rpi-lens","timeoutSeconds":45}
```

`{}` 等价于检查 `diff`，超时 60 秒。

## 结果格式与限制

- 成功文本以 `check=<selector> exit=<code>` 开头，随后依次输出 stdout 与 stderr。非零退出码仍返回正常诊断输出。
- 进程无数字退出码时报告 `exit=-1`；启动、等待、收集或超时失败返回工具错误。
- 输出完整缓冲后截断到 **40,000 字节**加 `\n[truncated]`，保留完整 UTF-8 字符；该限制不约束子进程的输出产生量或内存。
- 120 秒超时只终止并等待直接子进程，不保证终止其后代；取消只在执行前检查，不会中断同步运行中的命令。
- 输出管道在等待结束后才收集，输出很多的子进程可能填满管道而超时；收集阶段不计入等待超时，因此不是硬性的端到端截止或进程树清理保证。
- Cargo 命令可能执行构建脚本、访问网络并写入构建/缓存产物，不是只读沙箱。
- 验证：`cargo test -p rpi-lens`。

## 相关链接

- [代码工具与联网指南](/extensions/guides/code-and-web#rpi-lens)
- [WorkrPi 项目测试插件](/plugins/catalog#project-runner)
- [rpi-lens README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-lens/README.md)
- [rpi-lens 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-lens)
- [crates.io: rpi-lens](https://crates.io/crates/rpi-lens)
- [GitHub Release: rpi-lens-v0.1.20](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-lens-v0.1.20)
- [扩展目录](/extensions/catalog)

