# 界面、服务与远程入口

这一组扩展决定你如何与 rpi 交互：终端界面、实时统计、浏览器工作区，以及给其他程序使用的服务器和协议入口。

## rpi-tui

推荐的终端前端，用于驱动原生 `rpi --mode rpc` 会话。它负责编辑器、输入循环、补全和渲染；Agent、工具和对话记录仍由原生 RPC 宿主持有。

### 安装与运行

```sh
rpi install rpi-tui
rpi
```

- 安装后，普通交互启动默认使用 `rpi-tui`。
- 想单次使用内置界面：`rpi --native-tui`。
- 卸载：`rpi uninstall rpi-tui`。
- 也可以从源码运行：

```sh
cargo build --locked --manifest-path packages/rpi-tui/Cargo.toml
./target/debug/rpi-tui --rpi /path/to/rpi
```

### 常用参数与交互

| 参数 / 键 | 作用 |
| --- | --- |
| `--resume` | 在当前项目选择历史会话；Tab 在项目与全部工作区之间切换，可按标题或 ID 过滤 |
| `--session-id ID` | 打开指定原生会话（即使不在 TUI 索引中） |
| `--session-dir DIR` | 覆盖原生会话目录 |
| `--registry PATH` | 覆盖 TUI 会话索引（默认 `~/.rpi-tui/sessions.json`，单写入者） |
| `--tui-mode regular|fullscreen` | 终端回滚缓冲或全屏滚动视口 |
| `--continue` | 打开最新的有内容会话 |
| `--fork SOURCE --fork-entry MESSAGE_ID` | 在指定消息前分叉；`--fork-position at` 让新分支包含该消息 |
| `--no-session` | 不保存会话 |
| Esc | 取消当前运行并丢弃尚未发送的启动提示 |
| Shift+Enter | 换行 |

启动时可直接附带要发送的提示：`rpi-tui "第一条" "第二条"`，或通过插件 `rpi --tui=true "检查当前改动"`。`@FILE` 参数会在启动目录解析并附加到第一轮；PNG/JPEG 原样发送，其他图片转换后发送。

单轮 RPC 提示上限通常为 32 KiB 文本和 4 张图片；支持批量能力的本地宿主可接受最多 63 张小图。限制为单图 1 MiB、总计 2 MiB、边长 2000 像素、总像素 1600 万。

### 与内置界面的差异

- rpi-tui 与 Web、ACP 共用 `rpi-extcore` 的会话、事件和转写服务。
- 支持扩展界面、输入补全、会话恢复、分叉和原生会话文件。
- 作为独立可执行文件时，通过管道与本地 RPC 子进程通信。

## rpi-run-stats

在终端页脚下方增加一行实时统计。使用 `/stats on`、`/stats off`、`/stats` 或按 `F8` 切换。

显示内容：轮次、LLM 调用次数、工具执行次数、输出 tok/s、首 Token 时间、响应时间、最近 60 秒 TPM、输入/输出/缓存 Token、错误数和美元费用。

费用根据模型定价计算并累计；数值、估算和缺少数据的标记与实际测量分开显示。

## rpi-web

浏览器工作区。可以在浏览器里打开项目、管理会话、查看流式回复、回答工具审批、预览项目文件和 Git 差异。

### 安装与启动

```sh
rpi install rpi-web
rpi --webserver=init    # 在当前项目创建 .rpi/web.json
rpi --webserver         # 从该项目启动，默认 http://127.0.0.1:3030
```

`--webserver` 是 0.1.7+ 的推荐入口，`--web` 作为兼容别名。两种方式共用同一份 `.rpi/web.json`。

常用启动参数：

```sh
rpi --webserver --port 3031
rpi --webserver --port 3031 --bind 0.0.0.0
rpi --webserver=/absolute/path/to/web.json
rpi --webserver=help
```

配置文件 `.rpi/web.json` 示例：

```json
{
  "project": "..",
  "rpiBin": "rpi",
  "port": 3030
}
```

读取顺序：内置默认值 → `~/.rpi/agent/web.json` → 启动项目的 `.rpi/web.json` → 命令行参数。JSON 路径相对于配置文件所在目录解析。

常用字段：`project`、`projects`、`projectsRoot`、`rpiBin`、`assets`、`bind`、`port`、`sessionDir`、`registry`、`allowedHosts`、`hostArea`。未知字段或无效 JSON 会导致启动错误。

### 浏览器工作区功能

