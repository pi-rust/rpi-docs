# `rpi-node` — 节点发现与本地服务监督

`rpi-node` 提供节点生命周期与发现能力：通过 `rpi --node` 启动发现模式、浏览局域网节点、为指定远端建立本地回环 SOCKS5 代理，以及监督本地节点服务进程。WorkrPi 的桌面协同与远程访问依赖它。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-node`（节点发现与本地服务监督） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.7` |
| crates.io 最新版本 | `0.1.7` |
| 源码 | [packages/rpi-node](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-node/README.md) · [crates.io](https://crates.io/crates/rpi-node) |
| 安装（推荐） | `rpi install rpi-node` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-node --github pi-rust/rpi-extension --version 0.1.7` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 403 |
| crates.io 近 90 天下载 | 403 |
| GitHub Release 平台归档下载 | 36（`rpi-node-v0.1.7`，6 个平台归档；清单 `rpi-extension.json` 下载 57） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 命令行模式

```sh
rpi --node
rpi --node=discovery
rpi --node=help
```

| 模式 | 作用 |
| --- | --- |
| `--node=discovery`（或 `--node`） | 通过 stdio 输出一个校验过的 `node_ready` JSONL 帧并运行到 stdin 关闭或宿主停止；终端中用 Ctrl+C 停止，诊断信息写 stderr。manifest 声明 stdio discovery 与空能力列表；每次启动生成新的 owner epoch，并复用 `~/.rpi/agent/node/identity.json` 中的节点 ID（要求是 ≤4 KiB 的常规 JSON 文件；`RPI_CODING_AGENT_DIR` 可改目录） |
| `--node=browse` | 一次性浏览 `_rpi-node._tcp.local.`，输出 `node_browse` JSONL 帧，包含 `protocol`、`version` 与 `observations`。客户端在登录前验证公布的身份 |
| `--node=connect` | 从 `RPI_NODE_CONNECT_HOST` 与 `RPI_NODE_CONNECT_PORT` 读取目标；向 stdin 发送随机 64 字符十六进制密码与换行并保持 stdin 打开。输出 `node_connect` 帧报告本地 IPv4 回环 SOCKS5 端口、协议与版本。使用远程 DNS（用户名 `work` 与所给密码）；只连接到指定 host/port，关闭 stdin 释放监听与连接 |
| `--node=service` | 桌面启动器用 `RPI_NODE_SERVICE_EXECUTABLE` 指定受信任的服务可执行文件绝对路径；stdin 发送 64 位十六进制控制 token 并保持管道。`rpi-node` 以 `--rpi-node-service` 启动可执行文件并通过私有 stdin 管道传 token；等待启动 token 最多 5 秒、等待 ready 帧最多 25 秒。转发身份、绑定与能力；launcher EOF 或宿主关闭时关闭服务 stdin 并等待最多 11 秒再终止回收进程 |

- 其他服务模式（`--http`、`--mcp`、`--acp`）需要独立进程，因为节点模式独占 stdio。
- 安装：`rpi install rpi-node --github pi-rust/rpi-extension`；本地构建可通过 `rpi --extension <library> --node` 加载。
- 故障语义：没有有效 ready 帧的启动或服务意外退出返回非零状态；服务应使用 stderr 输出诊断，并在 stdin 关闭时释放监听器、状态与子进程。

## Rust API 与嵌入

- 嵌入节点时实现 `NodeExtension` 与 `NodeInstance` 提供领域行为；每个节点启动一个 `NodeHost`（`start` 或 `start_with_adapters`），让协议适配器共享同一实例与 owner epoch。
- 启动会校验身份与 manifest；关闭时会清理会话与子进程。
- 相关内部 crate：`rpi-node-core`（协议中立的身份、发现与能力契约）、`rpi-node-discovery`（按绑定 ID 解析经过认证的外网入口）。
- WorkrPi 使用 `--node=service` 模式把现有工作区与共享控制暴露到私有回环接口；跨网路由与设备隔离说明见 [WorkrPi 工作协同](/workrpi/desktop/collaboration)。
- 安全：发现只提供候选地址，不传输密码或凭据；连接前客户端仍需验证节点身份、协议与健康状态。不要把 64 位控制 token 写入日志。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-node)
- [WorkrPi 节点连接与扫码](/workrpi/desktop/collaboration)
- [rpi-node README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-node/README.md)
- [rpi-node 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-node)
- [crates.io: rpi-node](https://crates.io/crates/rpi-node)
- [GitHub Release: rpi-node-v0.1.7](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-node-v0.1.7)
- [扩展目录](/extensions/catalog)

