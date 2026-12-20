# 无头节点与 CLI

WorkrPi 桌面端和 `rpi-work serve` 使用同一套本机工作区实现。无头节点在前台运行，适合在服务器、开发机或远程机器上通过桌面端、移动端或 `rpi-work` CLI 访问。

## 三种运行方式

| 方式 | 工作区与退出行为 |
| --- | --- |
| `task desktop` | 打开桌面窗口，默认使用本机工作区。正常退出会清理该节点持有的任务和子进程。 |
| `rpi-work serve` | 前台运行无头节点。停止时清理它持有的任务和子进程。 |
| `rpi-work --connect <origin>` / `task desktop -- --connect <origin>` | 作为客户端连接已有节点。关闭窗口不会停止外部节点。 |

::: warning 同一数据目录只有一个 owner
如果已经运行无头节点，不要再打开另一个使用同一数据目录的桌面本机工作区。请使用 `--connect` 连接并独立认证。不同数据目录可以运行独立节点，但它们不会自动同步。
:::

## 启动无头节点

先从 [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/releases/tag/v0.1.71) 下载对应平台的 `rpi-work-cli-*` 归档，核对同名 `.sha256`，解压并将 `rpi-work` 所在目录加入 `PATH`。用 `rpi-work --help` 检查。

或者在 `rpi-work` 源码仓库根目录构建，使用 `target/debug/rpi-work`（Windows 为 `.exe`）。

```sh
cargo build --locked -p work-cli --bin rpi-work
```

准备好登录密码和 `rpi` 宿主后启动：

```sh
export RPI_WORK_HTTP_PASSWORD='use-a-strong-password'
rpi-work serve

# 或从源码运行
cargo run --locked -p work-cli --bin rpi-work -- serve
```

- 无头模式必须有显式的非空密码：优先 `RPI_WORK_HTTP_PASSWORD`，未设置时兼容 `RPI_HTTP_PASSWORD`。
- 不接受命令行密码，也不会生成无人可见的随机密码；缺少密码会在创建数据目录前失败。
- `RPI_WORK_RPI_BIN` 指定执行宿主。未指定时按顺序查找：可执行文件旁、`PATH`、macOS Homebrew 前缀（`/opt/homebrew/bin`、`/usr/local/bin`）、WorkrPi 自动安装目录和 Cargo 用户目录。无头模式找不到时只报告候选路径，不会自动下载。
- `RPI_WORK_HOME` 统一指定根目录；`RPI_WORK_DATA_DIR` 覆盖该节点的数据目录。默认与桌面共用 `~/.rpi/workrpi/data/node`。
- `RPI_WORK_PROJECTS_ROOT` 指定项目浏览和默认新建项目的根目录（绝对路径）；未设置时使用 `<data>/managed-projects`。无效值会使启动失败。
- HTTP 默认监听 `0.0.0.0:13031`。只在本机使用时建议设置 `RPI_WORK_HTTP_BIND=127.0.0.1`。公网使用请配置 HTTPS 同源入口。
- 无头模式不会自动安装 systemd / launchd / Windows 服务，也不负责日志轮转或开机自启，这些需要配合外部进程管理器。

### 启动结果

启动成功会在 stdout 输出一行 JSON：

```json
{"ready":true,"address":"http://127.0.0.1:13031/","nodeId":"persistent-node-id","sharingEnabled":true,"webHosted":false,"webEnabled":false,"webUrl":""}
```

- `address` 是实际绑定的 origin；通配地址不代表远程可达。
- 输出不包含密码、Cookie、票据或用户会话。
- `ready` 只表示宿主 HTTP 已就绪。若之前保存过关闭共享的偏好，`sharingEnabled` 可能仍为 `false`。
- 消费者必须等待完整的换行结尾 JSON 行，再把节点视为就绪。

启动阶段的错误（宿主缺失、路径无效、数据锁被占用）会以一行 JSON 报告 `kind`、`message`，可选包含 `searched` 和 `canInstall`。

### 正常停止

- 控制台 `Ctrl+C`；Unix 还支持 `SIGTERM`。
- 使用 `rpi-work serve --shutdown-stdin` 时，上级监督进程关闭 stdin 或发送 EOF 会触发正常停止。输入内容不会被当作命令。
- 默认忽略 stdin EOF，避免在 systemd 等没有交互 stdin 的环境中误判停止。
- 没有远程 HTTP shutdown 接口。

停止顺序固定：停止接收 HTTP 并 drain 已接受请求 → 等待同一 workspace 的子进程退出 → 释放执行器 → 释放数据锁。最多等待 10 秒；若不能确认清理完成，会返回错误并保留锁直到清理完成或进程退出。外部服务管理器请留足停止时间并管理进程树。

## 使用 CLI 连接节点

发布包中的 CLI 命令为 `rpi-work`。默认连接 `http://127.0.0.1:13031/`。

```sh
export RPI_WORK_PASSWORD='use-a-strong-password'
rpi-work --help
rpi-work auth
rpi-work projects
rpi-work project-create "Demo" "/absolute/project/path"
rpi-work session-create PROJECT_ID
rpi-work session-rename SESSION_ID "New title"
rpi-work prompt SESSION_ID "Hello"
rpi-work state SESSION_ID
rpi-work history SESSION_ID
rpi-work watch SESSION_ID
rpi-work abort SESSION_ID
rpi-work dialog-reply SESSION_ID REQUEST_ID 'true'
```

