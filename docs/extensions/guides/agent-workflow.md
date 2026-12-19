# 任务、规划与协作扩展

这一组扩展帮助 Agent 组织工作：规划、目标追踪、待办、子 Agent、工作流、后台任务、审批与记忆。

## rpi-plan-mode

只读规划模式：先调查需求，再提交一份 Markdown 计划供审阅。它**不是**任务调度器，也不自动批准或执行计划。

### 命令与工具

```text
/plan                  # 查看状态
/plan start            # 进入规划模式
/plan <请求>           # 进入并提交规划请求
/plan show             # 查看当前或上次保存的计划
/plan finalize         # 查看是否已保存计划（不代表批准）
/plan exit             # 离开规划模式
```

模型工具：

- `plan_mode_start`：可选 `request`，进入规划模式。
- `plan_mode_complete`：提交完整 Markdown 计划；最长 50,000 个 Unicode 字符（去除首尾空白后）。计划保存在当前会话分支的 `plan-mode` 条目中。

规划期间允许的工具只有 `read`、`bash`、`docs` 和 `plan_mode_complete`。限制的是工具名，不是 shell 命令：`bash` 仅用于非修改性检查，不是只读沙箱。提交计划后恢复进入前的工具集。

## rpi-goal

为当前会话分支设置一个目标，Agent 会在每次结算后自动继续，直到完成、受阻、等待外部事件或达到限制。

```text
/goal Ship the release, then open the PR
/goal status
/goal pause
/goal resume
/goal stop            # 完成并归档；别名 done / complete
/goal clear
/goal turns 20
/goal time 2h
/goal tokens 100k
/goal start <目标> --notes "补充说明文本" --tokens 100k
```

- 目标保存在会话分支的 `goal-state` 条目，切换分支不会泄漏到其他会话。
- 续跑从 `AgentSettled` 边界触发，不会注入正在运行的回合。
- 显式停止工具：`goal_complete`、`goal_blocked`、`goal_wait`，都校验当前 goal id；普通助手文本不会完成目标。
- `/goal pause` 和触发限制会通过宿主 `Abort` 取消当前运行。
- 预算分为轮次、墙钟时间、累计 Token，以及自动续跑上限和重复无进展保护。
- 续跑、压缩后仍保留状态和已用计数。
- 目标模式会启动重复的付费模型回合并可能修改工作区，默认限制不是费用上限，请谨慎设置预算。

WorkrPi 中若会话加载了 `rpi-goal`，输入框上方会显示 Goal 栏，可暂停、继续、编辑或清除。

## rpi-todo

当前会话的待办清单，适合跟踪可执行任务，而不是项目长期待办或编排 DAG。

```json
{"action":"add","text":"修复登录测试并运行 cargo test"}
{"action":"list","includeDone":true}
{"action":"update","id":0,"status":"completed"}
{"action":"toggle","id":1}
{"action":"clear"}
```

- 任务 ID 从 0 开始且稳定，操作前先 `list` 获取准确 ID。
- 状态：`pending`、`in_progress`、`completed`。
- `clear` 会删除全部任务（含已完成）并把下一个 ID 重置为 0。
- 状态保存在会话分支的 `todo-state` 自定义条目中，fork 和分支切换各自恢复对应状态。
- 交互界面输入 `/todos` 可查看。

## rpi-optchat

会话级持久记忆：把当前分支的消息与工具活动记录为 `optchat-entry`，折叠成 128 KB 预算内的摘要视图，供模型和用户回忆。

### 工具

| 工具 | 用途 |
| --- | --- |
| `zoom` | `id` + 可选 `n`、`offset`、`limit`。`n=1` 打开原消息（按 25000 字符分页）；`n` 为 2 的幂打开从 `id` 开始的 `n` 条消息摘要块 |
| `search` | `text` + 可选 `before`，按内容不区分大小写查找，由新到旧每页 20 条 |

### 命令

```text
/optchat                 状态：消息数、视图行数、字节数、类型统计
/optchat view [lines]    查看摘要视图（默认最新 40 行；all 最多 30000 字节）
/optchat zoom <id> [n]   打开消息或摘要块
/optchat search <text>   搜索记录的消息
/optchat note <text>     追加一条持久备注
/optchat import <file> [--format claude|chatgpt|jsonl|text]
/optchat profile [name]  查看或切换跨会话配置
/optchat compact on|off  是否允许模型重写摘要行
```

记忆随会话分支保存：fork 跟随新分支，恢复会话后重新加载；不会在后台运行工作器，也不会在未开启压缩时调用模型。

## rpi-btw

用 `/btw` 发起只读旁问，不打断主任务，也不把问答写进主对话记录。

