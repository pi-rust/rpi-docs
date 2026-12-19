# 资源管理

rpi 中的资源包括扩展（Extension）、Agent Package、技能（Skill）、提示词模板和主题。这一页说明如何安装、导入、更新和移除它们。

## 资源位置

| 范围 | 根目录 | 内容 |
| --- | --- | --- |
| 项目 | `<项目>/.rpi/` | `extensions/`、`packages/NAME/`、`skills/NAME`、`prompts/`、`themes/`、`packages.json` |
| 全局 | `~/.rpi/agent/`（或 `RPI_CODING_AGENT_DIR`） | 同项目级结构 |

- 项目资源和全局资源同名时，项目优先。
- `rpi import` 和 `rpi install` 产生的快照是**不可变的复制副本**。
- 资源修改只影响之后的启动；不会改动正在运行的会话或已选定的资源。
- 每个作用域有一个 `.resource-lease` 操作系统咨询锁：宿主持有共享读租约，修改操作持有独占锁。如果本机宿主（桌面或无头节点）已占用同一数据目录，请先退出该宿主，再执行安装或更新。

## 安装已发布的扩展

```sh
rpi install rpi-todo
rpi install rpi-todo --version 0.2.0
rpi install rpi-todo --force          # 同版本重装或降级
rpi install rpi-websearch             # 安装后可联网搜索
rpi install rpi-mcp-adapter           # 连接 MCP 服务器
```

`rpi install NAME` 同时识别已发布的 Agent Package 与 Rust 扩展：

- 两边都有匹配发布时，用 `--kind extension` 或 `--kind package` 指定。
- `--build`、`--path`、`--github`、`--cdn`、`--force` 会直接选择 Rust 扩展安装流程。
- 目标版本已安装时会提示并跳过；同版本重装或降级需要 `--force`。

### 预编译安装流程

1. 从 crates.io 选择最新未撤回的稳定版本。
2. 通过包的 `repository` 元数据找到 GitHub 仓库。
3. 读取 `<包名>-v<版本>` Release 中的 `rpi-extension.json`。
4. 按当前目标三元组匹配预编译文件，并校验：
   - 压缩包大小与 SHA-256
   - 解压后库文件 SHA-256
   - 平台架构
   - 声明的 SDK ABI
5. 写入全局扩展目录并记录版本、仓库、目标平台、源码提交、SDK ABI 和校验值。

创建 Release 时必须先上传所声明平台的压缩包，最后上传 manifest。manifest 缺失、平台缺失或校验失败会直接安装失败，不会自动编译或选择其他版本。

安装后的动态库位于 `~/.rpi/agent/extensions`（或 `RPI_CODING_AGENT_DIR` 指定的目录），下次启动 rpi 时加载。

### 指定仓库与版本

```sh
rpi install my-extension --github owner/repo --version 1.2.3
rpi install my-extension --github https://github.com/owner/repo
```

显式仓库不依赖 crates.io；省略版本时，只在该仓库的 `<包名>-v<版本>` 标签中选择最新稳定版本，不会使用仓库的全局 latest Release。后续 `--force` 重装和更新会保留来源。

扩展目录仓库已迁到 `pi-rust/rpi-extension`（原 `pi-rust/rpi-package`）。旧来源的安装仍可升级，版本发现会跟随迁移并改写来源；旧版本及其 CDN 前缀继续可用。

### 运行时附属文件

部分扩展随库文件附带运行时文件，例如 Node 工作进程 `runtime/main.mjs`：

- 压缩包根目录的 `runtime-assets.json` 列出每个文件的路径、大小和 SHA-256。
- 安装器先在内存中校验全部内容，再与库文件一起事务写入。
- 路径必须为相对 ASCII 普通路径，不得含 `..`、隐藏组件、`node_modules`、原生库后缀或 Windows 设备名。
- 单文件 ≤ 128 MiB，展开总量 ≤ 256 MiB，压缩包条目 ≤ 128。
- 升级会替换这些文件；卸载会清理因此变空的目录。
- 发布带附属文件的扩展前，请先升级 rpi：旧版 rpi 只会安装库文件而不会拒绝。

### 源码构建安装

```sh
rpi install rpi-todo --build
rpi install rpi-todo --build --version 0.2.0 --force
rpi install my-extension --path ../my-rpi-extension --force
```

本地开发修改了代码但未提升版本时，用 `--force` 重装。

## 开发扩展

在扩展项目目录中：

```sh
rpi dev
rpi dev --package my-extension    # 多扩展 workspace
rpi dev-local                     # 隔离模式：不加载全局扩展，只调试当前扩展
```

`rpi dev` 会自动识别 Cargo `cdylib`、首次编译，并从 `.rpi/extensions/.dev` 加载版本化产物。源码变化会触发重新编译和热重载；手工 `/reload` 也会先重新编译。编译失败会保留当前已加载的版本。

### 项目本地扩展包

把扩展固定到某个项目（位于 `.rpi/packages/<name>/`）：

```sh
rpi package link --path ../my-extension --package my-extension
rpi package list
rpi package unlink my-extension
```

项目包是受信任的本机 Rust 动态库，不是 npm / Node 的 Pi package。全局安装仍使用 `rpi install`。完整模板见[扩展编写指南](/extensions/authoring)。

## 更新与卸载扩展

```sh
rpi extension update              # 更新全部符合条件的扩展
rpi extension update rpi-todo
rpi extension update --cdn https://cdn.example/   # 通过 HTTPS CDN 下载归档，失败回退 GitHub
rpi uninstall rpi-todo
```

