# `rpi-run-stats` — 运行时统计面板

`rpi-run-stats` 在终端内置的 Token / 缓存 / 上下文页脚下方增加一行实时监控，展示轮次、LLM 请求、工具执行、输出速度、首 Token 时间、请求耗时、滚动 TPM、错误数与累计费用。面板启动时默认隐藏，使用 `/stats on` 或 F8 开启。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-run-stats`（运行时统计面板） |
| 分类 | 终端、界面与服务入口 |
| 官方目录版本 | `0.1.10` |
| crates.io 最新版本 | `0.1.10` |
| 源码 | [packages/rpi-run-stats](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-run-stats/README.md) · [crates.io](https://crates.io/crates/rpi-run-stats) |
| 安装（推荐） | `rpi install rpi-run-stats` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-run-stats --github pi-rust/rpi-extension --version 0.1.10` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-unknown-linux-musl`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 243 |
| crates.io 近 90 天下载 | 243 |
| GitHub Release 平台归档下载 | 37（`rpi-run-stats-v0.1.10`，6 个平台归档；清单 `rpi-extension.json` 下载 68） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 主要能力与显示指标

| 指标 | 显示符号 | 含义 |
| --- | --- | --- |
| 轮次（Runs） | `↻` | 当前会话的 Agent 运行次数 |
| LLM 请求 | `◇` | Provider 请求次数 |
| 工具执行 | `⌘` | 实际开始的工具执行次数（包含失败或中止的调用） |
| 输出速度 | `t/s` | 最近一次响应输出 Token ÷ 总请求时间（含 TTFT） |
| 首 Token 时间 | `◴` | 从请求发出到首个非空文本、思考或工具调用增量 |
| 响应耗时 | `◷` | 最近一次请求的总耗时 |
| 滚动 TPM | `/m` | 最近 60 秒内完成请求的 `usage.totalTokens` 之和（缺失时由输入、输出、缓存读写 Token 相加） |
| 错误 / 中止 | `!` | 仅非零时显示，计入计数分组 |
| 累计费用 | `$` | 当前会话累计模型费用（来自 `usage.cost.total`，无定价时隐藏） |

示例行：

```text
↻ 1 ◇ 3 ⌘ 2 │ 39t/s ◴ 2.4s ◷ 16.2s │ 319k/m
```

- 仅两个分组边界有分隔线，字段之间没有固定宽度填充；窄终端会截断行而不换行，聊天与编辑区保持完整宽度。
- TTFT 在首次 Token 前显示已等待秒数并每秒刷新；10 秒转为警告色，30 秒转为错误色，同时出现 `…10s` 等待提示。长流式响应不会触发等待警告。
- 流式期间每秒刷新，完成请求或切换模式时立即更新；隐藏面板期间仍持续统计并维护 60 秒 Token 窗口。
- 开始新会话会重置计数与耗时，但保留当前可见性设置。

## 命令与快捷键

| 命令 / 按键 | 作用 |
| --- | --- |
| `/stats on` | 显示监控面板 |
| `/stats off` | 隐藏面板，但继续统计 |
| `/stats` 或 `/stats toggle` | 切换面板可见性 |
| `F8` | 切换监控显示，不会提交命令或修改草稿；长按不会重复切换；带修饰键的 F8 不被占用 |

macOS 键盘可能需要按 `Fn+F8`；`/stats on` 不受功能键设置影响。旧式 `/stats position <位置>` 命令会说明新的固定位置，可见性偏好仅作用于当前进程。

## 费用显示与自定义模型定价

USD 累计值来自每个响应的 `usage.cost.total`，宿主根据 Token 用量与模型费率（输入、输出、缓存读写及阶梯定价）计算。若使用自定义模型，可在 `~/.rpi/agent/models.json`（或 `$RPI_CODING_AGENT_DIR/models.json`）的模型条目中添加 `cost`：

```json
{
  "id": "your-model-id",
  "cost": {
    "input": 2,
    "output": 8,
    "cacheRead": 0.2,
    "cacheWrite": 2.5
  }
}
```

示例费率为**美元 / 百万 Token**。显式零费率显示 `$0.000`；模型缺少定价时隐藏整个 USD 字段，切换到有定价模型时恢复显示累计费用。修改配置后重启 rpi。

## 兼容性与实现说明

- 依赖宿主提供 `UiComponent` action 22（文本组件接口）。旧宿主不显示面板；无头模式下仍收集数据但不显示。
- 计数从加载扩展开始，新会话时重置，不会回放历史。
- 颜色使用可选的 `highlights` 文本更新字段；不支持高亮的宿主回退为纯文本紧凑行。
- 面板位置只注册一次，后续更新只发送文本；F8 通过显示/隐藏保持注册，宿主卸载时清理组件。
- 本地构建：`cargo build --release -p rpi-run-stats`，将对应平台的 cdylib 安装到 `~/.rpi/agent/extensions` 后重启；测试用 `cargo test -p rpi-run-stats`。

## 相关链接

- [扩展指南：界面与服务](/extensions/guides/frontends#rpi-run-stats)
- [rpi 配置与模型定价](/rpi/configuration)
- [rpi-tui 终端前端](/extensions/packages/rpi-tui)
- [rpi-run-stats README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-run-stats/README.md)
- [rpi-run-stats 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats)
- [crates.io: rpi-run-stats](https://crates.io/crates/rpi-run-stats)
- [GitHub Release: rpi-run-stats-v0.1.10](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-run-stats-v0.1.10)
- [扩展目录](/extensions/catalog)

