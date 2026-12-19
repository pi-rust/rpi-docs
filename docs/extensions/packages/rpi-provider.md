# `rpi-provider` — 模型供应商集合

`rpi-provider` 用一个原生扩展注册多个推理供应商，并为宿主的 OpenAI Responses 供应商增加浏览器登录。模型与凭据仍使用各自的 Provider ID 保存在 `models.json` 与 `auth.json` 中，可用 `/providers` 查看 ID、维护者与协议。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-provider`（模型供应商集合） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.1.17` |
| crates.io 最新版本 | `0.1.17` |
| 源码 | [packages/rpi-provider](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-provider/README.md) · [crates.io](https://crates.io/crates/rpi-provider) |
| 安装（推荐） | `rpi install rpi-provider` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-provider --github pi-rust/rpi-extension --version 0.1.17` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 22 |
| crates.io 近 90 天下载 | 22 |
| GitHub Release 平台归档下载 | 35（`rpi-provider-v0.1.17`，6 个平台归档；清单 `rpi-extension.json` 下载 42） |
| Release 发布时间 | 2026-12-11 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 支持的供应商

| Provider ID | 内置模型目录 | 认证方式 |
| --- | --- | --- |
| `github-copilot` | `gpt-5-mini` | GitHub.com 设备授权 |
| `deepseek` | `deepseek-v4-pro`、`deepseek-flash` | `DEEPSEEK_API_KEY` 或宿主提供的凭据 |
| `openrouter` | `openrouter/auto` | 浏览器授权或 `OPENROUTER_API_KEY` |
| `opencode-go` | 33 个模型（从 `kimi-k3` 起） | OpenCode Console 授权或 `OPENCODE_API_KEY` |
| `llama-cpp` | `local` | 匿名或 `LLAMA_CPP_API_KEY` |
| `proxy` | `default` | 匿名或 `PROXY_API_KEY` |
| `antigravity` | 6 个模型（含 `antigravity-gemini-3.8-flash`） | 仅 OAuth |
| `openai-codex` | `gpt-6.1-sol`、`gpt-6.1-terra`、`gpt-5.6-luna` | 仅 OAuth |

`/providers` 还列出 `openai`（目录与传输来自宿主自身）。Antigravity OAuth 需要构建或环境提供 `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` 与 `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET`。

## 安装与选择模型

```sh
rpi install rpi-provider
# 或显式从官方仓库安装预编译归档
rpi install rpi-provider --github pi-rust/rpi-extension
rpi --list-models
rpi auth login --provider deepseek
rpi auth check --provider deepseek --json
rpi --provider deepseek --model deepseek-flash

# 本地或代理服务需要先启动兼容服务器
rpi --provider openrouter --model openrouter/auto
rpi --provider llama-cpp --model local --base-url http://localhost:8080/v1
rpi --provider proxy --model default --base-url http://localhost:8080/v1
```

- 凭据解析顺序：`--api-key` → `auth.json` → `models.json` → 供应商环境变量；每个凭据属于其 Provider ID，再次登录会替换该 ID 的已保存凭据。
- API Key 供应商的登录可用 `rpi auth login --provider <id> --no-extensions` 走宿主手动输入密钥流程。
- 预编译升级使用 `rpi update`。
- **从旧 `rpi-providers` 迁移**：`rpi uninstall rpi-providers` 后 `rpi install rpi-provider`；已有凭据与模型配置保留。旧源码链接用 `rpi package unlink providers` 移除；在链接捆绑包前先移除旧的单供应商包（宿主保留每个 Provider ID 的首次注册）。
- 源码链接示例：`cargo run -p rpi-provider --bin rpi-llama -- status` 可检查本地 llama 集成；修改源码链接后执行 `/reload` 或重启；从活跃会话移除捆绑包前先切换到其他 Provider。`/provider remove <id>` 移除某个 Provider 配置。
- WorkrPi 的「设置 → 模型 → 添加供应商」直接集成这些 Provider 与浏览器登录，可由节点按需安装 `rpi-provider`。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-provider)
- [rpi 配置与模型](/rpi/configuration)
- [WorkrPi 模型与供应商](/workrpi/desktop/models)
- [rpi-provider README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-provider/README.md)
- [rpi-provider 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-provider)
- [crates.io: rpi-provider](https://crates.io/crates/rpi-provider)
- [GitHub Release: rpi-provider-v0.1.17](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-provider-v0.1.17)
- [扩展目录](/extensions/catalog)

