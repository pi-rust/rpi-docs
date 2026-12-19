# `rpi-tui` — 终端前端

`rpi-tui` 是推荐的终端前端，用于驱动原生 `rpi --mode rpc` 会话。它负责编辑器、输入循环、补全与渲染，而 Agent、工具、权限和对话记录仍由原生 RPC 宿主持有，与 Web、ACP 共享 `rpi-extcore` 的会话与事件服务。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-tui`（终端前端） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.24.4` |
| crates.io 最新版本 | `1.4.0` |
| 源码 | [packages/rpi-tui](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-tui/README.md) · [crates.io](https://crates.io/crates/rpi-tui) |
| 安装（推荐） | `rpi install rpi-tui` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4` |
| 官方构建平台 | 5 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 3,216 |
| crates.io 近 90 天下载 | 2,866 |
| GitHub Release 平台归档下载 | 60（`rpi-tui-v0.24.4`，5 个平台归档；清单 `rpi-extension.json` 下载 69） |
| Release 发布时间 | 2026-12-15 |
| 统计时间 | 2026-12-20 |

> 版本说明：crates.io 最新版本为 `1.4.0`，官方目录当前记录的版本为 `0.24.4`，预编译 Release（`rpi-tui-v0.24.4`）对应目录版本。安装固定版本请使用 `--version 0.24.4`；不带 `--github` 时 `rpi install rpi-tui` 会从 crates.io 解析最新稳定版。

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 主要能力

- **推荐的交互界面**：安装一次后，在项目目录运行 `rpi` 即使用 `rpi-tui`；`rpi --native-tui` 可在单次启动中回到内置界面。
- **会话恢复与选择**：`--resume` 打开当前项目的会话选择器，Tab 在项目与全部工作区之间切换；活动会话中 `/session` 和 `/resume ID` 可切换会话。
- **分叉与命名**：`/clone` 复制当前分支，`/fork ID` 从指定条目创建新会话；`/name TITLE` 命名当前会话，`--fork` 配合 `--fork-entry` 与 `--fork-position at|before` 精确控制分支边界。
- **消息队列与草稿恢复**：运行中 Enter 发送 steering、Alt+Enter 发送 follow-up；`/queue` 查看待处理消息，`/dequeue` 在不中断当前运行的情况下取回草稿。切换会话或取消运行时保留未发送的草稿与图片。
- **附件与 `@FILE`**：启动参数支持 `@notes.md` 等文件引用，将 UTF-8 文本与图片附加到第一轮；支持粘贴图片和 GIF/WebP 保留（宿主声明 `gif-webp-v1` 时）。
- **模型与思考等级**：`Ctrl+L` 打开模型选择；`/model`（别名 `/m`）与 `/thinking`（别名 `/think`）调整模型与思考等级。
- **编辑体验**：`Ctrl+G` 使用 `RPI_EXTERNAL_EDITOR`、`VISUAL` 或 `EDITOR` 编辑草稿；`Ctrl+Shift+F` 或 `/find QUERY` 在当前已加载对话中搜索；`/hotkeys` 显示当前快捷键，`/hotkeys extended` 列出扩展快捷键。
- **终端与脚本能力**：支持 regular（终端回滚缓冲）与 fullscreen 两种 TUI 模式；`--tui-footer` 控制页脚显示（`full`、`context`、`hidden`、`auto`）；Unix 下 `Ctrl+Z` 交还终端，`fg` 返回原会话与草稿。
- **共享宿主与远程**：Unix 上通过 `--host-socket` 连接本地 Host；macOS 上用 `--host-area` 连接原生 Host area；`--connect HOST:PORT` 作为 `rpi-server` 的 TCP 客户端运行单个会话。
- **精确资源选择**：独立 `rpi-tui` 支持 `--resource-config FILE` 与 `--session-id ID --resource-transition FILE`，由宿主校验精确启动配置和资源切换。

## 启动方式与常用参数

```sh
# 安装并启动
rpi install rpi-tui
rpi

# 从源码运行（需先配置好模型与 rpi）
cargo build --locked --manifest-path packages/rpi-tui/Cargo.toml
./target/debug/rpi-tui --rpi /path/to/rpi
```

| 参数 | 说明 |
| --- | --- |
| `--rpi PATH` | 指定原生 `rpi` 可执行文件，默认使用 PATH 中的 `rpi` |
| `--resume` | 选择当前项目的已保存会话 |
| `--continue` | 打开最新的有内容会话（没有则打开最新空会话） |
| `--session-id ID` | 打开指定原生会话（可来自 TUI 索引之外） |
| `--session-dir DIR` | 覆盖原生对话记录目录 |
| `--registry PATH` | 覆盖 TUI 会话索引（默认 `~/.rpi-tui/sessions.json`，每个索引只允许一个写入者） |
| `--session` / `--fork` | 接受原生 ID、唯一前缀或文件名片段，或原生对话文件路径 |
| `--fork-entry ID`、`--fork-position at` | 在指定消息前/后分叉 |
| `--name TITLE`、`--no-session`、`--mini` | 命名初始会话 / 使用内存会话与临时索引 |
| `--tui-mode regular|fullscreen` | 选择终端回滚或默认全屏模式 |
| `--timeout`、`--stream-idle-timeout` | 模型请求总截止时间与响应字节间隔 |
| `--thinking`、`--system-prompt`、`--append-system-prompt`、`--base-url` | 传给本地 RPC 子进程的启动配置 |
| `--tui-footer full|context|hidden|auto` | 控制页脚显示内容 |
| `--host-socket PATH`、`--host-area NAME`、`--connect HOST:PORT` | 连接本地 Host、macOS Host area 或 `rpi-server` 客户端 |
| `--resource-config FILE`、`--session-id ID --resource-transition FILE` | 独立运行时使用精确资源选择或资源切换 |

作为原生扩展加载时：

```sh
rpi --extension /path/to/librpi_tui_extension.dylib --tui
rpi --extension /path/to/librpi_tui_extension.dylib --tui=resume
```

插件形态支持 `--tui=resume`、`--tui=help` 与 `--tui-screen=regular`，会沿用加载它的 `rpi` 可执行文件，并把模型、Provider、会话目录和资源发现参数传给 RPC 子进程。

## 常用命令与快捷键

| 命令 / 快捷键 | 作用 |
| --- | --- |
| `/session`、`/resume ID` | 打开会话选择器 / 按完整 ID 打开当前项目的会话 |
| `/new`、`/clear` | 新建会话并保留原对话记录；系统消息与配置按当前存储模式保留 |
| `/clone`、`/fork ID` | 复制当前分支 / 从指定条目分叉新会话 |
| `/name TITLE` | 命名当前会话 |
| `/model`、`/thinking`（`/m`、`/think`） | 切换模型 / 思考等级 |
| `/queue`、`/dequeue` | 查看待处理消息 / 取回待处理草稿而不中断当前运行 |
| `/find QUERY` | 在当前已加载的对话记录中搜索 |
| `/hotkeys [extended]` | 显示生效的快捷键或扩展快捷键 |
| `/abort`、`Esc` | 取消当前运行并恢复未消费的提示与附件 |
| Enter / Alt+Enter | 提交消息 / 在当前运行中直接发送（steering 与 follow-up 按宿主能力） |
| `Ctrl+L` | 打开模型选择面板 |
| `Ctrl+G` | 用外部编辑器编辑当前草稿 |
| `Ctrl+Shift+F` | 搜索已加载的对话记录 |
| `Ctrl+Z` | Unix 下将终端交还 shell，`fg` 返回原会话 |

## 安装与运行提示

- 使用支持 workspace handoff 的宿主版本；官方烟雾测试使用对应版本的 `rpi` 源码。
- 扩展入口与独立二进制共享同一前端实现；本地会话使用项目受信任的 `.rpi/settings.json` 中的启动外观、编辑器留白与补全行数设置。
- 启动提示按参数顺序发送：例如 `rpi-tui @notes.md "Review the notes" "List the next steps"` 会依次发送两条请求；`Esc` 取消当前运行并丢弃尚未发送的启动提示。
- 终端 logo 在 Apple Terminal、iTerm2、SSH、Mosh 中使用彩色终端单元以避免方块字符间隙。

## 限制与兼容性

- **单写入者索引**：默认 TUI 会话索引只允许一个写入者；另一个本地窗口可使用私有临时索引，其对话仍可在原生存储中发现。
- **提示限制**：有序 RPC 提示通常支持 32 KiB 文本和 4 张图片；声明 `promptImageBatch: "v1"` 的本地宿主可接受最多 63 张小图。单张图片 1 MiB、合计 2 MiB、单边 2000 像素、总像素 1600 万。旧宿主与远程会话保留 4 张图片限制。
- **`--mini` 限制**：使用内存原生会话与临时索引，会话选择器只读，宿主不允许导入、分叉和导出。
- **远程会话**：`--connect` 使用服务端的启动设置；客户端在退出时请求清理会话，连接丢失时服务端可保留会话。
- **精确资源模式**：仅独立 `rpi-tui` 支持；原生策略将精确启动保留给 RPC 子进程，并拒绝在精确资源档案中加载独占 stdio 的插件。
- 若前端索引无法打开，自动启动会保留索引并回退到内置终端，不会破坏现有会话。

## 相关链接

- [WorkrPi 终端与 ACP 说明](/extensions/guides/frontends#rpi-tui)
- [rpi 终端使用指南](/rpi/guide)
- [rpi-server 与远程连接](/extensions/packages/rpi-server)
- [rpi 资源管理（安装与更新）](/rpi/resources)
- [rpi-tui README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-tui/README.md)
- [rpi-tui 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tui)
- [crates.io: rpi-tui](https://crates.io/crates/rpi-tui)
- [GitHub Release: rpi-tui-v0.24.4](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-tui-v0.24.4)
- [扩展目录](/extensions/catalog)

