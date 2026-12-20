# 安装与第一次运行

## 安装 rpi

### 预编译二进制（macOS / Linux）

不需要 Rust 工具链：

```bash
(
  script=$(mktemp) || exit 1
  trap 'rm -f "$script"' EXIT
  curl -fsSL --proto '=https' --proto-redir '=https' \
    --retry 2 --retry-max-time 30 --connect-timeout 10 --max-time 30 \
    https://raw.githubusercontent.com/bigfish1913/pi-rust/main/scripts/install.sh -o "$script" || exit 1
  sh "$script"
)
```

安装脚本会校验发布的 SHA-256，并安装到 `/usr/local/bin` 或 `~/.local/bin`。

- 预览安装：`sh install.sh --dry-run`
- 指定版本：`sh install.sh --version VERSION`
- 使用可信镜像：`sh install.sh --cdn https://mirror.example`

### Windows（x64）

在 PowerShell 5.1 或更高版本中运行：

```powershell
& ([scriptblock]::Create((Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/bigfish1913/pi-rust/main/scripts/install.ps1).Content))
```

脚本会校验 SHA-256 并安装到 `%LOCALAPPDATA%\Programs\rpi`，按提示把目录加入 `PATH`。`-DryRun` 可预览，`-Version` 和 `-Dir` 可指定版本与目录。

### npm

需要 Node.js 20+，不需要 Rust：

```bash
npm install -g --foreground-scripts @bigfishnpm/rpi
rpi --version
```

npm 安装器会下载对应平台的 GitHub Release 二进制，并校验压缩包和可执行文件的 SHA-256。支持 macOS x64/ARM64、Windows x64、Linux x64（glibc/musl）和 ARM64 glibc。

### Cargo

需要 Rust 1.88+：

```bash
cargo install rpi-cli
rpi --version
```

### 包管理器

```bash
# Homebrew（Apple silicon macOS、Linux）
brew tap bigfish1913/tap && brew install rpi

# Scoop（Windows）
scoop bucket add bigfish1913 https://github.com/bigfish1913/scoop-bucket
scoop install rpi
```

## 第一次运行

在项目目录中运行：

```sh
rpi
```

默认进入终端界面（TUI）。宿主不会自动安装扩展；推荐安装一次官方 `rpi-tui` 扩展：

```sh
rpi install rpi-tui
rpi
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
