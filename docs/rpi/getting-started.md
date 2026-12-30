---
title: "安装 rpi 与首次运行"
description: "在 macOS、Linux 或 Windows 上通过 Homebrew、Scoop、npm、Cargo 或预编译脚本安装 rpi，检查版本、配置模型并启动第一次会话。"
---

# 安装与第一次运行

## 安装 rpi

### 预编译二进制（macOS / Linux）

以下方式任选一种。预编译方式需要 `curl`、`tar` 和 `sha256sum` 或 `shasum`。从 GitHub API 获取固定标签的安装脚本，再从官方镜像下载对应平台的归档并校验 SHA-256。

<<< @/snippets/install-rpi.sh

安装目录是 `~/.local/bin`。请把 `export PATH="$HOME/.local/bin:$PATH"` 加入 shell 启动文件。若版本不符，用 `command -v rpi` 检查当前路径。

预览时在 `sh "$script"` 后加 `--dry-run` 并去掉最后一行中 `)` 后面的命令。移除 `--cdn https://assets.bigfisharc.cn` 则从 GitHub Releases 下载。也可[手动下载归档和校验文件](https://github.com/bigfish1913/pi-rust/releases/tag/v1.5.0)。

### Windows（x64）

在 PowerShell 5.1 或更高版本中运行：

<!-- @include: @/.vitepress/includes/install.md#powershell -->

脚本会校验 SHA-256 并安装到 `%LOCALAPPDATA%\Programs\rpi`，按提示把目录加入 `PATH`。`-DryRun` 可预览，`-Version` 和 `-Dir` 可指定版本与目录。

### npm

需要 Node.js 20+，不需要 Rust：

<!-- @include: @/.vitepress/includes/install.md#npm -->

npm 安装器会下载对应平台的 GitHub Release 二进制，并校验压缩包和可执行文件的 SHA-256。支持 macOS x64/ARM64、Windows x64、Linux x64（glibc/musl）和 ARM64 glibc。

若出现 `download interrupted`，请检查 GitHub Release 下载连通性，或使用本页的预编译安装方式。更多[安装排障](./troubleshooting.md#install)。

### Cargo

需要 Rust 1.88+：

<!-- @include: @/.vitepress/includes/install.md#cargo -->

### 包管理器

**Homebrew** 支持 Apple 芯片的 Mac 和 Linux（glibc，x64 / ARM64）。Intel Mac 可用本页的预编译安装脚本。

<!-- @include: @/.vitepress/includes/install.md#brew -->

**Scoop** 适用于 Windows x64。在 PowerShell 中执行以下命令。已添加 `bigfish1913` 软件源时，跳过第一行。

<!-- @include: @/.vitepress/includes/install.md#scoop -->

## 第一次运行

在项目目录中运行：

```sh
rpi
```

默认进入终端界面（TUI）。宿主不会自动安装扩展；推荐安装一次官方 `rpi-tui` 扩展：

```sh
rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4
```

未安装扩展时仍会使用内置 TUI，但内置界面已停止更新，并将在后续版本移除。也可以用 `rpi --native-tui` 在单次启动中选择内置界面。

### 其他运行方式

```sh
# 逐行对话，不依赖 TUI 扩展
rpi --console

# 单次提问后退出
rpi -p "总结这个项目的 README"

# 机器可读的 JSON 事件流
rpi --mode json -p "列出项目的风险"

# 一次性运行，不保存会话
rpi --mini -p "解释这个错误"

# 把文件内容放进第一条消息
rpi @README.md "给出这个项目的改进建议"
```

控制台中输入 `/help` 查看本地帮助，`/abort` 取消当前请求，`/exit` 或 `/quit` 退出。

## 配置模型

### 使用环境变量或登录

```sh
# Anthropic
export ANTHROPIC_API_KEY='your-anthropic-api-key'

# 或 OpenAI-compatible provider
export OPENAI_API_KEY='your-openai-api-key'

rpi -p "hello"
```

也可以使用登录命令和凭据检查（不会发起网络请求）：

```sh
rpi auth login
rpi auth check
rpi auth check --provider gateway --json
rpi auth logout
```

### 自定义 OpenAI 兼容网关

创建或编辑 `~/.rpi/agent/models.json`（Windows 为 `%USERPROFILE%\.rpi\agent\models.json`）：

```json
{
  "providers": {
    "gateway": {
      "api": "openai-completions",
      "baseUrl": "https://api.example.com/v1",
      "apiKey": "$RPI_GATEWAY_API_KEY",
      "models": [
        { "id": "your-model-id", "name": "My Gateway Model" }
      ]
    }
  }
}
```

然后在启动 rpi 的终端中设置：

```sh
export RPI_GATEWAY_API_KEY='your-api-key'
rpi auth check --provider gateway
rpi --model gateway/your-model-id
```

模型 ID 要同时匹配 JSON 文件和启动命令。使用自定义配置目录时可设置绝对路径 `RPI_CODING_AGENT_DIR`。

### 查看可用模型

```sh
rpi --list-models
rpi --list-models claude
```

不传 `--model` 时，rpi 会优先选择已经认证的模型。

## 会话基础

会话默认保存在当前项目的 `<cwd>/.rpi/sessions`，以 JSONL 记录：

```sh
rpi --continue                    # 继续最近会话（-c）
rpi --resume                      # 选择历史会话（-r）
rpi --session <id|path>           # 恢复指定会话
rpi --fork <id|path>              # 从历史创建新会话
rpi --name "修复登录"             # 设置会话显示名称
rpi --session-dir ./sessions      # 指定会话目录
rpi --no-session                  # 使用临时会话
```

运行中途崩溃后，rpi 会从最后一个已提交帧恢复，而不是重放整轮。`--mini` 使用内存会话并禁用持久执行，会话在进程结束时消失，不能导入、导出、分叉或恢复。

## 下一步

- [终端使用指南](./guide.md)：斜杠命令、快捷键、工具、主题、历史与技能
- [配置与模型](./configuration.md)：完整模型配置、`settings.json`、压缩和超时
- [资源管理](./resources.md)：安装扩展、Package 与技能
- [远程会话指南](/extensions/guides/remote)（`rpi-server` 扩展）
- [SDK 集成](./sdk.md)：在 Rust 项目里嵌入 Agent
