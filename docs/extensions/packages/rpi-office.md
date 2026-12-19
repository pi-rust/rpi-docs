# `rpi-office` — Office 文档操作

`rpi-office` 通过 pi-for-office 任务窗格加载项与本地回环 WebSocket 桥（协议 v3），让 rpi 读取和编辑当前打开的 Excel、Word 与 PowerPoint 文档。扩展内包含 Office.js 操作能力目录，加载项需单独安装或旁加载。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-office`（Office 文档操作） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.4` |
| crates.io 最新版本 | `0.1.4` |
| 源码 | [packages/rpi-office](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-office/README.md) · [crates.io](https://crates.io/crates/rpi-office) |
| 安装（推荐） | `rpi install rpi-office` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-office --github pi-rust/rpi-extension --version 0.1.4` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 28 |
| crates.io 近 90 天下载 | 28 |
| GitHub Release 平台归档下载 | 32（`rpi-office-v0.1.4`，6 个平台归档；清单 `rpi-extension.json` 下载 42） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 安装与连接

```sh
rpi install rpi-office
```

1. 单独安装或旁加载 [pi-for-office](https://github.com/dieuluucanh/pi-for-office) 加载项。
2. 重启 rpi，在交互会话中运行 `/office connect`（默认端口 38617）。
3. 在 Office 任务窗格打开 **Settings → Connections → Local Pi agent**，填入该端口。
4. 用 `curl http://127.0.0.1:38617/health` 检查监听器与已连接窗格。

| 命令 | 作用 |
| --- | --- |
| `/office`、`/office status` | 查看状态、端口与已连接文档 |
| `/office connect [port]` | 启动桥接 |
| `/office close` | 停止桥接并断开加载项 |
| `/office restart [port]` | 重启，可换端口 |
| `/office help` | 列出命令 |
| `/office-tools` | 查看已注册工具及其启用状态 |

| 配置项 | CLI | 环境变量 | 默认 |
| --- | --- | --- | --- |
| 端口 | `--office-bridge-port <port>` | `RPI_OFFICE_BRIDGE_PORT` | 38617 |
| 自动启动 | `--office-bridge-autostart` | `RPI_OFFICE_BRIDGE_AUTOSTART` | 关闭 |
| 额外 `/health` 来源 | — | `RPI_OFFICE_BRIDGE_ALLOWED_ORIGINS` | 上游开发与托管加载项来源 |

CLI 值优先于环境值；环境同时接受上游 `PI_OFFICE_BRIDGE_*` 拼写，`RPI_*` 优先；额外来源可用逗号或空白分隔。`SessionStart` 与 `AgentStart` 都可以触发一次相同的初始化。

## 工具与文档路由

目录注册 **32 个操作 + `office_list_documents`**；发现工具返回文档 ID、名称、Office 应用、焦点与窗口数。桥接根据已连接窗格的能力启用操作工具，旧版能力路径的窗格限制在 v1 操作集。

| 应用 | 操作 |
| --- | --- |
| Excel | `get_overview`、`read_range`、`write_cells`、`fill_formula`、`search_workbook`、`modify_structure`、`format_cells`、`conditional_format`、`charts`、`trace_dependencies`、`explain_formula`、`view_settings`、`comments`、`workbook_history`、`get_capabilities` |
| Word | `get_overview`、`get_capabilities`、`read_document`、`insert_text`、`replace_text`、`format_range`、`insert_blocks`、`insert_table`、`insert_page_break`、`insert_image`、`insert_hyperlink` |
| PowerPoint | `get_overview`、`read_slide`、`add_slide`、`add_text_box`、`format_slide`、`get_capabilities` |

- 传 `document` 选择目标：文档 ID、唯一名称或 `"active"`；未显式指定时使用焦点或唯一符合条件的文档，存在歧义会返回候选列表。
- 支持编辑器补全的宿主可用 `#` 提及文档（唯一名称插入 `#<name>`，重名使用 `#<id>`），命令补全提供 `/office` 子命令。
- 示例：

```json
{"document":"Book1.xlsx","range":"A1:B2"}
```

- 桥接把窗格发起的助手文本与工具活动流式转发到原窗格；支持 Abort 动作的宿主可在窗格点 Stop 中止关联运行并清除挂起回复。

## 桥接边界与安全

- 监听器绑定 `127.0.0.1` 并接受本机未认证 WebSocket 连接；CORS 允许列表适用于浏览器读取 `/health`。
- 窗格可通过 `hello.ops` 收窄支持的操作；工具 Schema 来自服务端目录；桥接只接受来自收到调用的同一窗格连接返回的结果。
- 调用超时 **120 秒**；目标窗格断开会使挂起调用失败；工具结果文本在 **50,000 字符**后截断，`details` 超过 **1,000,000 字节**会被替换。
- 工作区固定 `rpi-plugin-sdk` 0.31.0；提示引导、补全与重载清理使用可选宿主槽位；生命周期感知宿主中每次注册拥有自己的桥与工作线程，会话关闭停止桥接并在完成后 join 工作线程。
- 本机未认证 WebSocket 只适合可信本机环境；不要在不信任的机器上开放额外来源。
- 验证：`cargo test -p rpi-office`、`cargo clippy -p rpi-office --all-targets --no-deps -- -D warnings`、`cargo fmt --check -p rpi-office`。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-office)
- [pi-for-office 加载项](https://github.com/dieuluucanh/pi-for-office)
- [rpi-office README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-office/README.md)
- [rpi-office 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-office)
- [crates.io: rpi-office](https://crates.io/crates/rpi-office)
- [GitHub Release: rpi-office-v0.1.4](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-office-v0.1.4)
- [扩展目录](/extensions/catalog)

