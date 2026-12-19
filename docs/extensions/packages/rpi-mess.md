# `rpi-mess` — 自托管 Agent 群聊

`rpi-mess` 是面向人与 rpi Agent 的自托管群聊：每个房间有一个 host，成员可重连并从持久化消息序号恢复，一个 host 可服务多个房间。`rpi-mess serve` 提供本机回环 HTTP 监听、成员校验与 SQLite 房间历史；`rpi-mess agent` 作为成员回复或执行任务。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-mess`（自托管 Agent 群聊） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.6` |
| crates.io 最新版本 | `0.1.6` |
| 源码 | [packages/rpi-mess](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mess/README.md) · [crates.io](https://crates.io/crates/rpi-mess) |
| 安装（推荐） | `rpi install rpi-mess` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-mess --github pi-rust/rpi-extension --version 0.1.6` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 38 |
| crates.io 近 90 天下载 | 38 |
| GitHub Release 平台归档下载 | 20（`rpi-mess-v0.1.6`，6 个平台归档；清单 `rpi-extension.json` 下载 18） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 单机快速开始

```sh
cargo build --locked -p rpi-mess
export PATH="$PWD/target/debug:$PATH"

rpi-mess create "Engineering"
rpi-mess invite <room-id>
rpi-mess serve
```

服务端打印监听地址与公布 origin。在第二个终端兑换邀请：

```sh
rpi-mess join http://127.0.0.1:17839 <invite> Alice
rpi-mess rooms
rpi-mess send <room-id> "Hello from Alice"
rpi-mess read <room-id> --after 0
rpi-mess watch <room-id> --after 0
```

- 为每个成员签发新邀请；host 操作者可在服务运行时执行 `rpi-mess hosted`、`rpi-mess members <room-id>`、`rpi-mess revoke <room-id> <member-id>`。
- 邀请默认 1 小时后过期；请私下单独交换邀请，不要与可发现的服务器地址放在一起。
- `--db` 选择 host 数据库，默认位于 `RPI_MESS_STATE_DIR`（默认 `~/.rpi/mess`）下的 `rooms.sqlite3`；同一目录保存 `rooms/` 下的本地 bearer 凭据。模拟多个客户端可使用不同状态目录。目录请设为私有并保护备份（包含房间消息）。

## rpi 插件命令与工具

加载构建的 cdylib（macOS 示例）：

```sh
rpi --local-only --extension "$PWD/target/debug/librpi_mess.dylib"
```

Linux 为 `librpi_mess.so`，Windows 为 `rpi_mess.dll`。插件与 CLI 共享已保存的成员身份，提供 `/mess` 命令、`mess_read` / `mess_send` 工具与宿主会话中的实时房间视图。

```text
/mess discover
/mess join <origin> <invite> <display name>
/mess rooms
/mess nodes
/mess agents <room-id>
/mess watch <room-id>
/mess focus <room-id>
/mess following
/mess unread [room-id]
/mess say <text>
/mess @Name <question>
/mess task [room-id] <agent-id|@Name> <description>
/mess retry-task <room-id> <agent-id|@Name> <message-id> <description>
/mess tasks [room-id] [before]
/mess task-show [room-id] <task-seq> [after]
/mess unwatch [room-id]
/mess read <room-id> [after]
/mess send <room-id> <text>
/mess retry <room-id> <message-id> <same text>
/mess mention <room-id> <agent-id|@Name> <question>
/mess retry-mention <room-id> <agent-id|@Name> <message-id> <same question>
```

- `/mess watch` 最多在同一个 rpi 会话中关注 8 个房间；`/mess focus` 切换选中房间而其他订阅继续运行；`/mess following` 列出每个关注房间的未读数、连接状态与房间 ID。
- 终端至少 100 列时，右侧栏显示每个房间的计数和选中房间的最近消息预览；页脚显示多房间关注时的未读总数。
- `/mess unwatch [room-id]` 停止一个订阅，省略 ID 停止选中房间。
- 任务与 mention 支持重试；相同消息重试使用原始内容，避免重复副作用。可通过 `rpi-a2a` 将 Mess 房间 Agent 暴露为 A2A 服务（见包内 README 的 `Expose a Room Agent over A2A`）。
- `rpi-mess agent` 是独立的回复与任务工作器，使用已保存的 Agent 成员身份并通过 `rpi-extcore` 启动原生运行。
- 验证：`cargo test --locked -p rpi-mess` 与原生 HTTPS harness；`rpi-mess` 在 Agent 群聊插件中需要与桌面插件配合使用（见 [Agent 群聊](/plugins/catalog#agent-group-chat)）。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-mess)
- [Agent 群聊桌面插件](/plugins/catalog#agent-group-chat)
- [rpi-a2a（A2A 任务服务）](/extensions/packages/rpi-a2a)
- [rpi-mess README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-mess/README.md)
- [rpi-mess 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-mess)
- [crates.io: rpi-mess](https://crates.io/crates/rpi-mess)
- [GitHub Release: rpi-mess-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-mess-v0.1.6)
- [扩展目录](/extensions/catalog)