- 项目与会话：新建/添加项目（浏览器新增目录需位于 `projectsRoot` 内）、按标题/项目/标签搜索会话（`Ctrl/Cmd + K`）、置顶、归档、标签。
- 对话：流式回复、思考过程、工具结果卡片、追问队列（可编辑、取消、立即发送）、停止运行、失败/中断后的继续按钮、时间线导航、消息搜索（`Ctrl/Cmd + F`）。
- 交互：问题卡和审批卡占据输入区位置，支持单选/多选/填空、实时倒计时、取消与提交。
- 文件：项目文件树、变更（已暂存/未暂存差异）、相关文件（本会话 `read`/`write`/`edit` 触碰过的文件）、只读预览与下载。
- 展示：Todo 卡片合并连续更新、子 Agent 任务报告卡、Ask 问题与回答卡片、工具名称原生/映射切换、长命令折叠、`Worked for…` 用时。
- 外观：English / 简体中文、明暗主题、移动端软键盘适配。

Web 只能只读预览项目文件；Agent 通过工具修改项目。模型凭据和 Web 登录密码是两件事：前者授权模型请求，后者（`RPI_WEB_PASSWORD`）保护工作区访问。

### 局域网与反向代理

```sh
export RPI_WEB_PASSWORD='replace-with-a-long-password'
export RPI_WEB_ALLOWED_HOSTS='192.168.1.10:3030,127.0.0.1:3030,localhost:3030'
rpi-web --project /work/my-project --rpi-bin /path/to/rpi --bind 0.0.0.0 --port 3030
```

- `RPI_WEB_ALLOWED_HOSTS` 为逗号分隔的 Host 值（主机名或 IP + 实际端口，不含协议和路径）。
- 默认只允许 `127.0.0.1:<port>` 和 `localhost:<port>`。
- 放在 HTTPS 反向代理后时，把公网域名加入允许列表，保留浏览器 Host 头，设置 `X-Forwarded-Proto: https`，并关闭 SSE 缓冲。
- 环境变量在启动时读取，修改后重启；程序不自动加载 `.env`。

### 独立可执行文件与容器部署

从 GitHub Releases 下载 `rpi-web-standalone-*` 归档（Windows x64、Linux GNU x64/ARM64、Linux musl x64、macOS Intel/Apple Silicon），把 `rpi` 和 `rpi-web` 放在一起或指定 `--rpi-bin`。归档包含完整的 `assets/` 目录，可用于外部前端覆盖。

预编译归档不需要 Rust 或 Node.js；Git 功能要求服务进程 PATH 中有 Git。musl 扩展需要 musl 宿主的 rpi，GNU 与 musl 库不能互换。

### 持久化

- 会话索引、标题、置顶和归档保存在 `sessions.json`（默认 `~/.rpi-web/sessions.json`）；项目目录保存在同级的 `projects.json`。
- 原生对话记录由宿主保存在原生会话目录，或 `--session-dir` 指定的目录。
- 升级前先结束活动任务、备份这些数据目录并停止 Web；替换可执行文件和匹配的 `assets/`，保持项目、索引、会话目录和服务用户不变。

### 排错

| 现象 | 检查 |
| --- | --- |
| `rpi --webserver` 进入终端聊天 | 未安装或未加载 `rpi-web`；安装后重启 rpi |
| 页面空白或 JS/CSS 404 | `--assets` 是否包含 `index.html` 与嵌套 `assets/`，更新完整前端包 |
| 局域网访问被拒绝 | 绑定地址、端口连通性、`RPI_WEB_ALLOWED_HOSTS` 中的主机与端口 |
| 登录成功但模型调用失败 | 模型授权与 Web 密码独立；检查服务用户的凭据和模型 |
| 重启后历史缺失 | 注册表、原生会话目录、项目路径和服务用户是否保持不变 |
| 无法添加已有目录 | 浏览器添加的目录必须位于 `--projects-root` 内，其他目录用 `--add-project` |

## rpi-server

通过 JSON-RPC 2.0 监听器提供原生 rpi RPC 会话。同一套方法支持：

- TCP + 换行分隔 JSON（默认 `127.0.0.1:9800`）
- WebSocket（每帧一个 JSON 消息）
- WebSocket over TLS（WSS）

### 启动

```sh
rpi install rpi-server
rpi --server
rpi --server --server-ws --port 9800
rpi --server --server-ws --port 9800 \
  --server-tls-cert cert.pem --server-tls-key key.pem
```

- WSS 可加 `--server-tls-client-ca` 要求客户端证书。
- 客户端使用系统信任根校验服务端；WSS 监听器可在新连接中使用替换后的证书，重载失败保留上一份有效配置。
- 也可以在会话内调用 `rpc_server` 工具，例如 `{"action":"start","transport":"ws","port":9800}`，保存返回的 `id` 给 `rpc_client`、`rpc_server` 的 status/stop 使用。
- 令牌可控制会话，请勿公开令牌与状态输出。TCP 和明文 WebSocket 不加密传输。

### 会话方法

