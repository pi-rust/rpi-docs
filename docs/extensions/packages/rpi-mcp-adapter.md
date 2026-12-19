# `rpi-mcp-adapter` — MCP 客户端适配器

`rpi-mcp-adapter` 让 rpi 消费 MCP（Model Context Protocol）服务器：通过持久 stdio 或 Streamable HTTP 连接，把远程工具、资源和更新转换为模型可调用工具。共享连接运行时由 `rpi-mcp-core` 提供，负责连接、资源订阅、有界队列、取消与进程树清理。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-mcp-adapter`（MCP 客户端适配器） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.2.17` |
| crates.io 最新版本 | `0.2.17` |
| 源码 | [packages/rpi-mcp-adapter](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-adapter/README.md) · [crates.io](https://crates.io/crates/rpi-mcp-adapter) |
| 安装（推荐） | `rpi install rpi-mcp-adapter` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-mcp-adapter --github pi-rust/rpi-extension --version 0.2.17` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 377 |
| crates.io 近 90 天下载 | 358 |
| GitHub Release 平台归档下载 | 88（`rpi-mcp-adapter-v0.2.17`，6 个平台归档；清单 `rpi-extension.json` 下载 151） |
| Release 发布时间 | 2026-12-07 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 五个工具

| 工具 | 作用 | 主要参数 |
| --- | --- | --- |
| `mcp_list` | 列出已配置服务器、探测状态、发现工具或获取工具签名 | `{}` 探测已配置服务器；`server`/`url` 发现工具；`probe:false` 只读配置；`tools:["工具名"]` 与 `detail:"full"` 获取签名；`action:"close"` 关闭连接 |
| `mcp_call` | 调用已知工具，保留文本、图片与结构化结果 | `server` 或 `url`、`tool`、`arguments`（默认 `{}`）、`timeoutSeconds` |
| `mcp_forget` | 按服务器、URL 或工具名过期目录缓存 | `server`、`url` 或 `tool`；仅工具名匹配所有目标 |
| `mcp_resource` | 列出、读取、订阅或取消订阅服务器资源 | `server` 或 `url`（必需）、`action`（默认 `list`）、`uri`（read/subscribe/unsubscribe） |
| `mcp_request` | 发送原始 HTTP JSON-RPC 请求用于兼容/诊断 | `url`、`method`、`params`（默认 `{}`）、`id`（默认 1）、`timeoutSeconds`（默认 60）；不管理初始化 |

- 目标参数 `url` 与 `configPath`、`server` 互斥；已配置目标可带可选 `configPath`。
- `timeoutSeconds` 为 1–300 的整数；目标操作默认使用服务器的 `timeout`（默认 60 秒）或直接 URL 的 60 秒。每个服务器可配置 `startupTimeout`（默认 15 秒，受有效请求超时限制）。
- 探测整页默认有独立的 15 秒预算（含尽力而为的 HTTP 会话清理）。
- `tool` 与原始 `method` 必须非空且不超过 200 UTF-8 字节；`arguments` 必须是 JSON 对象。工具目录最多缓存 30 秒，在未命中或收到目录变更通知时刷新。
- 资源读取会扁平化为文本，blob 替换为 base64 大小说明，并截断到 **20,000 UTF-8 字节**加 `\n[truncated]`（不是二进制下载）。

## 配置文件与查找顺序

```json
{
  "mcpServers": {
    "playwright": {
      "command": "node",
      "args": ["server.js", "--extension"],
      "timeout": 60
    },
    "remote": {
      "url": "http://localhost:8931/mcp",
      "headers": {}
    }
  }
}
```

未指定 `configPath` 时按以下顺序解析：

1. `RPI_MCP_CONFIG`（相对路径基于宿主工作区）。
2. agent `settings.json` 中的 `mcp.configPath`（相对路径基于该文件目录）。
3. 宿主授权项目资源时的 `<workspace>/.rpi/mcp.json`，否则回退到 `RPI_CODING_AGENT_DIR/mcp.json` 或 `~/.rpi/agent/mcp.json`。

- 显式 `configPath` 优先，相对路径基于宿主工作区。
- stdio 服务器默认在该工作区启动，除非配置了 `cwd`；相对 `cwd` 基于配置文件目录。
- 服务器配置支持 `toolPolicy` 读写限制：

```json
{
  "mcpServers": {
    "dbx": {
      "command": "dbx-mcp",
      "toolPolicy": {
        "readOnly": ["dbx_list_*", "dbx_describe_*"],
        "deny": ["dbx_execute_*"],
        "preset": "database"
      }
    }
  }
}
```

`readOnly` 是可选白名单（名称或 glob），`deny` 优先；`database` 预设还会拒绝 `*_execute_*`、`*_open_table`、`*_rollback_*`；`"preset":"off"` 可对受信任配置关闭预设。策略在连接前检查，仅作用于所选服务器配置；直接 URL 与原始请求不受该策略约束。WorkrPi 的「设置 → 集成 → 工具与 MCP → MCP 服务器」会把配置写入 `~/.rpi/agent/mcp.json`。

## 资源订阅、生命周期与安全

- 订阅的服务器推送 `notifications/resources/updated` 时，适配器读取资源并在下一个回合边界（`TurnEnd`）作为消息显示，绝不在工具批次中间插入，以保持 assistant 工具调用与 toolResult 相邻。
- 更新按**会话作用域**排队，只注入当前宿主服务的会话；切换会话会丢弃剩余更新。关闭连接或取消订阅会丢弃该订阅生命周期内已排队的更新，防止旧读取迟到入队；重新订阅开始新生命周期。
- 取消订阅总是停止本地投递；若服务器拒绝取消订阅，适配器会关闭该传输以便后续重新订阅时干净启动。
- 宿主拒绝更新消息时，适配器会在后续回合边界重试，直到同一会话与订阅生命周期不再有效。
- **信任与副作用**：只使用受信任配置与端点。stdio 命令以本机环境/cwd 执行；HTTP 目标可收到配置头中的密钥。回环/私网主机允许访问但不受沙箱保护；URL 必须是带主机的 HTTP(S)，不能包含嵌入凭据；直接 URL 与原始请求不能提供配置的认证头。
- 发现与资源操作可能启动进程并初始化连接；远程工具与原始方法可能修改状态。超时/取消不是副作用未发生的证明；调用不会自动重放，结果不确定的写操作不要盲目重试。
- 验证：`cargo test -p rpi-mcp-adapter` 与 `cargo test --locked -p rpi-mcp-adapter registered_schemas`。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-mcp-adapter)
- [WorkrPi MCP 服务器设置](/workrpi/desktop/resources#在功能页里安装配套扩展)
- [rpi-mcp-server（反向：把 rpi 暴露为 MCP 服务器）](/extensions/packages/rpi-mcp-server)
- [rpi-mcp-adapter README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mcp-adapter/README.md)
- [rpi-mcp-adapter 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mcp-adapter)
- [crates.io: rpi-mcp-adapter](https://crates.io/crates/rpi-mcp-adapter)
- [GitHub Release: rpi-mcp-adapter-v0.2.17](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mcp-adapter-v0.2.17)
- [扩展目录](/extensions/catalog)

