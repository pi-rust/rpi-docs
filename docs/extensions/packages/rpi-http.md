# `rpi-http` — HTTP/SSE API 服务

`rpi-http` 以 HTTP/SSE API 提供共享运行时（无前端）。扩展入口 `rpi --http` 与独立可执行文件 `rpi-http-service` 共用 `rpi-httpcore` 的配置、路由、Cookie 认证和 Host/Origin 检查。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-http`（HTTP/SSE API 服务） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.2.16` |
| crates.io 最新版本 | `0.2.16` |
| 源码 | [packages/rpi-http](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-http/README.md) · [crates.io](https://crates.io/crates/rpi-http) |
| 安装（推荐） | `rpi install rpi-http` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-http --github pi-rust/rpi-extension --version 0.2.16` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 753 |
| crates.io 近 90 天下载 | 753 |
| GitHub Release 平台归档下载 | 19（`rpi-http-v0.2.16`，6 个平台归档；清单 `rpi-extension.json` 下载 16） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 启动与配置

```sh
rpi install rpi-http
rpi --http --bind 127.0.0.1 --port 3030
rpi --http=/path/to/http.json --port 3031
rpi --http=help

# 独立可执行文件
rpi-http-service --project /path/to/project --rpi-bin /path/to/rpi --port 3030
```

- 服务暴露 `/api/v1` 与 SSE 事件流。
- 访问认证使用 `RPI_HTTP_PASSWORD`；允许的 Host 使用 `RPI_HTTP_ALLOWED_HOSTS`。旧版 `RPI_WEB_*` 变量作为后备。
- `--http=CONFIG` 加载指定的 JSON 配置文件：相对路径基于该文件解析，插件的 `--bind` 与 `--port` 作为监听覆盖。
- 使用 `--port 0` 时，从绑定后打印的地址获取实际端口。
- 每个进程只能选择一种服务模式：`--http` 与 `--webserver`、`--web`、`--server`、`--webui`、`--acp`、`--mcp` 互斥。

## 接口与会话边界

- HTTP 服务拥有自己的活动会话注册表和原生子会话；加载插件的 Agent 会话与这些子会话相互独立（各自有独立的运行、对话和事件）。
- 需要共享活动会话的客户端应指向同一个服务实例，并保持每个注册表文件只有一个写入者。
- 支持通过配置文件控制项目、会话目录与监听参数；详细配置项见 `rpi-httpcore` 的独立服务说明。
- 扩展声明 `{"ownsStdio":true}`，`SessionStart` 在专用运行时启动服务，`SessionShutdown` 发送停止并 join 工作线程，`StdioLifecycle` 报告退出码；原生子宿主默认使用当前 `rpi` 可执行文件。

## 安全与运维

- 认证使用共享 Cookie 与 Host/Origin 检查；公网部署请放在 HTTPS 反向代理后并限制来源网络。
- 不要把密码或 token 写入配置文件示例或公开日志。
- 验证：`cargo test -p rpi-http -p rpi-httpcore --lib`；真实宿主冒烟可设置 `RPI_NATIVE_BIN`、`RPI_HTTP_EXTENSION` 后运行 `node packages/rpi-http/tests/native-smoke.cjs`（使用隔离配置，不发模型调用）。
- 不使用前端静态资源；需要浏览器界面请使用 [rpi-web](/extensions/packages/rpi-web)。

## 相关链接

- [界面与服务指南](/extensions/guides/frontends#rpi-http)
- [rpi-web 浏览器工作区](/extensions/packages/rpi-web)
- [rpi-server 原生 RPC 服务](/extensions/packages/rpi-server)
- [rpi-http README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-http/README.md)
- [rpi-http 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-http)
- [crates.io: rpi-http](https://crates.io/crates/rpi-http)
- [GitHub Release: rpi-http-v0.2.16](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-http-v0.2.16)
- [扩展目录](/extensions/catalog)

