---
description: "在开发机安装 rpi-server，用另一台电脑的 rpi --connect 连接会话。通过双终端示例核对身份认证、SSH 隧道和事件订阅。"
---

# 用 rpi-server 连接远程会话

要在笔记本上操作开发机里的项目，**在开发机安装 `rpi-server` 扩展，在笔记本运行 `rpi --connect`**。项目、模型凭据、工具和会话文件都留在开发机。命令和文件操作也在开发机上执行，使用启动服务的系统账户权限。

| 你要做什么 | 使用哪个入口 |
| --- | --- |
| 在另一个终端对话、切换模型、查看工具 | [用两个终端试跑](#quick-start)，跨机器时加 [SSH 隧道](#ssh) |
| 在已有 rpi 会话中启动和管理多个子会话 | [`rpc_server` 和 `rpc_client` 工具](/extensions/packages/rpi-server#tools) |
| 从程序或浏览器接收实时事件 | [TCP、WS、WSS 的选择](/extensions/packages/rpi-server#transport)和[完整 JSON-RPC 示例](/extensions/packages/rpi-server#protocol) |
| 连接 WorkrPi 的桌面工作区 | 参阅 [WorkrPi 工作协同与远程节点](/workrpi/desktop/collaboration)，该入口使用独立的节点协议 |

## 用两个终端试跑 {#quick-start}

### 1. 在服务端准备项目和模型

在打算让 Agent 操作的项目目录打开终端 A。先按[配置与模型](/rpi/configuration)设置好模型和凭据，再执行以下命令。

```sh
rpi auth check
rpi install rpi-server --github pi-rust/rpi-extension --version 0.3.15
rpi --server --bind 127.0.0.1 --port 9800
```

`rpi --server` 启动无头会话。加载的 `rpi-server` 在会话启动时打开监听端口。使用默认地址和端口时，最后一条命令可简写为 `rpi --server`。单独运行 `rpi --mode rpc` 只会从标准输入读取命令。

确认启动输出中有 **TCP**、`127.0.0.1:9800` 和自动生成的 `token`。保持终端 A 运行，手动复制令牌供下一步使用。看到进程在运行或 `ready` 消息还不能证明监听成功。令牌允许持有者控制会话，请勿分享启动日志或截图。

### 2. 在客户端连接

在同一台机器打开交互式终端 B。客户端只需安装 rpi。下面的 Bash 示例隐藏令牌输入，仅在子 Shell 内设置环境变量，退出后自动清除。

```bash
(
  read -rs -p 'Server token: ' RPI_SERVER_TOKEN &&
  printf '\n' &&
  export RPI_SERVER_TOKEN &&
  rpi --connect 127.0.0.1:9800
)
```

`--connect` 接受 `主机:端口`，只使用 TCP。客户端优先读取 `--token`，再读取 `RPI_SERVER_TOKEN`，忽略空白环境变量。直接把令牌写进命令可能在进程列表或 Shell 历史中留下记录。

连接后，客户端自动认证、创建一个 `rpi --mode rpc` 子进程、订阅事件并读取初始状态。它跳过本机模型、扩展和会话的加载。每次新连接都会请求一个新子会话。

### 3. 检查会话并退出

1. 输入 `/state` 刷新模型与思考等级，再输入 `/tools` 查看服务端启用的工具。这两步无需发起模型请求。
2. 输入「请只回复连接成功，不要调用工具」。看到流式回复后，说明服务端模型也能工作。这一步会使用服务端的模型额度。
3. 输入 `/exit`。客户端会请求停止自己创建的子会话。终端 A 仍可接受其他连接。确认其他人已退出后，在终端 A 按 `Ctrl+C` 停止服务。

## 通过 SSH 跨机器连接 {#ssh}

在开发机上按第一步启动服务，保持 `127.0.0.1:9800`。在笔记本上将 `devbox` 换成可以登录开发机的 SSH 主机别名或 `用户名@主机名`，然后运行以下命令。

```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:19800:127.0.0.1:9800 devbox
```

保留这个 SSH 窗口。在笔记本另开终端，使用第二步的 Bash 示例，将最后一条命令改成 `rpi --connect 127.0.0.1:19800`，输入开发机的监听令牌。SSH 把笔记本的 `19800` 端口转发到开发机的 `9800` 端口。退出远程会话后，在 SSH 窗口按 `Ctrl+C` 关闭隧道。

TCP 令牌只负责认证。直接将 `--bind` 改为 `0.0.0.0` 会向所有 IPv4 网卡开放明文服务。使用隧道时无需开放开发机的 `9800` 入站端口。需要浏览器直连时请使用 [WSS 与证书配置](/extensions/packages/rpi-server#tls)。

## 远程终端命令 {#commands}

| 操作 | 效果 |
| --- | --- |
| 输入文本并按 `Enter` | 发送提示，显示回复与工具事件 |
| `/state`、`/tools` | 前者刷新状态，后者显示当前工具列表，不修改工具权限 |
| `/model <id>` | 切换到服务端可用的模型。可在服务端用 `rpi --list-models` 查找模型 ID |
| `/thinking <level>` | 调整思考等级，例如 `/thinking medium`。可用等级取决于模型 |
| `/abort` | 请求中止当前运行，保留会话。已执行的操作不会撤销 |
| `/help` | 显示当前客户端支持的命令 |
| `/exit`、`/quit`、`/q` | 退出并请求回收子会话 |
| `Ctrl+C` | 运行中请求中止，空闲且没有对话框时退出 |

远程终端不提供依赖本地会话树或资源加载的 `/tree`、`/fork`、`/switch`、`/export`、`/name` 和 `/reload`。`--connect` 也不能与 `--console`、`--mini` 或 `--host` 同时使用。

## 连接与会话排障 {#troubleshooting}

| 现象 | 检查与处理 |
| --- | --- |
| `No API key` 或启动后没有监听地址 | 在服务端检查模型配置和 `rpi auth check`。确认当前账户安装了扩展，启动参数未禁用扩展，安装后已重启 rpi |
| `Address already in use` 或连接被拒绝 | 确认实际监听地址。端口被占用时用 `--port 9899`，同步调整客户端或隧道的目标端口 |
| `authentication required` 或 `invalid token` | 取本次启动的令牌，检查是否有旧的 `--token` 覆盖环境变量。令牌错误后需重新连接 |
| 能连上端口但终端无响应 | 确认服务端使用 TCP，客户端在真实交互终端运行。WS、WSS 和 HTTP 端口都不能用于 `--connect` |
| `/state` 正常，但提示没有回复 | 检查服务端子进程输出、模型授权和网络。若只在旧客户端看不到流式文字，检查[消息更新模式](/extensions/packages/rpi-server#events) |
| 断线后重连出现新会话 | 上次连接创建的子进程可能仍在运行。用[会话管理接口](/extensions/packages/rpi-server#protocol)查看 `list_sessions`，核对句柄后只停止自己创建的会话。断线期间的事件不会回放 |