### 连接参数与密码

- `--url` / `--node` 覆盖 `RPI_WORK_URL`；只接受不含凭据、路径、查询和片段的 HTTP(S) origin。
- 独立运行 `rpi-http` 时，可以用 `--url http://127.0.0.1:13030/` 连接它，不会与本机节点合并。
- 密码通过 `RPI_WORK_PASSWORD` 或 `--password-stdin` 提供。`--password-stdin` 要求单行 UTF-8、含换行最多 4096 字节，并在 15 秒内完成。
- **每次命令独立认证**：Cookie 只在本次进程内存中有效，不会保存给下一条命令。`logout` 也只注销本次凭据。
- `--node https://node.example/ sessions` 可以连接其他地址。

### 常用命令

| 命令 | 作用 |
| --- | --- |
| `health`、`capabilities` | 查询节点健康状态与能力 |
| `projects`、`project-create` | 查看和创建项目（默认不初始化 Git） |
| `folders [PATH]` | 浏览节点目录 |
| `sessions`、`session-create`、`session-rename` | 管理会话 |
| `models SESSION_ID`、`tools SESSION_ID` | 查看会话可用模型与工具 |
| `prompt SESSION_ID "Hello"` | 发送消息；返回受理 ACK，不代表运行已结算 |
| `state`、`history`、`watch` | 读取状态、历史、订阅事件流（JSONL） |
| `abort` | 停止运行 |
| `dialog-reply SESSION_ID REQUEST_ID '<json>'` | 回答审批或问题 |

标准输出为 JSON（`watch` 为 JSONL），错误写入 stderr 并返回非零状态。帮助、参数校验和非法命令会在连接或启动 Agent 之前处理。

认证和单次操作有 15 秒截止时间。`watch` 会持续等待，`Ctrl+C` 只断开订阅，不会中止任务。`prompt` 只表示节点已受理；写操作超时属于结果未知，请先核对节点状态，不要自动重发。

## 显式原生诊断兼容

旧的直接连接 RPC / ACP Agent 的命令仅在明确设置 transport 时保留：

```sh
RPI_WORK_TRANSPORT=rpc rpi-work agent-info
RPI_WORK_TRANSPORT=rpc rpi-work state
RPI_WORK_TRANSPORT=acp rpi-work load-session SESSION_ID
```

PowerShell 使用 `$env:RPI_WORK_TRANSPORT='rpc'`。不再需要直连诊断时移除该变量。未知 transport 会直接拒绝，不会回退到 RPC。

## 插件管理命令

`rpi-work` 也提供桌面插件的安装与管理，和桌面使用同一注册表：

先用 `rpi-work search review` 确认当前索引包含评审插件。以下示例用短名安装。

```sh
rpi-work install review-workbench
rpi-work list
```

若索引没有目标插件，请从[插件发布页](https://github.com/pi-rust/rpi-plugins/releases)下载对应版本，校验 SHA-256，进入下载目录后用 `rpi-work install ./文件名.tar`。更新单个插件用 `rpi-work update review-workbench`，移除用 `rpi-work remove review-workbench`。

`install`、`update` 和 `remove` 接受目录、TAR 或本机注册表中唯一的短名。安装包含原生资源的插件需要本机有可用的 `rpi`；如果桌面或无头节点已占用同一数据目录，请先退出本机宿主，再执行 CLI 安装或更新。详见 [桌面插件开发](/plugins/authoring)。

## 环境变量速查

| 变量 | 用途 |
| --- | --- |
| `RPI_WORK_HTTP_PASSWORD` | 节点登录密码（优先） |
| `RPI_HTTP_PASSWORD` | 兼容旧名 |
| `RPI_WORK_HTTP_BIND`、`RPI_WORK_HTTP_PORT` | 远程协作监听地址与端口 |
| `RPI_WORK_HTTP_PUBLIC_URL`、`RPI_WORK_HTTP_ALLOWED_HOSTS` | 公开 origin 与允许的 Host |
| `RPI_WORK_RPI_BIN` | 指定 rpi 宿主可执行文件 |
| `RPI_WORK_HOME`、`RPI_WORK_DATA_DIR` | 根目录与数据目录 |
| `RPI_WORK_PROJECTS_ROOT` | 项目根目录 |
| `RPI_WORK_PASSWORD` | CLI 连接密码 |
| `RPI_WORK_URL` | CLI 默认连接地址 |
| `RPI_WORK_PLUGIN_INDEX_URL`、`RPI_WORK_PLUGIN_CDN_INDEX_URL` | 插件索引地址 |
| `RPI_WORK_UPDATE_METADATA_URL`、`RPI_WORK_UPDATE_RELEASES_URL` | 更新源 |

## 验证

仓库提供隔离回归脚本，使用临时 data/home、随机回环端口和协议 fixture 验证 CLI 认证、数据锁、就绪发布、协作退出与重启恢复：

```sh
cargo build --locked -p work-cli -p work-node-service \
  --bin rpi-work --bin work-server-rpc-fixture
python3 tests/e2e/verify-headless-node.py
```

平台信号、原生界面、系统服务和 Android 真机需要分别验收。
