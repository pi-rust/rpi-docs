---
description: "排查 rpi 安装、模型连接、扩展加载、远程会话与资源更新故障，按错误现象核对配置和诊断命令。"
---

# 故障排查

## 安装命令失败 {#install}

先运行 `rpi --version` 和 `rpi install --help`。本页以 rpi 1.4.0 为准。macOS / Linux 用 `command -v rpi`，Windows 用 `where.exe rpi` 检查当前终端调用的程序。WorkrPi 选择的运行时可能与终端不同。

| 现象 | 处理方法 |
| --- | --- |
| npm 显示 `download interrupted` | npm 的安装脚本还需要下载 GitHub Release 归档。可改用[预编译安装脚本或手动下载](/rpi/getting-started)。 |
| `invalid Skill index entry` | 技能集 v0.1.5 的清单改名。按名称安装加 `--version 0.1.7`，或[校验 v0.1.5 的 ZIP 并导入](/skills/#安装技能)。 |
| 找不到扩展版本 | 复制[扩展详情页](/extensions/catalog)的仓库和版本。扩展独立发布，预览版本需保留 `-preview`。 |
| `CDN archive failed` 后继续下载 | 安装器可能尝试旧镜像路径或 GitHub。检查最终退出状态及 `installed` 输出。`--cdn` 只影响扩展归档，获取清单仍需访问 GitHub。 |
| Package 下载超时 | 使用[官方镜像的发行清单](/packages/#安装与管理)。大文件可先下载清单和 ZIP，再按 [blogs 示例](/packages/blogs)从本机安装。 |
| `links/reparse points are not owned resource paths` | 使用实际目录路径。macOS 临时目录可能经过 `/var` 链接，进入目录后用 `pwd -P` 获取物理路径。 |

macOS 上，rpi 先校验发行归档及原始动态库，再对暂存的库进行本地签名。安装后的 `.dylib` 字节可能变化。核对发布来源时查看全局资源目录 `native-packages.json` 中的 `prebuilt` 记录。见[签名实现](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/install.rs#L1705)。

## 找不到模型或接口报错

1. 运行 `rpi auth check` 确认凭据来源。
2. 检查 `models.json`、环境变量和 `baseUrl` 是否正确。
3. 使用 `--provider` 和完整的 `provider/model` 排除同名模型歧义。
4. 接口错误会保留 Provider 返回的诊断文本；依次检查 endpoint、认证头、模型 ID 和协议（`anthropic-messages` / `openai-completions`）。
5. 网关兼容性问题可参考 `compat` 字段：`thinkingFormat`、`requiresReasoningContent`、`supportsReasoningEffort`、`requiresThinkingAsText`。

```sh
rpi auth check --provider gateway --json
rpi --model gateway/your-model-id -p "ping"
```

## 流式响应卡住或超时

- 调大或关闭空闲超时：

```sh
rpi --timeout 600 --stream-idle-timeout 0 -p "复现问题"
```

- 或在 `settings.json` 中设置 `"streamIdleTimeout": 300`（0 表示禁用）。
- `--timeout` 限制整个请求的总时长，`--stream-idle-timeout` 只限制响应开始后的字节间隔。

## 扩展加载失败

- 确认 Rust 插件是 `cdylib`，并且与当前平台、架构匹配。
- 临时用 `--extensions-dir target/debug` 指向本地构建目录。
- 保留宿主输出的完整错误信息，检查扩展声明的 SDK ABI 和宿主能力是否被支持。
- 预编译安装在 manifest 缺失、平台缺失或校验失败时会直接失败，不会退回源码编译；需要源码时显式使用 `rpi install NAME --build`。

```sh
rpi --extensions-dir target/debug -p 'echo "hi"'
rpi install my-extension --path ../my-rpi-extension --force
```

## 扩展事件处理器没触发或启动被中止

```sh
export RPI_EVENT_LOG=1
rpi
rpi events tail
```

- 日志默认写入 `~/.rpi/logs/events.jsonl`，可用 `RPI_EVENT_LOG_PATH` 覆盖。
- 查看每次处理器调用的 `result` 是 `Continue`、`Error`、`Abort`、`Panic` 还是 `Timeout`。
- 如果 `BeforeTuiStart` 阶段有扩展返回 veto（`EVENT_HANDLER_ABORT`），CLI 会以退出码 `3` 中止启动并打印原因。
- 没看到事件时，先对照[宿主与模式差异](/extensions/lifecycle#startup)，再用[最小观察扩展](/extensions/lifecycle#example)验证注册与分发。

## 资源没有出现在欢迎页

- 确认文件位于项目 `.rpi/`（或兼容的 `.pi/`）或全局 `~/.rpi/agent/`。
- 同名资源会冲突：检查项目 `.rpi` 是否覆盖了全局资源。
- 使用 `rpi --debug-system-prompt` 查看最终系统提示词、技能和资源计数。
- 用 `/context` 在交互界面查看实际加载的资源清单。
- 安装了全局资源但没有选择时，检查是否使用了 `--package-only` / `--project-only` 或精确资源模式。

## 技能或资源更新不生效

- 资源修改只影响之后的启动，不会改动正在运行的会话。
- 在交互界面执行 `/reload` 刷新技能、提示词与主题；普通模式每次调用会读取当前技能文件。
- 如果有宿主占用同一数据目录，先退出 WorkrPi 或无头节点，再执行 `rpi install` 或 `rpi package update`。
- 事务未完成时运行：

```sh
rpi package recover --scope project
rpi package recover --scope global
```

## rpi-server 连接问题

先确认服务端加载了 `rpi-server` 扩展并报告监听地址。按[远程会话排障表](/extensions/guides/remote#troubleshooting)检查认证、传输类型和子会话状态。

## 会话恢复与分叉问题

- `--session <id|path>` 只接受配置会话目录内的文件；`--fork` 可以读取目录外的文件。
- 按名称查找时优先匹配完整会话 ID；前缀必须唯一，否则传入准确路径。
- `--mini` 使用内存会话，不保存会话，因此不能恢复、导出或分叉。
- 会话目录优先级：`--session-dir` → `settings.json` 的 `sessionDir` → `RPI_CODING_AGENT_SESSION_DIR` → `<cwd>/.rpi/sessions`。

## 诊断开关

只在排查问题时临时启用：

```sh
RPI_AGENT_DIAGNOSTICS=1 RPI_FRAME_DIAGNOSTICS=1 \
  rpi -p "复现问题" 2>rpi-diagnostics.log
```

| 变量 | 输出 |
| --- | --- |
| `RPI_AGENT_DIAGNOSTICS` | 上下文、请求、工具和会话追加延迟 |
| `RPI_FRAME_DIAGNOSTICS` | 持久帧批处理、flush barrier 和写入失败 |
| `RPI_EVENT_LOG` | 扩展事件处理日志 |

诊断不会改变 JSONL 格式，也不会上传到远程服务。

## 版本与文档

- 查看当前版本：`rpi --version`。
- 升级 CLI：`rpi update`；通过 Homebrew 安装时使用 `brew upgrade rpi`。
- 当在线文档和已安装版本不一致时，以对应版本的 Git tag 和仓库内文档为准。
