---
description: "使用 rpi-devflow 串联需求澄清、只读规划、并行委派和结果验收，核对内置扩展、平台与会话限制。"
---

# rpi-devflow 开发工作流

`rpi-devflow` 是一个协作开发 Agent 包。它参考 OpenMatrix 的交互问答、任务依赖和验收阶段，把开发任务组织为四个阶段：

1. **澄清**：先讨论目标和验收条件，用 `rpi-ask-user` 的 `ask_user` 确认关键决策。
2. **规划**：用 `rpi-plan-mode` 的 `plan_mode_start` 进入只读规划模式，调查后用 `plan_mode_complete` 提交 Markdown 计划。
3. **并行执行**：按计划拆分任务，通过 `rpi-subagents` 的 `delegate_task` 并行执行已就绪且写入范围互不重叠的任务。
4. **验收**：父 Agent 检查实际产物，运行适用的检查，逐项报告验收结果。

## 安装

```sh
rpi package install rpi-devflow --version 0.1.0
```

如果 GitHub 下载超时，可改用该版本的官方镜像清单。

```sh
rpi package install rpi-devflow --manifest https://assets.bigfisharc.cn/rpi-package/releases/rpi-devflow-v0.1.0/release.json
```

带预构建扩展的归档支持 Apple Silicon macOS（`aarch64-apple-darwin`）和 Windows x64（`x86_64-pc-windows-msvc`）。本地构建：

```sh
python3 scripts/build_package.py rpi-devflow --out dist/rpi-devflow
```

本地构建目录可通过 HTTP 提供，再给安装命令传 `--manifest <URL>/release.json`。

## 使用

在加载了包资源的会话里，用聊天描述开发任务，或使用包内命令：

```text
/om {"task":"实现某个功能并补齐测试"}
```

在 WorkrPi 中，于「资源配置」选择主包 `rpi-devflow` 及所需扩展（`rpi-ask-user`、`rpi-plan-mode`、`rpi-subagents` 已随包提供），然后新建会话描述任务。

### 使用 rpi 0.34.0 时

该版本的 `rpi run package` 使用固定资源配置，宿主会拒绝规划模式切换工具集。可在目标项目目录启动普通 rpi 会话，直接加载已安装包的扩展和指令：

**macOS**

```sh
bundle="${RPI_CODING_AGENT_DIR:-$HOME/.rpi/agent}/packages/rpi-devflow"
rpi --local-only --no-skills --no-prompt-templates \
  --extensions-dir "$bundle/extensions" \
  --append-system-prompt "$(cat "$bundle/instructions/SYSTEM.md")" \
  --tools read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task
```

**Windows PowerShell**

```powershell
$agentDir = if ($env:RPI_CODING_AGENT_DIR) { $env:RPI_CODING_AGENT_DIR } else { Join-Path $HOME '.rpi/agent' }
$bundle = Join-Path $agentDir 'packages/rpi-devflow'
$instructions = Get-Content (Join-Path $bundle 'instructions/SYSTEM.md') -Raw -Encoding UTF8
rpi --local-only --no-skills --no-prompt-templates `
  --extensions-dir (Join-Path $bundle 'extensions') `
  --append-system-prompt $instructions `
  --tools 'read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task'
```

需要 JSONL RPC 时在启动命令后加 `--mode rpc`，用 `prompt` 发起工作流；收到 `ui_dialog_request` 后，用同一 `requestId` 发送 `ui_dialog_response`。

## 包内容

```text
packages/rpi-devflow/
├── rpi-package.json
├── rpi-package.catalog.json
├── extensions.lock.json           # 三个扩展的精确版本与平台校验值
├── instructions/SYSTEM.md
└── commands/om.md
```

| 配置 | 内容 |
| --- | --- |
| 工具 | `read`、`bash`、`edit`、`write`、`docs`、`ask_user`、`plan_mode_start`、`plan_mode_complete`、`delegate_task` |
| 内置扩展 | `rpi-ask-user`、`rpi-plan-mode`、`rpi-subagents` |
| 命令 | `om`（`task` 字符串参数） |

## 注意事项

- `rpi-plan-mode` 只允许 `read`、`bash`、`docs`、`plan_mode_complete`；`bash` 仅用于非修改性检查，不是只读沙箱。
- `delegate_task` 创建宿主管理的内存子会话，与父会话共享工作区和扩展状态，不是文件系统沙箱。并行任务必须明确文件归属并互不重叠。
- 子 Agent 的 `status: "completed"` 或退出码 0 不等于任务通过验收；需要检查产物、运行验证命令并处理 `turnLimited`。
- 每次委派都应自包含：目标、上下文、允许范围、约束、验收检查和预期报告。

## 相关阅读

- [扩展：任务、规划与协作](/extensions/guides/agent-workflow)
- [Agent Package 打包与发布](./authoring.md)