```text
/btw
/btw 当前设计对会话生命周期做了什么假设？
/btw status
/btw hide
/btw show
/btw cancel
/btw new 另一个问题
/btw clear
```

- 侧聊使用提交时的模型、Provider 绑定和思考设置；新线程最多带入 64 KiB 的主对话已提交文本。
- 侧聊请求没有工具，历史只保存在内存中。
- 宽终端全屏时侧栏在右侧显示；窄终端或 regular 模式占满视图。
- 每个问题 1–20,000 UTF-8 字节；超时默认 120 秒；单回答最多 256 KiB / 8192 个文本增量；队列最多 8 个问题、保留 16 轮已完成轮次。
- 需要支持 SideQuestion 协议（rpi 0.6.0+）的宿主。

## rpi-ask-user

需要用户明确决策时使用的交互式提问工具。

```json
{
  "question": "选择部署目标？",
  "options": ["staging", "production"],
  "header": "部署"
}
```

- 支持单个问题或 `questions[]`（1–3 个顺序问题）。
- `type` 为 `question`（默认）或 `confirm`。
- 问题文字（去除首尾空白）1–500 字符；选项最多 5 个，多选时最多 6 个。
- `allowMultiple` 默认 `false`；`allowFreeform` 默认 `true`；选项对象使用 `title` 和可选 `description`。
- `timeout` 为每个问题的正整数秒数；**开放式问题不要设置 `timeout`**，否则可能在没有回答时超时失败。确需限制的短选择至少给 300 秒。
- 需要交互式 UI；无 UI 的宿主会返回明确错误。提交的回答会显示为只读问答卡片。

## rpi-permissions

存储和检查工具调用权限规则。

```json
{"action":"check","tool":"Bash","value":"git push origin main","cwd":"/project"}
{"action":"grant","rule":"Bash(git push *)","effect":"deny","cwd":"/project"}
{"action":"revoke","rule":"Bash(git push *)","cwd":"/project"}
{"action":"list"}
```

- 规则格式为 `Tool(pattern)`，只有 `*` 是通配符。
- 读取 `<cwd>/.pi/permissions.json`，否则 `$RPI_AGENT_DIR/permissions.json`，再否则 `~/.pi/agent/permissions.json`。
- `grant` / `revoke` 始终写入项目文件；项目文件不存在时以全局规则为基础写出本地策略，不修改全局文件。
- `deny` 优先；如果某个工具存在 allow 列表，未匹配的调用会被拒绝。
- 工具只提供策略决策，宿主需接入 `before_tool_call` 钩子执行；不要用该工具绕过已拒绝的操作。

## rpi-permission-gate

在 `bash`、`write`、`edit` 执行前通过宿主 UI 请求确认，拒绝时阻止调用。

```sh
rpi --permission-gate          # 或设置 RPI_PERMISSION_GATE=1
rpi --permission-gate --bypass # 仅本次跳过
```

- 默认关闭，避免无法回答 UI 的无头客户端挂起。
- 没有 UI、对话框失败或超时都会按拒绝处理（fail closed）。
- `rpi-acp` 默认为子会话启用；`--bypass` 优先于 `--permission-gate` 和环境变量。
- 只拦截这三类工具；暂不支持"记住选择"或项目级允许列表。

## rpi-subagents

由宿主管理的子 Agent。`delegate_task` 在当前宿主内创建独立的内存子会话，而不是启动子进程或 Git worktree。

```json
{
  "task": "审查 packages/rpi-subagents/README.md 并与 src/lib.rs 对照。只读，不修改文件。报告不一致处、路径和修改建议；验收：每个暴露的参数都已检查。",
  "role": "reviewer",
  "maxTurns": 8,
  "timeoutSeconds": 300
}
```

- 子会话继承父会话当前有效的模型/Provider 绑定、思考等级、提示词与资源、工具、工作目录和审批钩子。
- 子任务不复制父对话历史，必须自包含：目标、上下文、路径、允许范围、验收检查和预期报告。
- `role` 只是标签，不选择预定义 Agent 或权限。
- 子 Agent 不能继续委派；`task` 默认最多 20,000 UTF-8 字节（`RPI_SUBAGENT_MAX_TASK_BYTES` 可调）。
- `maxTurns` 默认 8（0–32，0 表示不限但需要宿主支持）；`timeoutSeconds` 默认 300（10–1800）。
- 进度回调携带累计文本快照；最终报告包含 `kind: "rpi-delegation"`。收到 `turnLimited` 时要核对结果是否完整。
- 子会话与父会话共享工作区，不是文件系统沙箱；并行任务必须分配互不重叠的写入范围。

## rpi-orchestrator

