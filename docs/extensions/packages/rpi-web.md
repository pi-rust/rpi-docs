# `rpi-web` — 浏览器工作区（预览版）

`rpi-web` 是 rpi 的浏览器工作区：在浏览器中打开项目与会话、流式查看回复、回答工具审批、检查文件与 Git 差异。它支持原生扩展入口和独立可执行文件两种形态，当前发布线为 `0.2.x-preview` 预览版。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-web`（浏览器工作区（预览版）） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.2.4-preview` |
| crates.io 最新版本 | `0.2.0` |
| 源码 | [packages/rpi-web](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-web/README.md) · [crates.io](https://crates.io/crates/rpi-web) |
| 安装（推荐） | `rpi install rpi-web` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-web --github pi-rust/rpi-extension --version 0.2.4-preview` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 956 |
| crates.io 近 90 天下载 | 956 |
| GitHub Release 平台归档下载 | 25（`rpi-web-v0.2.4-preview`，12 个平台归档；清单 `rpi-extension.json` 下载 20） |
| Release 发布时间 | 2026-12-15 |
| 统计时间 | 2026-12-20 |

> 版本说明：crates.io 最新版本为 `0.2.0`，官方目录当前记录的版本为 `0.2.4-preview`，预编译 Release（`rpi-web-v0.2.4-preview`）对应目录版本。安装固定版本请使用 `--version 0.2.4-preview`；不带 `--github` 时 `rpi install rpi-web` 会从 crates.io 解析最新稳定版。

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 主要能力

- **项目与会话**：多项目侧栏、会话搜索（Ctrl/Cmd+K）、置顶、标签、归档与最近会话；会话列表显示「异常中断 / 待恢复」等状态。
- **流式对话**：文本、思考与工具结果实时流式显示；运行中排队 follow-up，支持编辑、取消与「立即发送」（steering）；失败、中断或手动停止后显示「继续」按钮（有 `resume_pending` 时走原生续跑，否则发送继续指令）。
- **时间线导航**：左侧小时间线最多显示 10 个用户问题刻度，支持点击跳转、拖动浏览；未加载问题会在主对话内打开只读历史窗口（初始 48 条，可向前/向后分页），「回到最新消息」退出历史视图。
- **交互卡片**：问题卡与权限审批卡直接占据输入区位置，支持单选、多选、自由文本、取消与提交；长上下文在卡片内滚动，带实时倒计时。
- **专用结果卡片**：Todo 卡片合并连续更新并保留整表进度（如 `6/7 completed`）；`delegate_task` 子 Agent 报告卡展示任务、状态、轮次与 Markdown 报告；`ask_user` 问答卡以只读方式显示问题、选项与回答。
- **文件面板**：项目文件树、变更（已暂存/未暂存 Diff）、相关文件（本会话 `read`/`write`/`edit` 触碰过的文件，最多 200 条）；只读预览与下载。
- **语言与外观**：English / 简体中文；明暗主题与系统主题跟随；支持工具名称原生/映射切换、长命令折叠、历史运行用时（`Worked for …`）显示。
- **Shared Host / 本机 Host**：可通过 `hostArea` 加入 macOS 原生 Host area，或在 Unix 上配置 `localHostSocket` 让所有 Web 会话共用本机 Host v1 守护进程。

## 安装与启动

```sh
rpi install rpi-web
rpi --webserver=init    # 在当前项目创建 .rpi/web.json
rpi --webserver         # 默认 http://127.0.0.1:3030
```

- `--webserver` 是 0.1.7+ 的推荐入口，`--web` 是兼容别名；两者共用 `.rpi/web.json`，同一次调用不能给两个名字传不同的值。
- 一次性覆盖监听参数：`rpi --webserver --port 3031 --bind 0.0.0.0`。
- 使用显式配置：`rpi --webserver=/absolute/path/to/web.json`；帮助：`rpi --webserver=help`。
- 作为原生扩展安装时，前端资源已内嵌在库中，不需要 Node.js 或外部资源目录。

作为 WorkrPi 桌面附件使用时，在 WorkrPi 的「设置 → 工作协同 → rpi-web」选择「Open Current Session in rpi-web」，由桌面提供私有节点连接、信任域名与浏览器登录。关闭 Web 不会停止桌面会话；要让浏览器发送消息，需要保存 Web 共享密码并在支持的环境中设置 `RPI_WORK_WEB_ALLOW_PROMPTS=1`，文本上限 16 KiB。

## 配置项与启动参数

配置读取顺序：内置默认值 → `~/.rpi/agent/web.json` → 启动项目的 `.rpi/web.json` → 命令行参数。JSON 路径相对于配置文件所在目录；未知字段或无效 JSON 会启动失败。

| 参数 / 字段 | 默认 | 说明 |
| --- | --- | --- |
| `--project` / `project` | 当前目录 | 默认项目目录；`--project PATH` 会从该目录寻找 `.rpi/web.json` |
| `--add-project` / `projects` | — | 追加已有项目目录（可重复） |
| `--projects-root` / `projectsRoot` | 注册表旁的 `projects/` | 浏览器新建或添加项目的受管根目录 |
| `--rpi-bin` / `rpiBin` | PATH 中的 `rpi` | 原生宿主可执行文件，部署时建议使用绝对路径 |
| `--assets` / `assets` | 内嵌前端 | 外部前端目录（需包含 `index.html` 与嵌套 `assets/`） |
| `--bind` / `bind` | `127.0.0.1` | 监听地址；`0.0.0.0` 允许局域网或容器访问 |
| `--port` / `port` | `3030` | 监听端口；命令行覆盖配置文件，`0` 使用系统分配端口 |
| `--registry` / `registry` | `~/.rpi-web/sessions.json` | 会话索引、标题、置顶与归档状态 |
| `--session-dir` / `sessionDir` | 宿主默认目录 | 原生对话记录目录 |
| `allowedHosts` | `127.0.0.1:port, localhost:port` | 允许的 Host 值（含实际端口，无协议/路径） |
| `hostArea` | `false` | `true` 加入原生默认 area；字符串加入命名 area |
| `localHostSocket` | — | Unix 上连接已运行的 rpi local Host v1 守护进程 socket；与 `hostArea` 互斥 |

环境变量：

| 变量 | 用途 |
| --- | --- |
| `RPI_WEB_PASSWORD` | 工作区访问密码（与模型 API Key 独立） |
| `RPI_WEB_ALLOWED_HOSTS` | 覆盖 JSON 的 `allowedHosts`，逗号分隔的 Host 值 |
| `RPI_WORK_WEB_ALLOW_PROMPTS=1` | WorkrPi 附件模式下允许浏览器发送消息 |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` 等 | 原生宿主的模型凭据 |

模型凭据与 Web 登录密码是两件事：模型凭据授权模型请求，Web 密码保护工作区访问。

## 局域网、反向代理与独立部署

```sh
export RPI_WEB_PASSWORD='replace-with-a-long-password'
export RPI_WEB_ALLOWED_HOSTS='192.168.1.10:3030,127.0.0.1:3030,localhost:3030'
rpi-web --project /work/my-project --rpi-bin /path/to/rpi --bind 0.0.0.0 --port 3030
```

- 公开访问请放在 HTTPS 反向代理后：把公网域名加入 `allowedHosts`，保留浏览器 Host 头，设置 `X-Forwarded-Proto: https`，并关闭 SSE 响应缓冲。
- 独立可执行文件从 GitHub Releases 的 `rpi-web-standalone-*` 归档获取（Windows x64、Linux GNU x64/ARM64、Linux musl x64、macOS Intel/Apple Silicon）。归档包含完整 `assets/`；把 `rpi` 放在旁边或通过 `--rpi-bin` 指定。预编译部署不需要 Rust 或 Node.js，Git 功能要求服务进程 PATH 中有 Git。
- musl 扩展需要 musl 宿主的 rpi，GNU 与 musl 库不能互换；聊天的每个会话运行独立的原生 RPC 子进程。
- 环境变量在启动时读取，修改后需重启；程序不会自动加载 `.env`。

## 持久化、升级与排错

- 注册表保存会话 ID、标题、置顶和归档状态（自定义注册表使用同级 `.rpi-project-catalogs` 目录保存项目目录）。
- 源文件留在各项目目录；原生对话记录由宿主保存在原生会话目录或 `--session-dir` 指定位置。
- 升级前先让活动任务结束，备份注册表、会话目录、项目与模型配置，停止服务，替换可执行文件与匹配的 `assets/`，保持项目、索引、会话目录和服务用户不变后重启。
- 重启后已保存会话可能显示离线，选择会话重新打开即可。
- Settings 使用最多 30 分钟的更新清单缓存；**Check now** 请求新清单，代理变更后的检查使用新设置。

| 现象 | 检查 |
| --- | --- |
| `rpi --webserver` 进入终端聊天 | 是否安装了 `rpi-web` 并重启 rpi；0.1.7+ 使用 `--webserver`，更旧版本使用 `--web` |
| 页面空白或资源 404 | `--assets` 是否包含 `index.html` 与嵌套 `assets/`，更新完整前端包 |
| 局域网访问被拒绝 | 绑定地址、端口连通性与 `RPI_WEB_ALLOWED_HOSTS` 的主机和端口 |
| 登录成功但模型调用失败 | 模型凭据与 Web 密码独立；检查服务用户凭据和所选模型 |
| 历史缺失 | 注册表、原生会话目录、项目路径、服务用户是否保持不变 |
| 无法添加已有文件夹 | 浏览器添加的目录必须在 `--projects-root` 内，其他目录用 `--add-project` |

## 相关链接

- [界面、服务与远程入口指南](/extensions/guides/frontends#rpi-web)
- [WorkrPi 通过浏览器访问](/workrpi/desktop/collaboration#通过浏览器访问)
- [rpi-http（仅 API HTTP/SSE）](/extensions/packages/rpi-http)
- [rpi-web README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-web/README.md)
- [rpi-web 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-web)
- [crates.io: rpi-web](https://crates.io/crates/rpi-web)
- [GitHub Release: rpi-web-v0.2.4-preview](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-web-v0.2.4-preview)
- [扩展目录](/extensions/catalog)