| 方法 | 行为 |
| --- | --- |
| `start_session` | 使用监听器的启动设置启动原生子会话，返回 `sessionId` |
| `send` | 向指定会话写入一条原生 RPC 命令 |
| `subscribe` / `unsubscribe` | 订阅/取消订阅实时事件 |
| `list_sessions` | 返回当前子会话句柄 |
| `stop_session` | 停止并回收子会话 |
| `server_status` | 返回监听器状态（含 token） |
| `ping` | 检查 JSON-RPC 处理器 |

`send` 的确认只表示已转发；进度和结算通过事件获得。需要实时流时先订阅再发命令。任务结束时及时停止子会话和监听器。

## rpi-http

仅 API 的 HTTP/SSE 服务，与 `rpi-http-service` 独立可执行文件共享 `rpi-httpcore` 的配置和路由。

```sh
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
rpi --http=/path/to/http.json --port 3031
rpi --http=help
```

- 暴露 `/api/v1` 与 SSE，使用共享的 Cookie 认证和 Host/Origin 检查。
- 访问认证：`RPI_HTTP_PASSWORD`；允许的 Host：`RPI_HTTP_ALLOWED_HOSTS`。
- 独立运行：`rpi-http-service --project /path/to/project --rpi-bin /path/to/rpi --port 3030`。
- 每个进程只能选择一种服务模式；`--http` 不能与 `--webserver`、`--web`、`--server`、`--webui`、`--acp`、`--mcp` 同时使用。
- HTTP 服务拥有自己的活动会话注册表和原生子会话；加载插件的 Agent 会话与这些子会话相互独立。

## rpi-acp

把 rpi 作为 ACP Agent 接入 Zed、Open WebUI Computer 或其他支持 Agent Client Protocol 的客户端。

```sh
rpi install rpi-acp
```

### 配置 Zed

在 Zed 的 `settings.json` 中添加自定义外部 Agent：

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

- 可附加普通 rpi 参数，例如 `["--acp", "--model", "gateway/model"]`。
- Windows 下如果 `rpi.exe` 不在 PATH，请填完整路径。
- 需要跳过 bash/write/edit 审批时，在参数中加入 `--bypass`。
- `rpi-acp` 默认为子会话启用 `rpi-permission-gate`，因此 Zed 中会出现权限审批；`--bypass` 可关闭。

### 配置 Open WebUI Computer

让 Computer 启动 `rpi --acp`（建议使用绝对路径）。宿主必须加载 `rpi-acp` 并配置好模型。连接为 stdin/stdout JSON-RPC；容器部署时需把运行时、扩展库、凭据和项目挂载/配置到启动 rpi 的容器中。可用环境变量：

| 变量 | 用途 |
| --- | --- |
| `RPI_ACP_NO_AUTO_REGISTER_ZED=1` | 禁止自动注册 Zed 设置 |
| `RPI_ACP_SESSION_DIR` | 持久化 ACP 会话历史的目录 |
| `RPI_CODING_AGENT_DIR` | rpi 配置目录 |
| `RPI_BIN` | 覆盖子 rpi 可执行文件路径 |

### 会话与能力

- 每个 ACP 会话启动一个 `rpi --mode rpc` 子进程。
- 支持 `session/load` 和 `session/resume`；备份时把 `.progress.jsonl` 与原生会话记录放在一起。
- 模型/思考等级通过 ACP `configOptions` 选择，值使用 `provider/model`。
- 客户端支持问题时使用 ACP Elicitation；否则使用私有问题扩展或取消。
- 权限请求映射为 `session/request_permission`。
- 支持客户端提供的 MCP 工具（stdio 与 Streamable HTTP）。
- 不支持的部分以客户端能力和宿主版本为准；旧宿主可能不包含实时配置观察等特性。

## rpi-ui-adapter

通过 ACP 把 rpi 连接到现有 Web 界面，目前提供 Open WebUI 适配器：

```sh
rpi install rpi-ui-adapter
rpi --webui=openwebui
```

适合把 rpi 作为 Open WebUI 的执行后端，而不是使用 rpi-web 自带界面。

## 排错

| 现象 | 处理 |
| --- | --- |
| 扩展没有生效 | 安装后是否重启 rpi 或执行 `/reload`；检查宿主与扩展 ABI 版本 |
| Web 端口冲突 | 使用 `--port` 换端口，或检查已有服务 |
| ACP 客户端连不上 | 确认 `rpi --acp` 可独立运行、模型已配置、扩展已加载 |
| 远程连接不安全 | 只监听回环地址，或放在 HTTPS 反向代理与访问控制之后 |
| 需要诊断 | 分别查看 `rpi-server` 状态、rpi-web 日志输出，以及 rpi 的 `RPI_AGENT_DIAGNOSTICS` |
