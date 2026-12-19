# 终端使用指南

这一页介绍 rpi 的日常使用：命令行选项、交互界面、斜杠命令、会话操作、内置工具、项目资源与主题。

## 启动方式

| 命令 | 说明 |
| --- | --- |
| `rpi` | 默认 TUI。已安装 `rpi-tui` 扩展时使用扩展界面，否则回退到内置 TUI |
| `rpi --console` | 逐行对话，不依赖 TUI，即使已安装 `rpi-tui` 也会进入控制台 |
| `rpi "问题"` | 交互模式启动并把问题作为首条消息 |
| `rpi -p "问题"` | 单次运行，输出后退出 |
| `rpi --mode json -p "问题"` | 单次运行，输出 JSON 事件流 |
| `rpi --mode rpc` | 以 JSONL RPC 方式运行，供程序驱动 |
| `rpi --mini -p "问题"` | 一次性运行，使用内存会话、不持久化 |
| `rpi @文件 "问题"` | 把文件内容放进第一条消息 |
| `rpi --server` / `rpi --connect` | 无头服务端与远程 TUI，见[远程模式](./remote.md) |

## 常用全局选项

```text
--provider <name>              指定 Provider 名称
--model <pattern>              模型 ID，支持 provider/model 和 thinking 后缀
--api-key <key>                本次运行覆盖凭据
--base-url <url>               覆盖模型 endpoint
--timeout <seconds>            LLM 请求总超时（默认 600）
--stream-idle-timeout <sec>    流式响应字节之间的最大等待（默认 300，0 禁用）
--thinking <level>             标准档位或模型声明的原生档位
--console                      逐行对话
--print, -p                    单次运行并退出
--mode text|json|rpc           输出模式
--continue, -c                 继续最近会话
--resume, -r                   选择历史会话
--session <id|path>            恢复已保存的会话
--session-id <id>              使用完整会话 ID，不存在时创建
--fork <id|path>               从历史创建新会话
--session-dir <dir>            指定会话目录
--name, -n <name>              会话显示名称
--tools <list>                 只允许指定工具
--exclude-tools <list>         禁用指定工具
--no-tools                     禁用所有工具
--no-builtin-tools             禁用内置工具（read/bash/edit/write/docs）
--no-skills                    跳过技能发现
--no-prompt-templates          跳过提示词模板发现
--no-context-files             跳过 AGENTS.md / CLAUDE.md 发现
--no-extensions                禁用扩展加载
--extensions-dir <dir>         额外扫描扩展目录
--package-only / --project-only 只加载当前项目资源，排除全局资源
--list-models [search]         列出可用模型（可带模糊搜索）
--offline                      禁用启动时的网络检查
--export <file>                把 JSONL 会话导出为 HTML
--tui-mode <mode>              TUI buffer：regular 或 fullscreen
--system-prompt <text|file>    替换默认系统提示词
--append-system-prompt <text>  追加系统提示词（可重复）
--debug-system-prompt          把解析后的系统提示词各段打印到 stderr
--verbose                      显示启动警告
--no-themes                    关闭主题目录发现与扩展主题
```

按名称查找会话时优先匹配完整会话 ID；ID 前缀或文件名片段必须只命中一场会话，否则请传入准确路径。相对路径以启动目录为基准。`--session` 的文件必须在配置的会话目录下；`--fork` 可以读取该目录外的文件。

## 交互界面

### 启动与上下文

安装 `rpi-tui` 后，启动页的 `Context` 会列出实际加载成功的系统提示词和项目指令文件路径：

- `SYSTEM.md`、`APPEND_SYSTEM.md`
- `AGENTS.md`、`CLAUDE.md`

项目级的 `SYSTEM.md` 和 `APPEND_SYSTEM.md` 优先于全局同名文件。没有加载文件时启动页会省略 `Context`。设置 `quietStartup: true` 可隐藏启动资源清单。

