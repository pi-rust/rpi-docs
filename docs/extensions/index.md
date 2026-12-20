# rpi 扩展

rpi 扩展是 Rust 原生动态库（`cdylib`），通过稳定的 C ABI（`rpi-plugin-sdk`）加载进 `rpi` 宿主。安装一个扩展后，它可以在所有会话中增加工具、斜杠命令、模型供应商、界面组件、事件处理器或服务入口——而无需修改 CLI 本体。

[扩展目录（35 个，含下载量与源码）](./catalog.md) · [编写扩展](./authoring.md) · [打包与发布](./publishing.md) · [如何收录](/ecosystem/submit)

## 生态规模（统计快照）

| 指标 | 数值 |
| --- | --- |
| 官方目录可安装扩展 | 35 个，4 个分类 |
| crates.io 累计下载合计 | 12,857 |
| crates.io 近 90 天下载合计 | 12,066 |
| 当前版本 GitHub Release 平台归档下载合计 | 1,356 |
| 官方构建平台 | Windows x64、Linux GNU x64 / ARM64、Linux x64 musl（部分 GNU-only 除外）、macOS Intel / Apple Silicon |
| 统计日期 | 2026-12-20（详细数据见[扩展目录](./catalog.md)，实时值以 crates.io 与 GitHub 为准） |

## 扩展能做什么

rpi 扩展基于能力检测：只调用宿主明确提供的可选能力，缺少能力时返回错误或降级。常见能力包括：

