# 扩展编写指南

rpi 扩展是 Rust 原生动态库（`cdylib`），通过稳定的 C ABI（`rpi-plugin-sdk`）向宿主注册工具、事件处理器、资源发现、Provider、渲染器或界面组件。宿主（`rpi` CLI / WorkrPi 节点）负责加载、生命周期和权限边界。

本页是编写官方或第三方扩展的实用指南；完整 ABI 细节以 [pi-rust 扩展作者指南](https://github.com/bigfish1913/pi-rust/blob/main/docs/extensions/authoring.md) 和仓库内示例为准。

## 先选复用层

| 需求 | 依赖 |
| --- | --- |
| 给 `rpi` 增加一个工具或命令 | 只需要 `rpi-plugin-sdk` |
| 需要 Web / ACP / 远程适配器共享的会话、工作区、RPC、事件重放 | 额外使用 `rpi-extcore`（普通 Rust 库，不是插件入口） |

不要把 `rpi-extensions`、`rpi-cli` 或 harness 私有模块链接进插件；它们属于宿主。当前 `rpi-extension` 工作区固定 `rpi-plugin-sdk = "=0.31.0"`，Rust 最低版本 1.88。扩展应以宿主实际提供的 SDK 版本为准。

## 项目结构

```text
my-rpi-extension/
├── Cargo.toml
├── README.md
├── src/
│   ├── lib.rs
│   ├── tool.rs
│   └── error.rs
└── tests/
    └── behavior.rs
```

`Cargo.toml`：

```toml
[package]
name = "my-rpi-extension"
version = "0.1.0"
edition = "2021"
license = "MIT"
repository = "https://github.com/example/my-rpi-extension"

[lib]
crate-type = ["cdylib", "rlib"]

[dependencies]
rpi-plugin-sdk = "0.31.0"
serde_json = "1"

[package.metadata.rpi.prebuilt]
supported-targets = [
  "x86_64-pc-windows-msvc",
  "x86_64-unknown-linux-gnu",
  "aarch64-unknown-linux-gnu",
  "x86_64-unknown-linux-musl",
  "x86_64-apple-darwin",
  "aarch64-apple-darwin",
]
```

- `cdylib` 是宿主加载的产物，`rlib` 便于 Rust 集成测试。
- `[package.metadata.rpi.prebuilt].supported-targets` 决定发布时构建哪些平台；缺省只会构建五个 GNU/Windows/macOS 目标，不会自动加入 musl。参考 [发布指南](./publishing.md)。

## ABI 入口

宿主调用统一入口 `rpi_plugin_register`。最小示例：

```rust
rpi_plugin_sdk::export_plugin!(|api| {
    if let Some(declare) = api.declare {
        let status = declare(rpi_plugin_sdk::StbStringRef::from_str(
            r#"{"priority":60,"platforms":["linux","macos","windows"]}"#,
        ));
        if status != 0 {
            return status;
        }
    }
    let Some(register_tool) = api.register_tool else {
        return -1;
    };
    // 构造 StableToolSchema 与 execute/poll/cancel/destroy 函数表并注册
    let _ = register_tool;
    0
});
```

规则：

- **能力检测**：只调用宿主明确提供的 capability，检查 `PluginApi` 对应槽位是否为 `Some`。缺少能力时返回清晰错误或降级，不要 panic 或依赖未定义语义。
- **声明**：`declare` 支持 `priority`（越小越先）和 `platforms`。
- **ABI 检查**：注册前检查 `abi_version` 与 `struct_size`；不兼容时返回非零状态，宿主会报告加载失败。
- **共享映像**（可选）：`rpi --host` 支持共享插件映像时，缓存位于 `local-host-v1/plugin-images-v1/`，更新插件不会影响运行中的会话。
- **禁止 unsafe 也能写插件**：优先使用 SDK 提供的安全宏和回调封装；只在 ABI 边界使用 `unsafe`。

## 工具生命周期

通常按 `execute → poll → destroy` 驱动。只有取消分支才在销毁前调用 `cancel`。参阅[工具审批与单次调用](/extensions/lifecycle#tools)。

- `execute` 启动工作并返回 handle/状态，不阻塞。
- `poll` 非阻塞地汇报进度、部分结果或最终结果。
- 耗时工作放到线程或任务中；取消标记必须能在有限时间内结束工作。
- 共享可变数据使用明确同步；注册上下文与单次调用 handle 的状态分开保存。
- 单个工具失败返回结构化错误，不要让整个宿主退出。

### 宿主上下文

宿主在模型参数解析后注入保留的 `__rpi` 上下文（会话 ID、cwd、runtime handle 等）。扩展应：

- 容忍额外的顶层字段，但不要把 `__rpi` 或宿主句柄声明为模型参数；
- 使用宿主注入的会话/运行标识，不要假设全局单例；
- 对路径、URL、命令、数量和输出大小设置上限。

### 工具描述与 Schema

工具元数据是公开契约，README 不会自动成为模型上下文：

- **description**：目的、何时选择它而非相似工具、前提条件、外部可见副作用、结果限制。
- **参数 schema**：规范名称、嵌套结构、动作相关要求、默认值、范围与单位；明确限制的是结果数、字符、字节、请求时间还是总时间。
- 保持可选字段可选；用参数描述说明动作相关的必填项（Provider 适配器可能省略 `if`/`then`）。
- 数组写具体 `items`，对象写具体 `properties`；内联嵌套结构，避免 `$ref`/`$defs`（部分 Gemini 转换器不解析引用）。
- 不要连"允许但已弃用"的解析别名都放进模型 Schema；Schema 应引导稳定、可预测的调用。
- Schema 测试与注册使用同一份常量/JSON 文件，不要维护测试专用副本。

## 事件处理器、资源发现与 Provider

通过 `PluginApi` 可注册的能力（按需检查）：

| 能力 | 用途 |
| --- | --- |
| 事件处理器 | 监听会话、工具、回合与界面事件。否决能否阻止操作取决于[分发路径](/extensions/lifecycle#veto) |
| 工具 | 注册模型可调用的工具 |
| 资源发现 | 动态提供技能、提示词、主题路径等 |
| Provider / 渲染器 | 增加模型供应商与界面渲染 |
| 命令与补全 | 注册斜杠命令、输入补全 |
| UI 组件 / 面板 | 提供状态行、面板或对话框 |
| Runtime actions | 调用宿主提供的 Abort、AppendEntry、UiDialog、ToolProgram 等能力 |

`BeforeTuiStart` 阶段返回 veto 会让 CLI 以退出码 3 中止启动并打印原因。调试事件处理器可设置 `RPI_EVENT_LOG=1`，用 `rpi events tail` 查看每次调用结果。

完整的 38 个事件标签、注册示例、处理器超时和热重载清理步骤见[扩展生命周期与事件钩子](/extensions/lifecycle)。

## 本地开发循环

### rpi dev

在扩展 crate 目录：

```sh
rpi dev
rpi dev --release
rpi dev --no-watch
rpi dev --package rpi-todo          # 多扩展 workspace
rpi dev-local                       # 隔离模式
rpi dev --package rpi-todo -- --model gateway/model
```

- `rpi dev` 通过 Cargo metadata 识别 `cdylib`，首次编译后把带版本的产物放到 `.rpi/extensions/.dev/`，启动 TUI 并监听源码、`build.rs`、`Cargo.toml`、`Cargo.lock`。
- 源文件变化会自动编译并触发热重载；编译失败保留当前已加载版本。
- 多扩展 workspace 必须用 `--package` / `-P` 选择。
- `rpi dev-local` 等价于 `rpi dev --local-only`：只加载当前扩展与当前项目的 skill/prompt，不扫描全局扩展和其他资源，避免同名命令干扰。
- Windows 上已加载 DLL 不能原地覆盖；`rpi dev` 的版本化 staging 会安全切换并在退出后清理。

### 项目本地扩展包

```sh
rpi package link --path ../my-rpi-extension --package my-rpi-extension
rpi package list
rpi package unlink my-rpi-extension
```

项目包保存在 `.rpi/packages/<name>/`，动态库位于 `extensions/`，可同时提供 `skills/`、`prompts/`、`themes/`。它是受信任的本机 Rust 动态库；只登记可信源码。

### 手动加载与安装

```sh
rpi --extension ./target/debug/my_extension.dylib
rpi --extensions-dir ./target/debug
rpi install my-extension --path . --force
rpi install my-extension --build --force
rpi install my-rpi-extension --github owner/repo --version 1.2.3
```

`--extension`、`--extensions-dir`、`--skill`、`--prompt-template` 均可重复；`RPI_EXTENSIONS_DIR` 也可列出额外目录（Windows 用分号，Unix 用冒号）。

## 资源与配置约定

项目资源放在 `.rpi/`：`SYSTEM.md`、`APPEND_SYSTEM.md`、`settings.json`、`skills/`、`prompts/`、`themes/`、`extensions/`、`packages/`。

自定义目录可在 `.rpi/settings.json` 中声明：

```json
{
  "skillDirs": ["./team-skills"],
  "promptDirs": ["./prompts/shared"],
  "extensionDirs": ["./target/debug"],
  "packages": ["./packages/review-tools"]
}
```

固定资源优先使用约定目录或 manifest，便于安装器、欢迎页和 `/context` 在扩展代码运行前发现；只在确实依赖运行环境时使用动态 `resources_discover`。

## 测试与发布检查清单

- `cargo fmt --check`、`cargo clippy --all-targets`、`cargo test` 通过。
- `rlib` 单元测试覆盖领域逻辑；至少一个宿主 smoke test 覆盖 ABI 注册、加载、调用和卸载。
- `crate-type` 包含 `cdylib` 且导出 `rpi_plugin_register`。
- `rpi dev --no-watch` 能编译、加载并注册预期工具。
- `rpi install <crate> --build --force` 在干净环境中成功。
- 在 Linux / macOS / Windows CI 上验证支持平台，并在 README 标明支持矩阵。
- README 记录工具 Schema、权限边界、持久化文件、网络访问、支持平台和卸载方式。
- 使用 SDK 宏/安全封装；仅在 ABI 边界使用 `unsafe`。
- 不声称未验证的宿主能力已兼容，明确记录降级行为。

## 参考

- [pi-rust 扩展作者指南（完整版）](https://github.com/bigfish1913/pi-rust/blob/main/docs/extensions/authoring.md)
- [工具描述的模型契约](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)
- [Agent 项目结构](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [扩展打包与发布](./publishing.md)
- [如何提交收录](/ecosystem/submit)
