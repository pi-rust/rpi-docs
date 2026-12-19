# `rpi-permissions` — 工具权限策略存储

`rpi-permissions` 管理兼容 Pi 的工具权限规则：把 `Tool(pattern)` 规则保存在项目 `.pi/permissions.json` 或全局 `~/.pi/agent/permissions.json`，并通过 `permissions` 工具执行 `list`、`check`、`grant`、`revoke`。策略决策由宿主 `before_tool_call` 钩子执行。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-permissions`（工具权限策略存储） |
| 分类 | 任务、规划与协作 |
| 官方目录版本 | `0.1.13` |
| crates.io 最新版本 | `0.1.13` |
| 源码 | [packages/rpi-permissions](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permissions/README.md) · [crates.io](https://crates.io/crates/rpi-permissions) |
| 安装（推荐） | `rpi install rpi-permissions` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-permissions --github pi-rust/rpi-extension --version 0.1.13` |
| 官方构建平台 | 6 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin`、`x86_64-unknown-linux-musl` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 270 |
| crates.io 近 90 天下载 | 242 |
| GitHub Release 平台归档下载 | 22（`rpi-permissions-v0.1.13`，6 个平台归档；清单 `rpi-extension.json` 下载 42） |
| Release 发布时间 | 2026-12-04 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 工具动作与参数

| 参数 | 说明 |
| --- | --- |
| `action` | 必填：`list`、`check`、`grant`、`revoke`（解析器旧的省略默认是 `list`，但注册 Schema 要求显式提供） |
| `tool` | `check` 用：原生工具名，如 `Bash`、`Read`；不区分大小写，默认 `*`；其他动作忽略 |
| `value` | `check` 必填（除非提供 `capability`）：字面命令/路径，不执行 |
| `rule` | `grant`/`revoke` 必填（除非 `capability`）：去除首尾空白后 1–200 UTF-8 字节；`Tool(pattern)` 匹配该工具，裸 pattern 匹配任意工具；只有 `*` 是通配符 |
| `effect` | `allow`（默认）或 `deny`；`grant` 会先把它从两个列表中的精确同文本移除，再添加到目标列表；`grant` 配 `effect=deny` 是添加 deny 规则而不是撤销；`revoke` 从两个列表精确删除该规则 |
| `cwd` | 项目目录；省略/空/相对值使用宿主会话工作目录，再回退到进程目录 |
| `capability` | 旧回退字段：check 时替代 `value`，变更时替代 `rule`；主字段存在时优先（即使无效） |

示例（仅在用户明确授权后修改策略）：

```json
{"action":"check","tool":"Bash","value":"git push origin main","cwd":"/project"}
{"action":"grant","rule":"Bash(git push *)","effect":"deny","cwd":"/project"}
{"action":"revoke","rule":"Bash(git push *)","cwd":"/project"}
{"action":"list"}
```

## 规则读取与判定语义

- 读取 `<cwd>/.pi/permissions.json`；不存在时读取 `$RPI_AGENT_DIR/permissions.json`（若设置），否则 `~/.pi/agent/permissions.json`（按 `USERPROFILE`、`HOME`）。文件缺失视为空规则。
- `grant` 与 `revoke` **始终写入项目文件**并创建所需父目录；若项目文件不存在，变更以全局回退规则为基准，把结果策略写入项目文件，不修改全局文件。
- `check` **先评估 deny 规则**；如果没有该工具的 allow 列表，未明确规则时允许；存在 allow 列表时未匹配的调用被拒绝。
- `check` 与 `list` 不修改策略；`revoke` 是精确文本删除，不是按通配符批量删除。
- 变更响应里的旧字段 `allowed` 只表示 `action == "grant"`，**不是策略判定**（例如新添加 deny 规则时也为 true）；判断是否允许请使用 `check`。
- 工具只提供策略决策，宿主必须把 `before_tool_call` 钩子接入该决策，在执行目标工具前拦截。
- **安全**：不要用该工具自我授权、删除拒绝规则或绕过被拒绝的操作；策略变更需要用户明确授权。

## 相关链接

- [任务、规划与协作指南](/extensions/guides/agent-workflow#rpi-permissions)
- [rpi-permission-gate（交互确认门）](/extensions/packages/rpi-permission-gate)
- [rpi-permissions README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-permissions/README.md)
- [rpi-permissions 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-permissions)
- [crates.io: rpi-permissions](https://crates.io/crates/rpi-permissions)
- [GitHub Release: rpi-permissions-v0.1.13](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-permissions-v0.1.13)
- [扩展目录](/extensions/catalog)