| 能力 | 说明 | 代表扩展 |
| --- | --- | --- |
| 工具（Tool） | 注册模型工具，管理[执行、取消和释放](/extensions/lifecycle#tools) | `rpi-todo`、`rpi-mcp-adapter`、`rpi-websearch` |
| 命令与补全（Command） | 注册斜杠命令和输入补全，把模板或动作接入交互界面 | `rpi-plan-mode`、`rpi-btw`、`rpi-optchat` |
| 事件处理器（Event Handler） | 监听[生命周期事件](/extensions/lifecycle)，在启动检查或工具审批时阻止特定操作 | `rpi-permission-gate`、`rpi-langfuse` |
| 资源发现（Resources） | 动态提供技能、提示词、主题等路径 | `rpi-tui`、主题扩展 |
| 模型供应商（Provider） | 注册新的模型供应商、目录与认证策略 | `rpi-provider` |
| 渲染器与 UI 组件 | 增加状态行、面板、对话框或界面入口 | `rpi-run-stats`、`rpi-voice` |
| 服务入口（stdio / 网络） | 接管 stdio 或启动本地服务，为外部客户端提供 rpc/HTTP/ACP/MCP/A2A 接口 | `rpi-acp`、`rpi-http`、`rpi-mcp-server`、`rpi-a2a` |

## 按需求选扩展

| 我想… | 推荐扩展 | 详细说明 |
| --- | --- | --- |
| 获得完整现代终端界面 | `rpi-tui` | [rpi-tui](/extensions/packages/rpi-tui) |
| 实时查看速度、Token 与费用统计 | `rpi-run-stats` | [rpi-run-stats](/extensions/packages/rpi-run-stats) |
| 在浏览器中使用 rpi | `rpi-web` | [rpi-web](/extensions/packages/rpi-web) |
| 把 rpi 接入 Zed / ACP 客户端 | `rpi-acp` | [rpi-acp](/extensions/packages/rpi-acp) |
| 把 rpi 接到 Open WebUI | `rpi-ui-adapter` | [rpi-ui-adapter](/extensions/packages/rpi-ui-adapter) |
| 从另一台机器操作终端会话 | `rpi-server` | [远程会话指南](/extensions/guides/remote) |
| 提供编程接口（RPC / HTTP） | `rpi-server` / `rpi-http` | [rpi-server](/extensions/packages/rpi-server) · [rpi-http](/extensions/packages/rpi-http) |
| 让 Agent 规划后再动手 | `rpi-plan-mode` | [rpi-plan-mode](/extensions/packages/rpi-plan-mode) |
| 长时间持续推进一个目标 | `rpi-goal` | [rpi-goal](/extensions/packages/rpi-goal) |
| 跟踪会话任务清单 | `rpi-todo` | [rpi-todo](/extensions/packages/rpi-todo) |
| 委派子任务 / 并行协作 | `rpi-subagents` / `rpi-orchestrator` | [rpi-subagents](/extensions/packages/rpi-subagents) · [rpi-orchestrator](/extensions/packages/rpi-orchestrator) |
| 复用版本化工作流 | `rpi-workflow` | [rpi-workflow](/extensions/packages/rpi-workflow) |
| 在运行中提问或请求确认 | `rpi-ask-user` / `rpi-permission-gate` | [rpi-ask-user](/extensions/packages/rpi-ask-user) · [rpi-permission-gate](/extensions/packages/rpi-permission-gate) |
| 运行长命令、开发服务器 | `rpi-background-tasks` | [rpi-background-tasks](/extensions/packages/rpi-background-tasks) |
| 浏览历史记忆或旁问 | `rpi-optchat` / `rpi-btw` | [rpi-optchat](/extensions/packages/rpi-optchat) · [rpi-btw](/extensions/packages/rpi-btw) |
| 组合多步工具调用 | `rpi-codemode` | [rpi-codemode](/extensions/packages/rpi-codemode) |
| 代码索引、诊断与精确编辑 | `rpi-codegraph` / `rpi-lens` / `rpi-edit-diagnostics` | [rpi-codegraph](/extensions/packages/rpi-codegraph) · [rpi-lens](/extensions/packages/rpi-lens) · [rpi-edit-diagnostics](/extensions/packages/rpi-edit-diagnostics) |
| 联网搜索与抓取网页 | `rpi-websearch` / `rpi-webfetch` | [rpi-websearch](/extensions/packages/rpi-websearch) · [rpi-webfetch](/extensions/packages/rpi-webfetch) |
| 连接 MCP 服务器 / 对外提供 MCP | `rpi-mcp-adapter` / `rpi-mcp-server` | [rpi-mcp-adapter](/extensions/packages/rpi-mcp-adapter) · [rpi-mcp-server](/extensions/packages/rpi-mcp-server) |
| 接入飞书 / 企业微信机器人 | `rpi-im-message` | [rpi-im-message](/extensions/packages/rpi-im-message) |
| 接入更多模型供应商 | `rpi-provider` | [rpi-provider](/extensions/packages/rpi-provider) |
| 语音输入与朗读 | `rpi-voice` | [rpi-voice](/extensions/packages/rpi-voice) |
| 操作 Office 文档 | `rpi-office` | [rpi-office](/extensions/packages/rpi-office) |
| 追踪与评测（Langfuse） | `rpi-langfuse` | [rpi-langfuse](/extensions/packages/rpi-langfuse) |
| 节点发现 / 自托管群聊 / A2A 任务服务 | `rpi-node` / `rpi-mess` / `rpi-a2a` | [rpi-node](/extensions/packages/rpi-node) · [rpi-mess](/extensions/packages/rpi-mess) · [rpi-a2a](/extensions/packages/rpi-a2a) |

## 安装机制

### 常用命令

```sh
# 安装最新稳定版（crates.io → 仓库元数据 → GitHub Release 预编译）
rpi install rpi-mcp-adapter

# 指定版本、显式官方仓库
rpi install rpi-todo --version 0.3.7
rpi install rpi-goal --github pi-rust/rpi-extension

# 更新与卸载
rpi extension update                 # 更新全部可更新扩展
rpi extension update rpi-todo       # 更新指定扩展
rpi extension update --cdn https://cdn.example/
rpi uninstall rpi-todo

# 本地源码安装与调试
rpi install my-extension --path ../my-extension --force
rpi install my-extension --build --force
rpi dev                              # 扩展源码目录内 watch + 热重载
rpi dev-local                        # 隔离模式
rpi package link --path ../my-extension --package my-extension
```

安装后重启 `rpi` 或执行 `/reload`，扩展会在后续会话加载。更多资源管理细节见 [rpi 资源管理](/rpi/resources)。

### 预编译安装链路

1. 从 crates.io 解析包与版本（未指定版本时选择最新未撤回稳定版），通过包 `repository` 元数据定位 GitHub 仓库。
2. 读取 `<包名>-v<版本>` Release 中的 `rpi-extension.json`（schema v1）。
3. 按精确目标三元组匹配预编译归档（GNU 与 musl 分开、MSVC 与 GNU 分开、x86_64 与 aarch64 分开）。
4. 校验 `name`、`version`、`repository`、`tag`、`source_commit`、SDK 版本与 `plugin_abi`。
5. 下载归档，校验归档大小与 SHA-256，解压声明的库文件，再校验库文件 SHA-256。
6. 以事务方式写入 `~/.rpi/agent/extensions`（或 `RPI_CODING_AGENT_DIR` 指定的目录）并记录版本、仓库、平台、源码提交、SDK ABI 与校验值。

发布者必须先上传所有平台归档，最后上传 `rpi-extension.json`。清单缺失、平台缺失或校验失败会直接失败，不会自动退回源码编译；需要时显式使用 `--build` 或 `--path`。完整协议见 [打包与发布](./publishing.md)。

## 版本、ABI 与平台兼容性

- 扩展与 `rpi-plugin-sdk` ABI 绑定：当前官方工作区锁定 SDK `=0.31.0`，Rust 最低版本 1.88；宿主与扩展必须使用兼容 SDK/ABI，预编译安装会在写入前检查。
- 不同扩展独立版本发布，不使用仓库的全局 latest Release；版本标签不可变，同一版本归档保持相同字节。
- 官方构建覆盖 Windows x64、Linux GNU x64 / ARM64、Linux x64 musl、macOS Intel / Apple Silicon。带原生系统依赖的扩展（如 `rpi-voice` 依赖 ALSA、OpenSSL、sherpa-onnx）仅提供 GNU 构建。
- 扩展可以随包携带受校验的运行时附属文件（`runtime-assets.json` 列出路径、大小与 SHA-256；单文件 ≤128 MiB，总量 ≤256 MiB，条目 ≤128）。
- 某些扩展要求较新的宿主能力（例如 `rpi-btw` 需要 rpi 0.6.0+ 的 SideQuestion 协议，`rpi-codemode` 需要 ToolProgram action 30 的六项能力）；宿主缺失时会明确失败或降级，而不是崩溃。

## 安全模型

- 原生扩展以当前用户权限运行，不是 OS 沙箱；只安装来源可信的扩展，安装前核对仓库、版本、权限与校验值。
- 模型面向的工具描述和参数 Schema 是公开契约的一部分（见 [工具描述规范](https://github.com/pi-rust/rpi-extension/blob/main/docs/tool-guidance.md)）。
- 联网工具会拒绝私有/本地地址或要求显式授权；涉及外部写入、机器人发帖、数据库、远程执行、文件上传的扩展均在各自详情页列出限制与核对要求。
- 宿主注入的保留上下文（`__rpi`）不属于模型参数；扩展必须容忍额外顶层字段并尊重宿主边界。
- 第三方扩展也可以通过 `--github OWNER/REPO` 安装，或按 [如何收录](/ecosystem/submit) 提交到官网目录。

## 官方仓库与发布

`pi-rust/rpi-extension` 是官方扩展的 crates.io 与 GitHub Release 发布仓库：

- `packages/<name>/`：每个扩展的源码、README 与测试；[扩展目录](./catalog.md) 中每个名称都链接到详情页和源码目录。
- `catalog/packages.json`：目录清单，记录安装命令、版本、仓库与预编译清单 URL。
- `docs/`：预编译分发协议、工具描述规范、GitHub-only 发布流程、MCP 与 UI 适配说明等。
- 发布入口：`Version and publish crates`（`release-cargo.yml`，`dry-run` / `prepare` / `publish`）、`Publish GitHub extensions`（仅 GitHub 补发）、`release-assets.yml`、`release-web.yml` 与可选 RustFS/CDN 镜像。

详细发布流程与校验命令见 [打包与发布](./publishing.md)；第三方收录见 [如何收录](/ecosystem/submit)。

## 分类文档

| 分类 | 文档 | 扩展 |
| --- | --- | --- |
| 终端、界面与服务入口 | [使用指南](./guides/frontends.md) | `rpi-tui`、`rpi-run-stats`、`rpi-web`、`rpi-server`、`rpi-http`、`rpi-acp`、`rpi-ui-adapter` |
| 任务、规划与协作 | [使用指南](./guides/agent-workflow.md) | `rpi-plan-mode`、`rpi-goal`、`rpi-todo`、`rpi-optchat`、`rpi-btw`、`rpi-ask-user`、`rpi-permissions`、`rpi-permission-gate`、`rpi-subagents`、`rpi-orchestrator`、`rpi-workflow`、`rpi-background-tasks` |
| 代码、搜索与联网 | [使用指南](./guides/code-and-web.md) | `rpi-codemode`、`rpi-codegraph`、`rpi-lens`、`rpi-edit-diagnostics`、`rpi-websearch`、`rpi-webfetch` |
| 模型、消息与平台集成 | [使用指南](./guides/integrations.md) | `rpi-mcp-adapter`、`rpi-mcp-server`、`rpi-im-message`、`rpi-provider`、`rpi-voice`、`rpi-office`、`rpi-langfuse`、`rpi-node`、`rpi-mess`、`rpi-a2a` |

## 相关文档

- [第一个 Rust 工具扩展](./first-tool.md) · [Provider 与 OAuth 开发](./provider-authoring.md) · [扩展生命周期](./lifecycle.md)

- [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)：在桌面资源中心安装和选择扩展
- [扩展编写指南](./authoring.md)：ABI、工具生命周期、最佳实践与本地调试
- [扩展打包与发布](./publishing.md)：预编译分发协议、manifest、CI 与 CDN
- [Agent Packages](/packages/)：把扩展、技能与指令组合成完整 Agent
- [如何收录](/ecosystem/submit)：把第三方扩展收录到官网目录
