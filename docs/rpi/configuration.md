---
title: "rpi 模型、凭据与项目配置"
description: "查找 rpi 配置文件，设置 API 密钥、模型供应商和自定义网关，了解项目设置、全局设置与环境变量的优先级。"
---

# 配置与模型

## 配置文件位置

rpi 的默认配置目录是 `~/.rpi/agent/`（Windows 为 `%USERPROFILE%\.rpi\agent\`）。设置 `RPI_CODING_AGENT_DIR` 可以改为其他绝对路径。

| 文件 | 作用 |
| --- | --- |
| `models.json` | 自定义 Provider、模型、价格与兼容参数 |
| `auth.json` | `rpi auth login` 写入的凭据记录 |
| `settings.json` | 全局设置：工具、压缩、主题、会话目录、快捷键等 |
| `SYSTEM.md`、`APPEND_SYSTEM.md` | 系统提示词与追加提示词 |
| `skills/`、`prompts/`、`themes/`、`extensions/` | 全局资源目录 |
| `packages.json` 及 `packages/NAME/` | 已安装的 Agent Package 与资源快照 |

项目级配置位于 `<项目>/.rpi/`：`settings.json`、`SYSTEM.md`、`APPEND_SYSTEM.md`、`skills/`、`prompts/`、`themes/`、`extensions/`、`sessions/` 和 `packages/`。同名资源项目优先于全局。

## 模型和凭据

### 凭据优先级

同时存在多个来源时：

1. `--api-key`
2. `~/.rpi/agent/auth.json`（`rpi auth login` 写入）
3. `models.json` 中对应 Provider 的 `apiKey`
4. 环境变量

常用环境变量：

| 供应商 | 变量 |
| --- | --- |
| Anthropic | `ANTHROPIC_API_KEY` 或 `ANTHROPIC_AUTH_TOKEN` |
| OpenAI-compatible | `OPENAI_API_KEY` |
| Anthropic 兼容网关 | `ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` |

`rpi auth check` 只检查配置，不会发起网络请求：

```sh
rpi auth check
rpi auth check --provider gateway --json
rpi auth login
rpi auth logout
```

### 自定义 Provider

在 `models.json` 中定义 Provider：

```jsonc
{
  "providers": {
    "gateway": {
      "api": "anthropic-messages",
      "baseUrl": "https://gateway.example.com",
      "apiKey": "sk-gateway-secret",
      "models": [
        { "id": "custom-claude", "name": "Custom Claude" }
      ]
    },
    "openai-gateway": {
      "api": "openai-completions",
      "baseUrl": "https://api.example.com/v1",
      "apiKey": "$OPENAI_GATEWAY_KEY",
      "models": [
        { "id": "custom-model", "name": "Custom Model" }
      ]
    }
  }
}
```

- `api` 指定协议，例如 `anthropic-messages`、`openai-completions`（以及 `openai-responses`）。
- `apiKey` 可以使用字面量或 `$ENV` 形式。
- 模型条目可以配置名称、推理能力、输入类型、上下文窗口、最大输出和价格。
- 修改 `models.json` 后需要重启 rpi。

### 模型价格与阶梯定价

`cost` 单位为**美元 / 百万 token**：

```json
{
  "id": "custom-model",
  "cost": {
    "input": 2,
    "output": 8,
    "cacheRead": 0.2,
    "cacheWrite": 2.5
  }
}
```

`cost.tiers` 可定义阶梯价格，每项包含同样四个价格字段和 `inputTokensAbove` 阈值；当输入与缓存 token 总数超过阈值时，使用已超过的最高阈值对应的价格。未配置 `cost` 的自定义模型按零单价计算。

### 选择模型

```sh
rpi --model gateway/custom-claude -p "hello"
rpi --model openai-gateway/custom-model -p "hello"
rpi --provider gateway --model custom-claude -p "hello"
rpi --list-models
```

不传 `--model` 时，rpi 优先选择已经认证的模型：存在标准 Anthropic 凭据时使用内置默认模型；只有自定义 gateway 已认证时，选择该 gateway 的第一个可用模型。

思考等级通过 `--thinking <level>` 或在 TUI 中切换；支持标准档位（`off` 到 `max`）和模型声明的原生档位。

### openai-completions 兼容参数

在模型条目的 `compat` 对象中设置：

```json
{
  "id": "custom-model",
  "compat": {
    "thinkingFormat": "deepseek",
    "requiresReasoningContent": true,
    "supportsReasoningEffort": false,
    "requiresThinkingAsText": false
  }
}
```

| 字段 | 作用 |
| --- | --- |
| `thinkingFormat` | `"openai"`（默认）或 `"deepseek"`（额外发送 `thinking: {"type":"enabled"|"disabled"}`） |
| `requiresReasoningContent` | 把助手思考回放到 `reasoning_content`（包括空字符串）。别名 `requiresReasoningContentOnAssistantMessages` 仍可用，rpi 拼写优先 |
| `supportsReasoningEffort` | 设为 `false` 时不发送 `reasoning_effort` |
| `requiresThinkingAsText` | 把思考放进普通文本内容 |

未知字段或无效值会产生警告；无效的 `compat` 对象会被忽略。

## 设置文件 `settings.json`

`settings.json` 可以使用标准 JSON。常用字段：

| 字段 | 说明 |
| --- | --- |
| `defaultTools` / `default_tools` | 未指定 `--tools` 时默认启用的工具列表 |
| `compaction` | 上下文压缩配置，见下文 |
| `streamIdleTimeout` | 流式响应字节之间的最大等待秒数，默认 300，0 禁用 |
| `sessionDir` | 会话目录，优先于环境变量 |
| `skillDirs`、`promptDirs`、`extensionDirs` | 追加资源目录（相对路径相对于项目根或 agent 目录） |
| `theme` | 默认主题名或主题文件路径 |
| `keybindings` | 自定义快捷键，例如 `"tui.altScreen.bottom": "ctrl+end"` |
| `quietStartup` | 设为 `true` 隐藏启动资源清单 |
| `collapseChangelog` | 设为 `true` 显示简短更新提示 |
| `enableSkillCommands` | 设为 `false` 隐藏 `/skill:` 补全 |
| `lastRpiChangelogVersion` | 已读更新日志版本，由 rpi 维护 |

### 上下文压缩

上下文压缩由 `rpi-harness` 管理：较早消息生成摘要，最近消息保留原文，原始历史仍保存在会话树中。

```json
{
  "compaction": {
    "enabled": true,
    "reserveTokens": 16384,
    "keepRecentTokens": 20000,
    "modelOverrides": {
      "anthropic/claude-opus-4-6": {
        "reserveTokens": 40000,
        "keepRecentTokens": 60000
      },
      "openai/gpt-5-mini": {
        "reserveTokens": 8000
      }
    }
  }
}
```

| 配置 | 默认值 | 用途 |
| --- | --- | --- |
| `enabled` | `true` | 是否启用自动阈值检查 |
| `reserveTokens` | `16384` | 距离上下文窗口上限提前触发的预留量（至少为 2） |
| `keepRecentTokens` | `20000` | 切分时保留最近消息的近似预算（可为 0） |

- 触发条件：`context_tokens > context_window - reserve_tokens`（达到等号不触发）。
- `modelOverrides` 的键精确匹配 `provider/modelId`，省略或无效字段沿用基础值。
- 自动压缩在 run 开始前和工具结果返回后检查；手动压缩可通过界面或 `compact_core` 触发，允许额外摘要指令。
- 摘要生成使用当前模型和单独的系统提示词，不提供工具。摘要包含目标、约束、进度、关键决策、下一步、关键上下文和已读/已修改文件列表。
- 压缩后的上下文 = 最新摘要 + 保留尾部原文 + 压缩后新增消息。
- 摘要失败时：运行前失败会结束 run；运行中失败则保持原上下文继续。
- 模型窗口为 0 时不做自动检查。

## 提示词与上下文文件

- 系统提示词文件：`SYSTEM.md`、`APPEND_SYSTEM.md`（项目优先于全局）。
- 项目上下文文件：`AGENTS.md`、`CLAUDE.md`。
- 可用 `--system-prompt <文本或文件>` 替换默认系统提示词，用 `--append-system-prompt <文本>` 追加（可重复）。
- `--debug-system-prompt` 把解析后的系统提示词各段打印到 stderr，用于确认实际加载了什么。
- `--no-context-files`、`--no-skills`、`--no-prompt-templates` 可分别跳过对应发现流程。

## 网络、超时与重试

```sh
rpi --timeout 600 --stream-idle-timeout 300 -p "复现问题"
```

- `--timeout` 限制整个 LLM 请求（含流式响应），默认 600 秒。
- `--stream-idle-timeout` 限制响应开始后两次响应体字节之间的沉默时间，默认 300 秒。任意非空数据块（包括 SSE keepalive 和部分帧）都会重置计时器；设为 0 禁用。
- 流停顿会产生可重试错误，由重试策略决定是否重试；健康的流可以长于空闲超时，但不会超过总截止时间。
- HTTP 错误响应最多保留 16 KiB 正文用于诊断；正文卡住时会报告原始状态和已收到的文本。
- `httpIdleTimeout` 只影响空闲连接池，不影响正在进行的响应。

### 模型请求重试策略 {#retry}

在 `settings.json` 的 `retry` 对象中配置。以下为 [v1.4.0 的 Harness 默认值](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/types.rs)，只需覆盖要更改的字段。

```json
{
  "retry": {
    "enabled": true,
    "maxRetries": 10,
    "baseDelayMs": 2000,
    "maxAgentDelayMs": 60000
  }
}
```

- `maxRetries` 不计首次尝试。启用重试且每次错误均满足条件时，一次普通运行最多尝试 11 次。`enabled: false` 或 `maxRetries: 0` 关闭这一层重试。
- 第 `n` 次重试前的等待时间为 `min(baseDelayMs × 2^(n-1), maxAgentDelayMs)`。默认依次等待 2、4、8、16、32、60 秒，之后每次最多 60 秒。上限只针对单次等待。取消或请求在回合边界停止时，下一次尝试可能不会发出。
- 只有助手消息以 `error` 结束且被判定为暂时性错误时才进入这条路径。流传输中断可能重试。额度耗尽、计费错误、令牌过期要求重新认证等需要先处理原因。由延期响应返回的助手工具调用继续执行时，宿主会避免重试这一批已处理的工具。
- `retry.provider` 是兼容字段，当前 rpi 不据此开启第二层供应商 SDK 重试。模型重试与[中断任务续跑](/rpi/lifecycle#recovery)各自计数。

[设置解析](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/settings.rs) · [错误分类](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/compaction/compaction.rs) · [退避与取消实现](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-harness/src/agent_harness.rs)

## 诊断与事件日志

```sh
RPI_AGENT_DIAGNOSTICS=1 RPI_FRAME_DIAGNOSTICS=1 \
  rpi -p "复现问题" 2>rpi-diagnostics.log