- `rpi extension update` 覆盖项目链接扩展和全局 registry / prebuilt 扩展。
- `--cdn` 只影响预编译归档，manifest 仍从 GitHub 获取；不影响项目链接或 Cargo 构建扩展。
- 更新保留原来的 Cargo 构建后端或显式 GitHub 来源；通过 `--path` 安装的全局开发扩展不参与自动更新。
- 旧命令 `rpi package update [name]` 仍兼容，但推荐使用 `rpi extension update`。

## 安装技能

### 从官方技能库安装

```sh
rpi install rust-borrow-triage --kind skill
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
rpi skill install rust-borrow-triage
rpi skills install rust-borrow-triage
```

- `rpi skill` / `rpi skills` 命令安装的也是已发布技能，来源为 [pi-rust/rpi-skills](https://github.com/pi-rust/rpi-skills)。
- 默认安装到全局作用域；`--scope project` 安装到项目。
- `--version` 选择技能库发布版本。
- 安装器读取发布中的 `index.json`，按发行清单校验对应领域压缩包，再把请求的技能安装为独立快照。

### 导入本地技能

```sh
rpi import skill NAME --path ./my-skill --scope project
rpi import skill NAME --path ./my-skill --scope global
```

`--path` 指向包含 `SKILL.md` 的目录。`rpi skills install` 也接受 `--path`。

## 安装 Agent Package

```sh
rpi install NAME --kind package
rpi install NAME --kind package --version 0.1.0
rpi install NAME --manifest https://example.com/release.json
rpi package install NAME
```

管理已发布的 Package 快照：

```sh
rpi package update NAME --scope global
rpi package inspect NAME --scope global
rpi package uninstall NAME --scope global   # 等同于 package remove
rpi package list --scope global
```

- 安装器解析发布、校验并解压归档，验证包内 agent manifest 后再发布为全局快照。
- 更新已发布安装时会先检查现有安装。
- 从自定义发布 URL 更新时需要再次提供 `--manifest`。
- 关于 `rpi-devflow`、`rpi-help` 等具体包，见 [Agent Packages](/packages/)。

## 本地导入与快照

`rpi import` 可离线导入本地技能目录、编译好的扩展和解压后的 Agent Package，不会影响运行中的会话：

```sh
rpi import skill NAME --path PATH --scope project
rpi import extension NAME --path PATH --scope global
rpi import package NAME --path PATH --scope project
```

三种资源都支持带范围的管理命令：

```sh
rpi package list --scope project|global
rpi package inspect NAME --scope project|global
rpi package update NAME --path PATH --scope project|global [--version TEXT]
rpi package reinstall NAME --path PATH --scope project|global [--version TEXT]
rpi package remove NAME --scope project|global
rpi package uninstall NAME --scope project|global
rpi package recover --scope project|global
```

把 `rpi package` 换成 `rpi skill` / `rpi skills` 或 `rpi extension` 即可管理对应种类的快照。`rpi resource list --scope project|global` 仍提供所有种类的单次目录。

要点：

- 名称须为可移植的 ASCII 标识符；本地版本号是可选的标签。
- `inspect` 只读，不运行 Cargo，也不打开原生库。
- 未受管的原生文件会被报告，但不会被接管、覆盖或删除。
- 移除前会校验记录的文件清单。
- 每个作用域或请求上限：128 个受管资源、256 KiB 元数据/结果、2048 条文件清单、深度 32、单文件 64 MiB、总观测 256 MiB。
- 相同来源、版本与清单的安装是幂等的；更改已安装资源需使用 `update` 或 `reinstall`。
- 失败会回滚并保留回滚日志；崩溃后新宿主会拒绝启动，直到运行 `rpi package recover` 完成回滚。

## 会话资源选择

CLI 会在启动时加载项目 `.rpi` 与全局资源，可以使用参数收窄范围：

```sh
rpi --package-only             # 只加载当前项目资源
rpi --no-extensions            # 禁用扩展
rpi --no-skills                # 跳过技能
rpi --no-prompt-templates      # 跳过提示词模板
rpi --extensions-dir ./target/debug
rpi --tools read,bash,edit,write,docs
```

### 精确资源模式

`--resource-config` 支持调用方显式指定主 Package、指令文件和工具集合。示例：

```json
{
  "version": 1,
  "main_package": {
    "name": "demo",
    "scope": "global",
    "instructions": ["prompts/agent-instructions.md"]
  },
  "tools": { "mode": "only", "names": ["read", "echo"] }
}
```

`main_package.scope` 可选 `global` 或 `project`；省略时按项目处理且不回退全局。指令文件和工具名必须真实存在，缺失会直接启动失败。安装资源本身不会自动选择或应用这套配置。

## 排错

| 现象 | 检查 |
| --- | --- |
| 扩展未加载 | 是否为目标平台 `cdylib`；SDK ABI 是否兼容；启动时是否有完整错误信息 |
| `rpi install` 找不到包 | 是否同时存在 Package 与扩展；用 `--kind` 指定；自定义仓库用 `--github` |
| 升级未生效 | 旧版本落后导致没有附属文件支持；先升级 rpi；`--extension update` 后重启 |
| 安装被占用锁阻止 | 退出正在使用同一数据目录的 WorkrPi / 无头节点，或换一个作用域 |
| 事务未完成 | 运行 `rpi package recover --scope project|global` |
| 项目中看不到资源 | 检查资源是否被同名项目资源覆盖；用 `--debug-system-prompt` 查看加载情况 |
