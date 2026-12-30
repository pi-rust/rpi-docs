---
title: "rpi Rust 原生扩展开发指南"
description: "使用 rpi-plugin-sdk 注册工具、命令和事件处理器，理解 C ABI 与内存所有权，完成本地调试、测试和安装。"
---

# 扩展编写指南

rpi 在本机进程中加载 Rust 动态库。扩展通过 `rpi-plugin-sdk` 提供的 C 二进制接口（ABI）注册工具、命令、事件处理器、模型供应商和渲染器。原生代码以宿主的系统权限运行，只加载可信来源。桌面面板使用另一套[WorkrPi 插件接口](/plugins/authoring#panel-call)。

本指南对照[官网扩展开发手册](https://rpi.bigfisharc.cn/guide.html?doc=extension-authoring&lang=zh)与 [rpi v1.4.0 源码](https://github.com/bigfish1913/pi-rust/tree/v1.4.0)编写。独立示例固定 SDK `1.4.0` 和统一 ABI v4。已有仓库请先核对该仓库的依赖锁定、宿主版本和可用接口。

| 开发目标 | 从哪里开始 | 验收依据 |
| --- | --- | --- |
| 第一次给模型增加工具 | [编写并运行 text_stats](./first-tool.md) | 真实宿主报告一次成功调用，结构化结果与最终回复一致 |
| 在会话启动时初始化、审批工具调用 | [扩展生命周期与事件钩子](./lifecycle.md) | 在指定入口收到事件，拒绝与超时分支符合预期 |
| 给用户增加斜杠命令、补全或提示 | [命令与宿主动作](#actions) | 命令可见，缺少界面时能安全降级 |
| 交付技能、提示词或主题 | [资源发现](#discovery) | 启动和重载后都能解析正确路径 |
| 接入模型、流式响应或平台登录 | [Provider 与 OAuth 开发](./provider-authoring.md) | 目录、调用、取消和认证隔离分别验证 |
| 分发给团队或公开发布 | [本地调试与更新](#本地开发循环) · [打包与发布](./publishing.md) | 干净环境可安装、升级和卸载，版本与平台匹配 |

## 先选复用层

| 需求 | 依赖 |
| --- | --- |
| 给 `rpi` 增加一个工具或命令 | 只需要 `rpi-plugin-sdk` |
| 需要 Web / ACP / 远程适配器共享的会话、工作区、RPC、事件重放 | 额外使用 `rpi-extcore`（普通 Rust 库，不是插件入口） |

不要把 `rpi-extensions`、`rpi-cli` 或 harness 私有模块链接进插件；它们属于宿主。例如，官方 `rpi-extension` 工作区的部分版本固定 `rpi-plugin-sdk = "=0.31.0"`。在工作区内沿用其依赖声明。新建独立 crate 时使用下面与示例匹配的 SDK 版本。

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
rpi-plugin-sdk = "=1.4.0"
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

宿主查找 `rpi_plugin_register`，把函数表 `PluginApi` 传给扩展。`export_plugin!` 导出入口，先检查 `abi_version` 和 `struct_size`。必要前缀缺失、版本不兼容或可选槽位不完整时，入口拒绝注册。较短但兼容的函数表可能缺少后加的接口，因此每个可选槽位仍需检查。

下面直接引用[示例工具](./first-tool.md#implementation)的注册段。`execute`、`poll`、`cancel`、`destroy` 及导入声明都在完整源码里。

<<< @/../examples/rpi-text-stats/src/lib.rs#registration

1. **声明**。`declare` 接收 JSON。`priority` 默认 `100`，事件处理器按数值升序执行，数值相同时保留注册顺序。`platforms` 为空表示允许所有平台，非空时分发器跳过不匹配的处理器。这项声明不会生成跨平台产物，也不会隔离动态库。
2. **注册工具**。`register_tool` 接收 `StableToolSchema`、四个回调以及插件字符串释放函数。检查每个必要步骤的返回码。缺少必要槽位或注册失败时返回非零，避免宿主误以为扩展已就绪。
3. **提供提示**。工具注册成功后才能为同名工具调用 `register_tool_prompt`。`promptSnippet` 提供简短用途，`promptGuidelines` 可以提供使用规则。旧宿主没有此槽位时可以保留已注册的工具。工具是否真正可调用还受会话工具策略影响。

### 字符串与回调的所有权 {#ownership}

| 跨边界的数据 | 谁负责释放 | 建议写法 |
| --- | --- | --- |
| `execute` 收到的 `params` | 扩展接管，使用宿主提供的释放函数 | 双参数 `execute_handler!` 自动接管和释放。不要再释放一次 |
| 调用 ID、`StbStringRef`、`StablePluginEvent` 内的字符串 | 仅在回调期间借用，原持有者负责释放 | 使用 `event_handler!`、`EventView` 或 `stb_text!`，需要长期保存时复制 |
| 工具 Schema、进度、最终结果、资源发现的 `out` | 插件分配，宿主通过注册的 `plugin_free_string` 回收 | 返回 `StbString`，注册 `callbacks::free_string`。交出所有权后不要继续使用原缓冲区 |
| 宿主动作返回的拥有型字符串 | 按宿主的释放约定回收 | 优先用 `call_action!`，手动接管时只调用一次匹配的释放函数 |

禁止让 panic 穿过 `extern "C"`。SDK 提供 `guard`、`guard_or` 和回调宏。错误消息只报告必要的字段和失败原因，不要把完整请求、令牌或文件内容拼进日志。

### 多会话与热重载 {#shared}

Unix 上的共享 Host 可让多个会话使用同一库映像。只有扩展能安全处理并发注册、独立关闭和重载时，才使用 `export_shared_plugin!` 导出共享标记。每次注册独立保存上下文，单次工具调用独立保存句柄。进程环境与当前目录可能被多个会话共享，启动子进程时显式指定工作目录。旧版本的回调可能与新注册同时运行，详见[注册与卸载](./lifecycle.md#unload)。

## 工具生命周期

通常按 `execute → poll → destroy` 驱动。只有取消分支才在销毁前调用 `cancel`。参阅[工具审批与单次调用](/extensions/lifecycle#tools)。

- `execute` 启动工作并返回 handle/状态，不阻塞。
- `poll` 非阻塞地汇报进度、部分结果或最终结果。
- 耗时工作放到线程或任务中；取消标记必须能在有限时间内结束工作。
- 共享可变数据使用明确同步；注册上下文与单次调用 handle 的状态分开保存。
- 单个工具失败返回结构化错误，不要让整个宿主退出。

| 回调 | 实现要点 | 失败或取消时 |
| --- | --- | --- |
| `execute` | 每次调用分配独立句柄。可用 `ToolHandles::insert_with_cancel` 与后台线程共享取消标记 | 返回空句柄表示启动失败。业务校验错误也可以存入有效句柄，在首次轮询返回 `Err` |
| `poll` | 返回 `Pending`、`Done` 或 `Err`。在 `poll` 内同步调用 `partial_cb`，回调前释放状态锁 | 不跨轮询保存回调指针。同一进度只选择回调或内联 `Pending` 中的一条路径 |
| `cancel` | 发出线程安全的取消信号，多次调用结果一致 | 不销毁句柄，耗时任务自行检查取消并停止读写 |
| `destroy` | 宿主为每个有效句柄调用一次，移除注册项并释放本次调用状态 | 不允许后台任务继续访问已释放的对象或回调 |

### 宿主上下文

宿主在模型参数解析后注入保留的 `__rpi` 上下文（会话 ID、cwd、runtime handle 等）。扩展应：

- 容忍额外的顶层字段，但不要把 `__rpi` 或宿主句柄声明为模型参数；
- 使用宿主注入的会话/运行标识，不要假设全局单例；
- 对路径、URL、命令、数量和输出大小设置上限。

例如，模型提交 `{"text":"hello"}` 后，插件实际收到的对象可能包含以下上下文。字段按宿主能力提供。

```json
{
  "text": "hello",
  "__rpi": {
    "cwd": "/work/demo",
    "sessionId": "example-session",
    "projectResourcesAllowed": true
  }
}
```

- 宿主在模型参数解析后、`execute` 前注入上下文。它不会把注入内容加到原始工具事件里。使用 `HOST_CONTEXT_KEY` 访问，不能将它作为模型必填参数。
- `cwd`、`sessionId` 或整个对象都可能缺失。`projectResourcesAllowed` 为假或缺失时，不能据此加载项目资源。需要会话隔离时按会话 ID 分区，没有 ID 时明确报告限制或使用本次调用的临时状态。
- 若业务参数需要严格拒绝未知字段，先单独提取宿主上下文，再反序列化剩余字段。不要把 `runtimeHandle`、`runtimeKey` 等调用期标识保存到磁盘或返回给模型。

### 工具描述与 Schema

工具元数据是公开契约，README 不会自动成为模型上下文：

- **description**：目的、何时选择它而非相似工具、前提条件、外部可见副作用、结果限制。
- **参数 schema**：规范名称、嵌套结构、动作相关要求、默认值、范围与单位；明确限制的是结果数、字符、字节、请求时间还是总时间。
- 保持可选字段可选；用参数描述说明动作相关的必填项（Provider 适配器可能省略 `if`/`then`）。
- 数组写具体 `items`，对象写具体 `properties`；内联嵌套结构，避免 `$ref`/`$defs`（部分 Gemini 转换器不解析引用）。
- 不要连"允许但已弃用"的解析别名都放进模型 Schema；Schema 应引导稳定、可预测的调用。
- Schema 测试与注册使用同一份常量/JSON 文件，不要维护测试专用副本。

### 控制模型上下文中的临时结果 {#retention}

大型工具目录或一次性查询结果可以在成功返回的 `details` 中声明 `rpi.providerContext`。下面是同一工具先保留、稍后主动释放一项结果的两个示例。每行对应一次不同调用的 `details`。

```jsonl
{"rpi.providerContext":{"action":"retain","group":"example.catalog","target":"database","items":["lookup"],"additionalTurns":1}}
{"rpi.providerContext":{"action":"forget","group":"example.catalog","target":"database","item":"lookup"}}
```

`retain` 让紧接着的模型请求看到完整结果，`additionalTurns` 额外保留的回合数最多按 20 计算。`forget` 只匹配同组先前保留的结果，命中其中一个条目时整个结果正文过期。过期后模型看到简短说明，完整结果仍在历史记录中。此机制不能用于清除敏感信息。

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

### 动态资源发现 {#discovery}

固定资源直接放到约定目录中。只有资源路径依赖工作目录、运行环境或外部安装位置时，才需要 `register_resources_discover`。例如，团队工具可根据本次 `cwd` 查找已经安装的文档包。

1. 注册时检查 `api.register_resources_discover`，传入 `string_handler!` 定义的双输入回调、插件释放函数和注册上下文。
2. 回调接收借用的 `cwd` 与 `reason`，后者为 `startup` 或 `reload`。检查目录是否存在、是否在允许的根目录中，不跟随不可信项目指向的任意路径。
3. 将结果写到 `out`，成功返回 `0`。下面仅演示字段，实际返回本机解析后的路径。技能和提示词可给出文件或目录，主题要给出具体 JSON 文件。

```json
{
  "skillPaths": ["/work/team/skills/review/SKILL.md"],
  "promptPaths": ["/work/team/prompts"],
  "themePaths": ["/work/team/themes/forest.json"]
}
```

宿主按注册顺序合并结果。缺少的字段按空列表处理。单个处理器返回非零时，宿主跳过它并继续其他发现回调。测试时分别验证首次启动、移走一个资源后重载、回调失败三条路径。[资源发现实现](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/resources.rs)

### 命令、补全与宿主动作 {#actions}

模型决定调用工具，用户通过斜杠菜单选择命令。需要用户预览或编辑的内容可交给编辑器，避免在注册函数中直接执行有副作用的操作。

| 接口 | 输入或返回 | 实现边界 |
| --- | --- | --- |
| `register_command` | 回调收到 `{"command":"/review","args":"src"}`。可返回 `{"kind":"message","text":"Ready"}` | 内置终端也支持 `selector`、`editor`、`input`。后续提交会再次调用处理器，区分首次请求与后续操作 |
| `register_command_completions` | 输入 `{"argumentPrefix":"con"}`，返回 `{"items":[{"text":"connect"}]}` | 先注册同名命令。无候选时返回 `1` 或空列表，保留默认行为 |
| `register_autocomplete_provider` | 接收 `text`、`cursor`、`line`、`linePrefix` | 光标按 UTF-8 字节偏移处理。提供方先于内置文件和命令补全运行，避免阻塞编辑器 |
| `register_flag`、`GetCliFlag` | 声明启动参数，再按名称读取本次启动值 | 缺失参数使用明确默认值。需要启动服务时在 `SessionStart` 解析，例如 [rpi-server](./packages/rpi-server.md) |
| `GetEditorText`、`UiNotify` | 读取 `text`、`cursor`，或发送 `{"message":"Ready","notifyType":"info"}` | 没有编辑器时允许空草稿。通知只确认已排队，正文最多 4096 字节，等待队列最多 32 条 |
| `GetExecutionContext`、`IndependentRun` | 查询模型、思考等级和活动工具。独立任务使用 `start`、`poll`、`cancel`、`dispose` | 子任务使用独立内存会话，工具范围只能收窄。缺少能力时向用户报告，不自行另起进程读取其他凭据 |
| `register_message_renderer`、`register_markdown_transformer`、`register_entry_renderer` | 分别扩展消息、Markdown 或会话条目的显示 | 按实际宿主提供的槽位注册，保留纯文本结果，方便无界面客户端消费 |

使用 `RuntimeActionId` 和 `call_action!`，避免硬编码动作编号。普通事件回调只适合观察。需要改写系统提示时用 `register_before_agent_start`，需要改写最终工具结果时用 `register_tool_result`。后者也会处理失败结果，不能把工具失败误报为成功。模型目录、流式 Provider 和认证回调见 [Provider 与 OAuth 开发](./provider-authoring.md)。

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

### 排除同名扩展与热重载问题

- **只验证当前工具**。在 `examples/rpi-text-stats` 目录运行 `rpi dev-local --no-watch -- --mode rpc --no-session`，使用已配置的模型，按[工具查询步骤](./first-tool.md#load)检查 `text_stats`。`--no-watch` 关闭文件监视。在交互终端里手动 `/reload` 仍会重建。没有可用的 `cdylib` 时，`dev-local` 也能用于只调试技能。
- **联合调试两份库**。`dev-local` 会清空额外传入的 `--extension` 和 `--extensions-dir` 路径。联合调试请切换到 `rpi dev --no-watch -- --extension 路径`，或按[离线示例](./first-tool.md#load)用普通 `rpi --local-only` 显式加载两个库。单独使用 `--local-only` 与 `dev-local` 的路径处理不同。
- **确认加载哪个版本**。在交互路径里先确认编译成功，再检查事件日志和实际生效的工具。重载失败可能仍在运行旧版本。需要监听处理器调用时用 `RPI_EVENT_LOG=1 rpi dev`，另开终端运行 `rpi events tail`。

### 项目本地扩展包

```sh
rpi package link --path ../my-rpi-extension --package my-rpi-extension
rpi package list
rpi package unlink my-rpi-extension
```

项目包保存在 `.rpi/packages/<name>/`，动态库位于 `extensions/`，可同时提供 `skills/`、`prompts/`、`themes/`。它是受信任的本机 Rust 动态库；只登记可信源码。

### 手动加载与安装

```sh
rpi --extension ./target/debug/libmy_rpi_extension.dylib
rpi --extensions-dir ./target/debug
rpi install my-rpi-extension --path .
rpi install my-rpi-extension --build
rpi install my-rpi-extension --github owner/repo --version 1.2.3
```

`--extension`、`--extensions-dir`、`--skill`、`--prompt-template` 均可重复；`RPI_EXTENSIONS_DIR` 也可列出额外目录（Windows 用分号，Unix 用冒号）。

上述命令是独立选项，示例使用 macOS 文件名。使用实际的 crate 名称、仓库和已发布版本。优先用 `--extension` 只加载要验证的库。`--extensions-dir` 会扫描目录，不要指向包含不可信库的共享构建目录。

### 选择更新或移除命令

| 安装来源 | 更新 | 移除 |
| --- | --- | --- |
| `rpi package link` 登记的项目扩展 | 在目标项目用 `rpi extension update 名称` 重建 | `rpi package unlink 名称` |
| 全局仓库或预编译发行版 | `rpi extension update 名称`，保留原构建后端或显式 GitHub 来源 | `rpi uninstall 名称` |
| `rpi install ... --path` 的全局开发副本 | 回到可信源码目录重新构建并安装，自动更新跳过这类副本 | `rpi uninstall 名称` |

省略名称会更新全部符合条件的扩展。旧 `rpi package update` 仍兼容。日常开发只想临时试用新构建时直接用 `rpi dev`，无需反复覆盖全局版本。项目链接和 [Agent Package](/packages/) 的 ZIP 发行格式各有独立的管理流程。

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

项目配置中的相对路径从项目根目录解析，全局 `~/.rpi/agent/settings.json` 中的相对路径从全局 Agent 目录解析。配置路径排在对应约定目录之前，项目资源优先于全局资源，`.rpi` 优先于兼容目录 `.pi`。遇到同名冲突时先用隔离加载确认来源，再恢复团队配置。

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

### 在真实宿主上复查 ABI {#smoke}

在 `pi-rust` 的 `v1.4.0` 源码根目录执行。以下命令使用默认 Cargo 输出路径，若设置 `CARGO_TARGET_DIR`，请将 `RPI_PLUGIN_STUB_PATH` 指向该目录下实际生成的库。

```bash
cargo build --locked -p plugin-stub
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
export RPI_PLUGIN_STUB_PATH="$PWD/target/debug/libplugin_stub.$suffix"
test -f "$RPI_PLUGIN_STUB_PATH" && cargo test --locked -p rpi-extensions --test plugin_stub_smoke -- --include-ignored --nocapture
cargo test --locked -p rpi-plugin-sdk --test safe_macros
```

先确认日志出现 `smoke: loading` 并核对实际路径。若输出 `plugin_stub cdylib not built`，加载测试走了跳过分支，不能据此认定动态库已通过。这个测试验证上游样例，自己的工具还需运行[独立端到端检查](./first-tool.md#run)。

当你让 Agent 帮忙写扩展时，可明确要求它先核对仓库的 SDK 锁定与相邻实现，再实现业务函数、边界测试和注册层。交付时附上真实宿主版本、平台、实际命令、预期与观察结果，单独指出没有验证的系统和降级分支。

## 参考

[注册表与优先级](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/registry.rs) · [工具适配器](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/tool.rs) · [工具结果保留规则](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-agent/src/tool_result_context.rs) · [SDK 回调封装](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/callbacks.rs)

- [pi-rust 扩展作者指南（完整版）](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/docs/extensions/authoring.md)
- [工具描述的模型契约](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)
- [Agent 项目结构](https://github.com/bigfish1913/pi-rust/blob/main/docs/agent/project-structure.md)
- [扩展打包与发布](./publishing.md)
- [如何提交收录](/ecosystem/submit)