`/context` 在临时面板中显示当前完整资源清单，可输入文字筛选，↑/↓ 浏览，`Esc` 或 `Enter` 关闭。关闭只移除面板，不会清空聊天记录、模型上下文或已加载文件。

### 终端模式与历史

- macOS 默认使用 `regular` 模式，由终端提供原生滚动。
- 其他平台默认使用 `fullscreen` 模式。
- 两种模式都可以用 `/history older`、`/history newer`、`/history latest` 翻页。
- 全屏模式按 `Ctrl+Shift+F` 搜索当前历史页，`Enter` / `Shift+Enter` 跳到下一条或上一条命中。
- 全屏模式和 `--connect` 下向上滚动时，底部会显示 `↓ Jump to latest message · End`；点击或按 `End` 回到最新消息，保留草稿和焦点。
- 可在 `settings.json` 的 `keybindings` 中设置 `"tui.altScreen.bottom": "ctrl+end"`，设为 `null` 可禁用按键（点击入口仍可用）。

### 数学公式

助手回复中的 LaTeX 公式会渲染成可读的 Unicode 文本，无需终端图片协议：

- 行内公式 `$e^{i\pi}+1=0$` 显示为 `e^(iπ)+1=0`。
- 独立公式 `$$…$$`、`\[…\]` 以及 `\begin{aligned}`、`\begin{pmatrix}`、`\begin{cases}` 等环境保留多行多列结构。
- 覆盖常见希腊字母、运算符、`\frac`、`\sqrt`、上下标、`\mathbb`、`\mathcal`、`\text`、`\operatorname`、`\hat`、`\vec`、`\overline` 等。
- 终端无法精确排版 TeX，未知命令保留命令名；代码块和行内代码中的 `$` 保持原样，`$5` 不会被当作公式。

### 更新日志

- `/changelog` 显示当前二进制对应的最新发布说明。
- `/changelog all` 显示完整历史。
- 更新后第一次启动新会话会展示自上次阅读以来的新版本说明；恢复会话时提示延后到下一次新会话。
- 已读版本记录在全局 `settings.json` 的 `lastRpiChangelogVersion`。
- `collapseChangelog: true` 可显示简短提示。

## 斜杠命令

| 命令 | 作用 |
| --- | --- |
| `/help` | 本地帮助 |
| `/abort` | 取消正在执行的请求 |
| `/exit`、`/quit` | 退出 |
| `/context` | 查看当前资源清单（可筛选） |
| `/reload` | 重新加载资源、技能和主题；成功后会更新资源清单与技能补全 |
| `/usage` | 查看用量统计 |
| `/theme [名字]` | 选择主题；不带参数打开主题选择器 |
| `/history older|newer|latest` | 翻阅历史消息 |
| `/changelog [all]` | 查看更新日志 |
| `/skills` | 列出已发现的技能 |
| `/skill:名称 [附加要求]` | 显式调用技能 |
| `/skills 名称 [附加要求]` | 旧写法，仍然兼容 |
| `/btw 问题` | 加载 `rpi-btw` 扩展后进行旁问 |

具体命令还会随安装的扩展增加，例如 `/goal`、`/plan` 等。

### 技能命令

```text
/skill:review 检查本次改动，重点关注并发问题
```

- `/` 补全会列出技能名。
- 技能元数据中的 `disable-model-invocation: true` 只阻止模型自动选择，不影响显式调用和补全。
- 设置 `enableSkillCommands: false` 隐藏补全，但手动输入 `/skill:名称` 仍然有效。
- 普通模式下每次调用读取当前技能文件正文；`--resource-config` 精确资源模式使用启动时已验证的正文快照，文件变化需重启生效。
- 附加要求会保留原有空格和换行。
- 未知技能或读取、解析失败的命令会原样进入普通输入流程，不会吞掉请求。

## 内置工具

默认工具包括：

| 工具 | 说明 |
| --- | --- |
| `read` | 读取文件 |
| `bash` | 执行命令 |
| `edit` | 精确文本替换编辑 |
| `write` | 写入文件 |
| `docs` | 查询 rpi 使用手册、扩展开发、Agent 项目结构、Rust 调试和架构说明 |