提供面向子进程的委派和会话级任务图。工具：`subagent`、`plan`、`dispatch`。

- `subagent`：启动一个 `rpi -p` 子进程，返回有界输出。参数 `task`（必填，默认最多 20,000 字节）、`role`、`provider`、`model`、`maxTurns`（默认 8，1–32）、`timeoutSeconds`（默认 300，10–1800）。不继承父对话；共享工作区；不是沙箱。
- `plan`：维护会话内 DAG。`set` 替换图、`update` 修改节点/依赖/重置、`show` 展示。节点字段：`id`、`task`、`deps`、`role`、`provider`、`model`、`maxTurns`、`timeoutSeconds`、`expectFile`、`verify`。
- `dispatch`：按当前就绪波次并发执行就绪节点；`expectFile` 验证文件存在，`verify` 运行聚焦的验收命令。只有这些检查通过才应标记完成。

注意：这是执行 DAG，不是 `plan_mode_start` / `plan_mode_complete` 的设计审批流程。先用规划模式确认方案，再用编排器调度已批准的工作。共享文件不做隔离，并行节点必须写入互不重叠的区域。

## rpi-workflow

创建、修订、检查和运行可复用的项目工作流。每个工作流按顺序调用普通 rpi 工具。

```json
{"action":"create","id":"follow-up","template":{"schemaVersion":1,"id":"todo/follow-up","version":1,"definition":{"description":"Add an item to Todo and mark it in progress.","steps":[{"id":"list","tool":"todo","arguments":{"action":"list"}},{"id":"add","tool":"todo","arguments":{"action":"add","text":{"$input":"/text"}}},{"id":"mark","tool":"todo","arguments":{"action":"update","id":{"$step":{"id":"list","pointer":"/nextId"}},"status":"in_progress"}}]}}}
{"action":"check","id":"follow-up","input":{"text":"Review the release notes"}}
{"action":"run","id":"follow-up","revision":1,"input":{"text":"Review the release notes"}}
{"action":"status","id":"follow-up"}
```

| 动作 | 作用 |
| --- | --- |
| `create` | 用 `definition` 或 `template` 创建，保存为修订 1 |
| `update` | 按 `expectedRevision` 乐观并发地保存新修订 |
| `list` / `get` | 列出工作流 / 读取指定修订 |
| `check` | 不执行步骤，检查输入、引用规则、参数大小和活动工具名 |
| `run` | 固定选定修订后执行，返回状态和最后一步的结构化输出 |
| `status` | 读取当前会话分支上该工作流的最新检查点 |

- 定义保存在 `.rpi/workflows/`；修订文件不可变，旧修订仍可 `get`/`check`/`run`。
- 参数可用 `{"$input":"/text"}` 引用工作流输入，或用 `{"$step":{"id":"list","pointer":"/nextId"}}` 引用先前步骤的输出（JSON Pointer）。
- 检查点保存在会话分支：每次派发前和宿主确认结果后写入。出现 `outcome_unconfirmed` 时，下一次运行需要用户对账后提供 `acknowledgeRunId`。
- 限制：最多 32 步；定义、输入、解析后的参数各 64 KiB；结构化结果合计 256 KiB；默认 30 秒，最大 120 秒。
- 需要宿主支持 ToolProgram v1 与过滤式会话条目写入。

## rpi-background-tasks

让长命令（开发服务器、监听进程、大型构建、完整测试）在工具调用返回后继续运行。

```json
{"command":"npm run dev","label":"dev server"}
{"action":"list"}
{"action":"tail","jobId":0,"lines":40}
{"action":"kill","jobId":0}
```

- `background` 立即返回任务 ID 和 pid；`jobs` 提供 `list`、`tail`、`kill`。
- 任务 ID 在宿主进程内单调递增，从 0 开始，但不保证连续。
- 任务归启动它的会话所有；fork 或克隆的会话不能看到或停止原任务。
- 宿主必须提供会话 ID，否则调用直接失败。终端中可用 `/jobs` 打开任务检查器。

## Source-only 扩展

### rpi-intercom

在独立 Git worktree 中编辑、检查、合并多个工作者的改动，恢复工作者，并与 Mess 同伴连接。不在发布目录中，需要从源码构建。

### rpi-host

用于显式配置的共享 Host：提供 `host` 工具执行查询、提交/回执与受保护的生命周期控制。不提供子进程回退，需要从源码构建。

## 相关阅读

- [远程模式](/rpi/remote)：`rpi-server` 与 `--server` / `--connect`
- [Agent Packages](/packages/)：`rpi-devflow` 把规划、委派和验收组合成完整开发工作流
- [扩展目录](/extensions/catalog)