```

| 变量 | 作用 |
| --- | --- |
| `RPI_AGENT_DIAGNOSTICS` | 输出上下文、请求、工具和会话追加的延迟信息 |
| `RPI_FRAME_DIAGNOSTICS` | 输出持久帧批处理、flush barrier 和写入错误 |
| `RPI_EVENT_LOG=1` | 记录所有扩展事件处理器调用 |
| `RPI_EVENT_LOG_PATH` | 覆盖事件日志路径，默认 `~/.rpi/logs/events.jsonl` |
| `RPI_CODING_AGENT_DIR` | 指定 agent 配置目录 |
| `RPI_CODING_AGENT_SESSION_DIR` | 指定会话目录 |
| `RPI_POWERSHELL_PATH` | 指定 Windows 上的 PowerShell 可执行文件 |

诊断信息写入 stderr，不改变 JSONL 格式；变量未设置或为 `0` 时关闭。扩展事件日志可用 `rpi events tail` 查看。

## 配置排错顺序

1. 用 `rpi auth check` 确认凭据来源。
2. 用 `--provider` 和完整 `provider/model` 排除同名模型。
3. 自定义网关先检查 `baseUrl`、协议、模型 ID 和 `compat`。
4. 用 `--debug-system-prompt` 检查提示词、技能和资源是否按预期加载。
5. 需要看协议细节时再开启诊断变量，避免长期写入日志。
