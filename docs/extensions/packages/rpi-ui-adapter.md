# `rpi-ui-adapter` — Open WebUI 适配器

`rpi-ui-adapter` 把 rpi 连接到已有的 Open WebUI 实例：安装受管的 Pipe、把事件桥接到 ACP，并为原生 rpi 会话启动 ACP 进程。文档化的集成版本为 Open WebUI 0.12.2。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-ui-adapter`（Open WebUI 适配器） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.1.6` |
| crates.io 最新版本 | `0.1.6` |
| 源码 | [packages/rpi-ui-adapter](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ui-adapter/README.md) · [crates.io](https://crates.io/crates/rpi-ui-adapter) |
| 安装（推荐） | `rpi install rpi-ui-adapter` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-ui-adapter --github pi-rust/rpi-extension --version 0.1.6` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 154 |
| crates.io 近 90 天下载 | 154 |
| GitHub Release 平台归档下载 | 18（`rpi-ui-adapter-v0.1.6`，6 个平台归档；清单 `rpi-extension.json` 下载 29） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 主要能力

- **受管 Pipe**：首次运行在 Open WebUI 中安装或更新名为 rpi 的受管 Pipe；同名的非受管 Function 会被保留。
- **事件桥接**：把 ACP 事件转换为 Open WebUI 中的流式文本、思考与可展开的工具结果卡片。
- **会话复用**：当用户、聊天与会话前缀匹配时复用已保存的 ACP 会话；编辑或重试时可根据可见文本历史开始新会话。需要同时保留 Open WebUI 的会话索引与 rpi 的 ACP 历史以维持重开行为。
- **权限模式**：默认 `ask`，把真实的 ACP 权限请求映射为确认对话框；`deny` 取消请求；`bypass` 选择允许选项。
- **仅文本聊天**：当前适配器处理文本聊天，不提供其余多模态界面。

## 安装与配置

```sh
rpi install rpi-acp --github pi-rust/rpi-extension
rpi install rpi-ui-adapter --github pi-rust/rpi-extension
rpi --webui=openwebui
```

在项目目录首次运行会创建 `.rpi/webui/openwebui.json` 并在配置缺失时退出。填入 Open WebUI 实例地址，并通过环境变量提供管理员 token（或配置 `tokenEnv`）：

```json
{
  "url": "http://127.0.0.1:8080",
  "tokenEnv": "OPENWEBUI_TOKEN"
}
```

```sh
export OPENWEBUI_TOKEN='<open-webui admin token>'
rpi --webui=openwebui
```

- 安装或更新受管 Pipe 需要管理员权限。
- 相同设置下后续启动可复用 `.rpi/webui/.state/openwebui.json`。
- `url` 是 rpi 访问 Open WebUI 的地址；`adapter.url` 是 Open WebUI 后端访问 rpi 的地址。Open WebUI 运行在 Docker 中时，请把 `adapter.url` 设置为容器可访问的地址。
- `adapter.bind` 默认 `127.0.0.1:5234`；使用通配绑定（如 `0.0.0.0`）时必须显式提供可达的 `adapter.url`。

## 配置项与限制

| 字段 | 说明 |
| --- | --- |
| `url` | rpi 访问 Open WebUI 的地址 |
| `tokenEnv` | 保存管理员 token 的环境变量名 |
| `adapter.bind` | ACP 桥接监听地址，默认 `127.0.0.1:5234` |
| `adapter.url` | Open WebUI 后端访问 rpi 适配器的可达地址 |
| `permissions` | `ask`（默认）、`deny` 或 `bypass` |

- 需要原生 rpi 已配置模型，并同时安装 `rpi-acp`。
- 权限设置只影响 Agent 发起的权限请求；客户端自身能力仍取决于 Open WebUI 与适配器版本。
- 测试：`cargo test --locked -p rpi-ui-adapter`；Docker 与完整中文配置示例见包内中文 README。

## 相关链接

- [界面与服务指南](/extensions/guides/frontends#rpi-ui-adapter)
- [rpi-acp（ACP 协议与会话）](/extensions/packages/rpi-acp)
- [rpi-ui-adapter README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-ui-adapter/README.md)
- [rpi-ui-adapter 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-ui-adapter)
- [crates.io: rpi-ui-adapter](https://crates.io/crates/rpi-ui-adapter)
- [GitHub Release: rpi-ui-adapter-v0.1.6](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-ui-adapter-v0.1.6)
- [扩展目录](/extensions/catalog)

