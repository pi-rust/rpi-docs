# `rpi-acp` — ACP 客户端接入

`rpi-acp` 让 rpi 作为外部 Agent 运行在 Zed、Open WebUI Computer 或其他支持 Agent Client Protocol（ACP）的客户端中，提供流式回复、工具调用交互、权限请求、会话持久化、恢复与取消。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-acp`（ACP 客户端接入） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.2.29` |
| crates.io 最新版本 | `0.2.29` |
| 源码 | [packages/rpi-acp](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-acp/README.md) · [crates.io](https://crates.io/crates/rpi-acp) |
| 安装（推荐） | `rpi install rpi-acp` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-acp --github pi-rust/rpi-extension --version 0.2.29` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 739 |
| crates.io 近 90 天下载 | 739 |
| GitHub Release 平台归档下载 | 40（`rpi-acp-v0.2.29`，6 个平台归档；清单 `rpi-extension.json` 下载 42） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 主要能力

- **标准 ACP v1 stdio 服务**：在 `--acp` 模式下接管进程 stdio，处理 `initialize`、`session/new`、`session/prompt`、`session/cancel`、`session/load`、`session/resume`、`session/list`、`session/set_config_option`。
- **原生会话后端**：每个 ACP 会话由一个 `rpi --mode rpc` 子进程支撑，运行在客户端指定的 `cwd`；宿主进程本身不发模型调用，工具、模型、认证、技能与扩展行为与交互式 rpi 一致。
- **会话持久化**：新会话使用稳定 UUID，原生 JSONL 历史保存在 `~/.rpi/agent/acp/sessions`（可用 `RPI_ACP_SESSION_DIR` 覆盖为绝对目录）。`session/load` 恢复上下文并回放当前分支；`session/resume` 只恢复上下文；`session/list` 发现已保存会话。
- **配置选项**：模型与 Provider 以 `provider/model` 形式通过 `model` 配置项选择；思考等级使用 `thinking`（类别 `thought_level`）。支持实时配置观察并在变更时发送 `config_option_update`。
- **客户端 MCP 工具**：支持客户端提供的 stdio 与 Streamable HTTP MCP 工具。
- **权限与提问**：权限请求映射为 `session/request_permission`；支持 ACP Elicitation 的客户端可回答 `ask_user` 问题，否则使用私有问题扩展或取消。
- **独立桥接**：`rpi-acp-bridge` 独立可执行文件与扩展共享同一服务实现；可用 `RPI_BIN` 指定原生宿主。
- **工具名称保真**：原生程序化工具名在 `ToolCall.name` 与更新中原样保留，不发明别名；缺失、null 或非字符串名称被省略。

## 安装与接入

```sh
rpi install rpi-acp
# 或从仓库源码
task install
```

**Zed**：在 Zed 的 `settings.json` 中添加自定义外部 Agent（`agent: open settings` → External Agents → Add Agent → Custom）：

```json
{
  "agent_servers": {
    "rpi": {
      "type": "custom",
      "command": "rpi",
      "args": ["--acp"]
    }
  }
}
```

- 可在 `args` 中传入普通 rpi 参数，例如 `["--acp", "--model", "gateway/model"]`。
- Windows 下若 `rpi.exe` 不在 PATH，请填完整路径。
- `rpi-acp` 默认为子会话启用 `rpi-permission-gate`，Zed 中会出现权限审批；加 `--bypass` 可跳过这些审批。保存配置后重启 Zed，再从 Agent 面板新建 rpi 线程。

**Open WebUI Computer**：让 Computer 的 native ACP agent 启动 `rpi --acp`（建议使用绝对路径）。宿主必须加载 `rpi-acp` 并配置好 Provider/模型。连接为 stdin/stdout JSON-RPC；容器部署时需把运行时、扩展库、模型配置和项目挂载到启动 rpi 的容器中，且 `session/new.cwd` 对应的路径必须存在。

## 配置与环境变量

| 变量 | 用途 |
| --- | --- |
| `RPI_ACP_NO_AUTO_REGISTER_ZED=1` | 禁止自动注册 Zed 设置 |
| `RPI_ACP_SESSION_DIR` | 持久化 ACP 会话历史的绝对目录 |
| `RPI_CODING_AGENT_DIR` | rpi 配置目录 |
| `RPI_BIN` | 覆盖子 rpi 可执行文件路径 |
| `RPI_ACP_NO_PERMISSION_GATE=1` | 不让 ACP 自动添加权限门参数（不覆盖显式 `RPI_PERMISSION_GATE=1`） |

备份或恢复会话时，请保留每个会话的整个目录；声明 `assistant-progress-v1` 的原生记录还需要同名的 `<transcript>.progress.jsonl` 文件放在旁边。

## 会话持久化与恢复细节

- ACP 0.1.1 及更早版本创建的会话是临时的（`--no-session`），后端退出后无法恢复。
- `session/close` 停止已连接的会话并保留对话记录，以便之后 `load`/`resume`；未知会话 ID 返回 `-32602`。
- 新 `load/resume` 在启动原生宿主前定位已保存记录；会话发现最多考虑 256 个工作区目录和 32768 个其他条目，并有 2 秒协作扫描预算；超出预算返回会话错误。
- 回放由核心层准备与校验后再发送 ACP 更新：原生分页每次最多 128 条消息 / 8 MiB 序列化回复；临时页 spool 最大 512 MiB（Unix 权限 0600），准备阶段限时 30 秒。
- 过大、不完整或变化中的历史会返回会话错误，而不是截断成功；已附加后端在回放出错时仍存活，回放写入失败会结束 ACP 连接。
- 旧宿主不提供 `get_messages` 时回退为有界原生文件读取（总计 64 MiB，每行 8 MiB）。
- 初始化声明 `sessionCapabilities.list`，`session/list` 支持按 `cwd` 过滤与游标分页（线协议固定 50 条/页）。

## 限制与已知行为

- **不是安全沙箱**：ACP Agent 是以当前用户权限运行的本机 CLI，权限交互取决于客户端与 Agent 自身策略。
- **客户端能力决定体验**：问题、回放、取消、MCP 工具和配置更新都取决于客户端声明与宿主版本。
- **早期版本限制**：0.2.x 的 Codex / OpenCode 在 60 秒 smoke 截止内尚未完成完整回复；Claude 已完成真实握手与提示，详见上游 README 的验收记录。不要仅凭握手成功判断模型可用。
- `Usage` 更新只报告原生上下文估算与窗口，不发明美元费用；部分适配器（如 Web）会重建累计消息，不属于原始 RPC 帧保证。
- 需要非空 MCP 配置时，需要兼容版本的原生 external-tool 宿主；只升级桥接程序不会自动升级宿主。
- ACP 会话暂不支持与 RPI 相同的 Fork/Clone、资源安装、队列、压缩或多模态能力。

## 相关链接

- [界面与服务指南](/extensions/guides/frontends#rpi-acp)
- [WorkrPi 智能体与 ACP 后端](/workrpi/desktop/agents)
- [rpi-ui-adapter（Open WebUI）](/extensions/packages/rpi-ui-adapter)
- [rpi-permission-gate](/extensions/packages/rpi-permission-gate)
- [rpi-acp README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-acp/README.md)
- [rpi-acp 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-acp)
- [crates.io: rpi-acp](https://crates.io/crates/rpi-acp)
- [GitHub Release: rpi-acp-v0.2.29](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-acp-v0.2.29)
- [扩展目录](/extensions/catalog)

