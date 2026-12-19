# 智能体与 ACP 后端

WorkrPi 默认用 rpi（RPI）运行对话，也可以连接节点上安装的其他 Agent：Claude、Codex、OpenCode 和 Pi。它们通过 ACP（Agent Client Protocol）执行。

## 选择默认智能体

打开「设置 → 智能体 → 默认智能体」，选择新对话使用的 Agent。初始值为 **RPI**。

- 选择后保存在本机桌面设置中。
- 保存偏好后，点击项目旁 `+` 或从项目欢迎页发送首条消息，才会用所选后端新建对话。
- Agent 在该项目目录启动；项目也可以指向独立的 Git worktree。
- 已在运行的会话继续使用其持久绑定，切换默认智能体不会影响它们。

也可以点输入框底部的智能体图标或模型名，在同一面板里：

- 搜索智能体、模型和供应商
- 点左侧图标预览不同智能体
- 点齿轮打开对应设置
- 在欢迎页或已连接 Agent 中查看其返回的模型和思考等级

选择其他智能体时，需要确认新建对话。已有对话和默认智能体保持不变，草稿不会自动发送。

## 已安装、未登录与可用

桌面端会区分三种状态：

| 状态 | 含义 |
| --- | --- |
| 已安装 | 找到了启动程序 |
| 未登录 | 需要先在 Agent 中登录或配置模型 |
| 可用 | 测试连接通过 |

「测试连接」会在临时目录中创建空白 ACP 会话，不会发送提示词，因此无法验证模型额度或实际推理服务。

若 Agent 要求认证，点输入框中的「登录或配置模型」，完成登录后再测试连接。工作台会保留草稿，需要手动重新发送。

## 一键安装与手动安装

连接本机工作台后，点击不可用 Agent 行末的「一键安装」。WorkrPi 使用 Node.js 22.19 或更新版本自带的 npm，把 Agent 安装到桌面配置目录的 `agents/` 下。ACP 初始化通过后会自动重新检测。

连接远程节点时，展开 Agent 行的「安装指引」，在远端执行安装和登录。