Windows 上还会默认注册 `powershell`：优先使用 `PATH` 中的 `pwsh`，其次是 `%ProgramFiles%\PowerShell\7\pwsh.exe`，最后回退到 Windows PowerShell 5.1。可以用 `RPI_POWERSHELL_PATH` 固定解释器路径。

### 限制工具集

在项目或全局 `settings.json` 中设置默认工具：

```json
{
  "defaultTools": ["read", "bash", "edit", "write", "docs"]
}
```

也可以在启动时显式指定（`default_tools` 是 `defaultTools` 的别写）：

```sh
rpi --tools read,bash,edit,write,docs -p "检查并修改项目文件"
rpi --tools read -p "只看代码"
rpi --exclude-tools bash -p "不要执行命令"
rpi --no-builtin-tools -p "只用扩展提供的工具"
```

## 项目目录与资源优先级

rpi 使用自己的 `.rpi` 目录：

```text
项目/
└── .rpi/
    ├── settings.json
    ├── SYSTEM.md
    ├── APPEND_SYSTEM.md
    ├── skills/
    ├── prompts/
    ├── themes/
    ├── extensions/
    └── sessions/
```

全局资源位于 `~/.rpi/agent/`，包含同样类型的 `settings.json`、`models.json`、`skills/`、`prompts/`、`themes/`、`extensions/`。

- 同名资源冲突时，**项目资源优先于全局资源**。
- 项目级 `.rpi/settings.json` 可以追加自定义目录：

```json
{
  "skillDirs": ["./team-skills"],
  "promptDirs": ["./prompts/shared"],
  "extensionDirs": ["./target/debug"]
}
```

路径相对于项目根目录。`skills`、`prompts`、`extensions` 是对应 `*Dirs` 字段的简写。

### 只加载项目资源

```sh
rpi --package-only
rpi --project-only   # 等价别名
```

两者都会加载当前项目的技能、提示词、主题、扩展和 Package，并读取项目 `.rpi/settings.json`，不加载全局资源。`--local-only` 语义不同，只加载通过 `--extensions-dir` 或 `--extension` 显式指定的扩展。

配置目录和会话目录可以重定位：

```sh
RPI_CODING_AGENT_DIR=/work/rpi-agent rpi
RPI_CODING_AGENT_SESSION_DIR=/work/sessions rpi
```

优先级：命令行 `--session-dir` → `settings.json` 的 `sessionDir` → `RPI_CODING_AGENT_SESSION_DIR` → 默认 `<cwd>/.rpi/sessions`。

## 自定义主题

主题文件是 pi 兼容的 JSON（`name` + `colors`），支持 `#rrggbb`、`oklch()` / `okhsl()`、0–255 调色板索引和 `vars` 变量引用，缺省字段回落到默认配色。三个来源：

1. 内置预设：`dark`、`light`、`monochrome`
2. 文件路径：`rpi --theme ~/ocean.json`，或 `settings.json` 的 `"theme"` 字段（`--theme` 优先）
3. 主题目录发现：`~/.rpi/agent/themes/*.json` 和 `.rpi/themes/*.json`（项目优先于全局）

`/theme` 选择器在三个内置项之后列出发现的主题，选中即生效并持久化；`/theme <名字>` 直接应用。扩展包也可以通过资源发现声明 `themePaths`。`--no-themes` 关闭目录发现与扩展主题。不受信任的项目不会加载 `.rpi/themes/`，`/reload` 会重建主题列表。

## 远程模式

把 Agent 运行在无头服务端，用另一个进程的 TUI 远程驱动：

```sh
rpi --server --port 9899
rpi --connect 127.0.0.1:9899 --token <token>
```

服务端默认启用 token 认证，客户端没有任何本地 Agent 资源。完整协议、可用命令与限制见[远程模式](./remote.md)。
