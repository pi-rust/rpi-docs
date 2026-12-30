---
description: "从零实现 Rust 动态库 text_stats，用离线 Provider 验证工具注册、调用和返回值，区分字节数和 Unicode 标量值。"
---

# 从零编写第一个 Rust 工具扩展

本例给 rpi 增加 `text_stats` 工具。输入 `你好 rpi`，工具返回 `bytes=10, scalars=6, lines=1`。你可以直接用 rpi 加载编译出的动态库，观察一次完整的模型请求、工具执行和结果回传。示例只统计给定文本，不读取项目文件。

| 名称 | 在哪里使用 |
| --- | --- |
| `rpi-text-stats` | Cargo 包名，构建和安装时使用 |
| `rpi_text_stats` | Rust 库名。Cargo 将包名中的连字符改成下划线 |
| `text_stats` | 注册给模型的工具名，用于 `--tools` 和工具事件 |
| `docs-demo` / `demo` | [离线 Provider](./provider-authoring.md#demo) 的供应商 ID 和模型 ID |

## 先运行完整示例 {#run}

准备 rpi `1.4.0`、Rust `1.89` 或更新版本、Cargo、Python 3 和本机编译工具链。工具本身声明 Rust `1.88`，完整演示所用 Provider 的锁定依赖需要 `1.89`。首次构建可能需要联网下载依赖。模型推理在本地完成，无需模型密钥。

```sh
git clone https://github.com/pi-rust/rpi-docs.git
cd rpi-docs
rpi --version
cargo test --locked --manifest-path examples/rpi-text-stats/Cargo.toml
python3 examples/check_extension.py
```

Windows 上可用 `py -3` 代替 `python3`。已经有文档仓库时，在仓库根目录从 `rpi --version` 开始。脚本默认从 `PATH` 查找 `rpi`，也可把 `RPI_BIN` 设为可执行文件的绝对路径。

**预期结果**

```text
text_stats OK: bytes=10, scalars=6, lines=1
```

[校验脚本](https://github.com/pi-rust/rpi-docs/blob/main/examples/check_extension.py) 从 Cargo 的构建消息读取动态库路径，使用临时工作目录和独立的 Agent 目录，通过 `--local-only` 显式加载两个示例。脚本检查 `tool_execution_end` 的工具名、错误标记和 `details`，再检查最终 `result`。直接打印一条相同的回复无法通过这个测试。

## 第一步，创建工具 crate {#crate}

只想实现自己的工具时，在 Cargo 工作区外运行 `cargo new --lib --edition 2021 rpi-text-stats`。进入生成的目录，替换下面三个文件。手工创建的项目第一次运行 `cargo test` 时生成 `Cargo.lock`，之后才使用 `--locked`。

### Cargo.toml

<<< @/../examples/rpi-text-stats/Cargo.toml

`cdylib` 让宿主能加载本机动态库，`rlib` 方便 Rust 测试和库复用。`publish = false` 防止意外上传教学包。准备公开分发时，使用自己的包名和仓库，补充许可证、说明与[目标平台声明](./publishing.md)。

## 第二步，实现工具和注册入口 {#implementation}

### src/lib.rs

<<< @/../examples/rpi-text-stats/src/lib.rs

| 位置 | 职责 | 设计原因 |
| --- | --- | --- |
| `stats` | 解析输入、检查 `text` 类型和字节上限，生成 `content` 与 `details` | 普通 Rust 函数可直接测试。错误只说明字段和约束，避免回显用户输入 |
| `execute_handler!` | 接收本次调用的参数，保存结果并返回独立句柄 | SDK 接管参数释放。这个例子只处理短文本，长耗时任务应交给后台工作线程 |
| `poll` | 找到句柄，检查取消标记，返回 `Done` 或 `Err` | 已经计算完成时第一次轮询就可以结束。等待中的任务应返回 `Pending` |
| `cancel`、`destroy` | 前者设置取消标记，后者移除本次调用 | 取消可能重复到达。一个调用被取消不影响另一个调用 |
| `export_plugin!` | 导出 `rpi_plugin_register`，检查 `register_tool` 并传入工具描述和四个回调 | 把真实注册返回码交给宿主，注册失败时不会误报成功 |

### 如何定义输入和输出

模型传入 `{"text":"你好 rpi"}`。工具声明 `additionalProperties: false`，限制模型可填写的字段。宿主在校验之后还可以加入保留字段 `__rpi`，因此插件读取需要的字段，避免把整个宿主参数对象交给拒绝所有未知字段的结构体。

```json
{
  "content": [{"type":"text","text":"bytes=10, scalars=6, lines=1"}],
  "details": {"bytes":10,"scalars":6,"lines":1}
}
```

`content` 是给模型使用的结果，`details` 可供界面和调用方读取。两者都可能被记录。`text.len()` 计算 UTF-8 字节数，`chars().count()` 计算 Unicode 标量值。组合字符和部分表情包含多个标量。`lines()` 遵循 Rust 的换行规则，空串为零行，末尾换行不会额外增加一行。模型 Token 数需要对应的分词器。

## 第三步，验证边界和取消 {#tests}

### src/tests.rs

<<< @/../examples/rpi-text-stats/src/tests.rs

在工具目录执行以下命令。第一次创建项目时先运行 `cargo test`。

```sh
cargo fmt --check
cargo test --locked
cargo clippy --locked --all-targets -- -D warnings
cargo build --locked
```

测试覆盖中文与 ASCII 混排、缺失字段、错误类型、4096 字节边界、宿主上下文、并发句柄隔离和清理。`take_step!` 会消费并释放步骤结果，同一返回值只能交给它一次。

## 第四步，加载并检查事件 {#load}

想手动观察脚本做了什么，可在 `rpi-docs` 根目录执行以下 Bash 命令。将两个示例输出到同一目录，避免猜测 Cargo 的默认路径。以下演示明确选中示例工具，使用无持久化会话。

```bash
cargo build --locked --manifest-path examples/rpi-text-stats/Cargo.toml --target-dir examples/target
cargo build --locked --manifest-path examples/rpi-demo-provider/Cargo.toml --target-dir examples/target
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
rpi --offline --local-only --no-session \
  --extension "./examples/target/debug/librpi_demo_provider.$suffix" \
  --extension "./examples/target/debug/librpi_text_stats.$suffix" \
  --provider docs-demo --model demo --tools text_stats --mode json -p demo
```

Windows 对应文件名为 `rpi_demo_provider.dll` 和 `rpi_text_stats.dll`。可以直接使用上面的 Python 脚本自动找出文件。`--offline` 会关闭启动期联网操作，原生动态库仍具有当前用户的系统权限。请先检查要加载的代码。

**预期事件顺序**。第一次模型请求生成工具调用，第二次读取工具结果。省略消息增量后的顺序如下。

```text
run_start → agent_start → turn_start
  tool_execution_start → tool_execution_end → turn_end
  turn_start → turn_end
agent_end → run_end → result
```

要检查注册和选用情况，保留上面的路径与模型参数，把 `--mode json -p demo` 换成 `--mode rpc`。等待 `ready` 后输入一行。

```json
{"id":"check","type":"get_available_tools"}
```

在 `id` 为 `check` 的响应中，`data.tools` 列出注册工具，`data.activeTools` 表示活动选择，`data.effectiveActiveTools` 反映当前执行上下文。确认最后一项包含 `text_stats`，再发送 `{"id":"exit","type":"stop"}`。接入自己的模型时，即使工具可用，模型也可能直接回答。是否实际调用以工具事件为准。

## 常见错误 {#troubleshooting}

| 现象 | 检查和修复 |
| --- | --- |
| 找不到动态库 | 确认 `crate-type` 包含 `cdylib`，检查构建目标、`debug` 或 `release`、文件名前缀与 Cargo 目标目录 |
| 找不到 `rpi_plugin_register` | 确保导出宏在库根编译路径内且只使用一次。macOS 可用 `nm -gU`，Linux 可用 `nm -D` 检查导出符号 |
| 提示 ABI 不兼容 | 比对实际运行的 `rpi --version`、SDK、平台和架构，重建动态库，避免加载旧副本 |
| 只返回 `Demo ready` | 演示 Provider 已运行。核对工具文件是否也通过 `--extension` 加载、`--tools` 是否填写工具名、当前输入是否为新用户消息 |
| 工具注册成功但模型没有调用 | 分别检查有效工具列表、工具描述、参数 Schema 和模型的工具调用支持。用离线 Provider 排除模型选择的影响 |
| 修改代码后仍是旧行为 | 在工具目录用 `rpi dev-local` 排除同名扩展，检查编译日志，交互终端用 `/reload` 重新构建 |

[扩展 ABI、资源发现与调试](./authoring.md) · [Provider 与 OAuth](./provider-authoring.md) · [运行生命周期](/rpi/lifecycle#wire) · [完整示例源码](https://github.com/pi-rust/rpi-docs/tree/main/examples)