| 后端 | 安装命令 | 节点查找的入口 |
| --- | --- | --- |
| Claude | `npm install -g @agentclientprotocol/claude-agent-acp` | `claude-agent-acp` |
| Codex | `npm install -g @agentclientprotocol/codex-acp` | `codex-acp` |
| OpenCode | 按 [官方安装说明](https://opencode.ai/docs/#install) 安装 | `opencode`，WorkrPi 自动传入 `acp` |
| Pi | `npm install -g @earendil-works/pi-coding-agent pi-acp` | `pi-acp`，还需要节点 PATH 上有 `pi` |

也可以使用 pnpm 全局安装。自动检测会依次查找受管安装、节点 PATH、`PNPM_HOME/bin` 和 `PNPM_HOME`。

手动安装完成后点「重新检测 Agent」，再点「测试连接」。如果终端能找到程序而节点找不到：

1. 点击该行的文件夹按钮，手动选择启动程序；或
2. 从更新后的环境重启 WorkrPi 或节点服务。

若此前选择了失效路径，先点「恢复自动检测」。

## 手动配置启动命令

节点默认在 PATH 中查找各后端入口。可通过启动桌面应用或无头节点前的环境变量覆盖：

| 后端 | 程序变量 | 参数变量（JSON 字符串数组） |
| --- | --- | --- |
| Claude | `RPI_WORK_CLAUDE_ACP_BIN` | `RPI_WORK_CLAUDE_ACP_ARGS` |
| Codex | `RPI_WORK_CODEX_ACP_BIN` | `RPI_WORK_CODEX_ACP_ARGS` |
| OpenCode | `RPI_WORK_OPENCODE_ACP_BIN` | `RPI_WORK_OPENCODE_ACP_ARGS` |
| Pi | `RPI_WORK_PI_ACP_BIN` | `RPI_WORK_PI_ACP_ARGS` |

程序须为绝对路径，或能在节点宿主 PATH 的绝对目录中解析的单个名称。

Windows 上通过 npm 安装 Claude、Codex 或 Pi 后，在 PowerShell 中显式指定 `node.exe` 和实际入口文件：

```powershell
$node = (Get-Command node.exe -ErrorAction Stop).Source
$packages = npm root -g

$env:RPI_WORK_CLAUDE_ACP_BIN = $node
$env:RPI_WORK_CLAUDE_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages '@agentclientprotocol/claude-agent-acp/dist/index.js')) -Compress

$env:RPI_WORK_CODEX_ACP_BIN = $node
$env:RPI_WORK_CODEX_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages '@agentclientprotocol/codex-acp/dist/index.js')) -Compress

$env:RPI_WORK_PI_ACP_BIN = $node
$env:RPI_WORK_PI_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages 'pi-acp/dist/index.js')) -Compress
$env:Path = "$(npm prefix -g);$env:Path"
```

从同一个 PowerShell 启动 WorkrPi 或节点，让进程继承这些变量。使用系统服务启动节点时，请在服务运行环境中设置后重启服务。

## Pi 的登录与模型来源

Pi 默认使用独立配置：

- 点「登录」后，在终端输入 `/login`。
- 点「模型配置」后，可输入 `/model` 选择模型。

通过 WorkrPi 安装 Pi 后，还可以在「Pi 模型来源」中选择本机已保存的自定义供应商，点「允许复用」：

- 支持带 API Key、标准 API 和模型列表的供应商。
- OAuth、额外认证请求头以及手动指定的 Pi 启动程序不支持复用。
- 复用只对**新启动**的本机受管 Pi 进程生效，子进程也可能继承该环境变量。
- 点「Pi 独立配置」可停止向新进程提供密钥；已运行的会话不会自动重启。

## ACP 会话规则

- 节点 sidecar 文件 `<data>/rpc/agent-sessions.json` 保存会话绑定、摘要和消息事件。
- 工作台会话 ID 与 Agent 返回的会话 ID 分开保存。
- ACP 进程由节点工作空间持有。切换页面不会取消正在执行的提示；停止需要显式操作。
- 删除会话会清理本地绑定及其托管进程，但不会删除 Agent 自己保存的原生历史。
- ACP 在**节点宿主**运行，不在 Web 或 Android 客户端启动。远程访问取决于节点公布的能力。
- ACP 的模型和推理选项来自该 Agent 公布的 `configOptions`，只影响当前会话，不会写成 RPI 默认值。
- 恢复依赖 Agent 真正支持 load/resume；能力缺失或恢复失败会明确报错。
- ACP 会话暂不支持 Fork/Clone，也不承诺与 RPI 相同的资源安装、队列、压缩、原生旁问限制或多模态能力。
- 取消使用 ACP notification：提示有独立的 10 分钟截止；普通控制请求为 30 秒。

## 权限与安全

ACP Agent 是拥有当前用户权限的本机 CLI，**不是安全沙箱**。切换 `configOptions` 中的权限模式可能改变 Agent 的权限策略，请阅读各 Agent 自己的说明。工作台不会自动选中免权限模式，也不会为连接测试批准工具。

节点重启后，已检查点的中断输出会保留为历史并标记失败或中断；load/resume 期间的权限请求会被取消而不会自动批准。

## 排查

| 现象 | 检查 |
| --- | --- |
| 终端可用但 WorkrPi 检测不到 | 从同一环境启动 WorkrPi/节点，或手动选择启动程序 |
| macOS 的 PATH 只在终端生效 | 在终端中运行 `/Applications/WorkrPi.app/Contents/MacOS/WorkrPi` |
| 「已安装」但「未登录」 | 在该 Agent 行点「登录」或「模型配置」，完成后再测试连接 |
| 测试连接成功但模型不可用 | 测试只验证握手，需实际新建对话验证额度与模型 |
| 点击提示安装但无法完成 | 确认 Node.js 22.19+；远程节点需在远端安装 |
