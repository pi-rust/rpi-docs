---
description: "为 rpi 扩展、技能、Agent Package 或 WorkrPi 插件准备清单与发行包，执行预检、提交审核并确认是否已公开上架。"
---

# 如何收录

官网扩展目录（[rpi.bigfisharc.cn](https://rpi.bigfisharc.cn/)）收录四类资源：Rust 扩展（`extension`）、领域技能包（`skills`）、WorkrPi 桌面插件（`plugin`）和 Agent 集合包（`package`）。

你可以自己补齐仓库资料并完成安装验证，然后通过目录 MCP 或官网提交页提交审核。目录维护者审核通过后，条目会出现在官网与 `/api/packages` 中。

- 官网收录页：<https://rpi.bigfisharc.cn/submit.html>
- 目录 MCP：`https://rpi.bigfisharc.cn/api/agent/mcp`（Streamable HTTP，认证选 None）
- MCP 调用指南：<https://rpi.bigfisharc.cn/api/agent>
- 收录 Skill：<https://rpi.bigfisharc.cn/skills/rpi-catalog-submission.md>

## 让 Agent 帮你提交

在项目中把下面的提示词发给 Agent，也可以附上公开 GitHub 仓库地址：

```text
帮我把当前公开 GitHub 仓库提交到 rpi 目录。请按 https://rpi.bigfisharc.cn/api/agent 的说明，
使用 https://rpi.bigfisharc.cn/api/agent/mcp 查重并预检。如果我附了仓库地址，以该地址为准。
按收录 Skill 补齐资料、验证安装，并在已有授权范围内发布。把最终预检的全部条目给我确认，
再提交审核。请返回回执，查到目标版本已上架时附上目录链接。
```

也可以下载并交给编码 Agent 对应 Skill：

| 资源类型 | Skill |
| --- | --- |
| 收录通用流程 | [rpi-catalog-submission.md](https://rpi.bigfisharc.cn/skills/rpi-catalog-submission.md) |
| Rust 扩展 | [rpi-extension-packaging.md](https://rpi.bigfisharc.cn/skills/rpi-extension-packaging.md) |
| Agent 集合包 | [rpi-package-packaging.md](https://rpi.bigfisharc.cn/skills/rpi-package-packaging.md) |

### MCP 提交流程

1. **识别与查重**：确定 `kind`（`extension` / `skills` / `plugin` / `package`），调用 `catalog_status(repository)` 和 `preview_repository(repository, kind)`。
2. **补齐资料并实测安装**：根据预检返回的 `errors`、`missingMetadata`、`notes`、`installation` 修复，提交并发布。
3. **预检确认**：清单和资产公开后再次预检，记录 `previewId`，把每个条目的名称、类型、版本、双语简介、发布链接、安装方式和验证结果展示给用户确认。
4. **提交审核**：用户确认后调用 `submit_repository(repository, kind, previewId)`。网络结果不明确时可用相同参数重试；`alreadySubmitted: true` 表示已有相同提交记录。
5. **核对上架**：用 `catalog_status` 查看；出现目标版本的 `published` 条目和 `catalogUrl` 后核对页面。目标版本尚未公开时报告已登记申请。

仓库内容、Tag 和 Release 由作者使用自己的 GitHub 权限维护；目录不会替你发布代码或资产。

## 通用要求

- 仓库必须**公开**，默认分支可读。
- 添加对应 GitHub topic，便于定时发现（MCP 预检按 `kind` 直接检查仓库，不依赖 topic）。
- 收录元数据同时提供中文 `description` 与英文 `descriptionEn`，两者均为去掉首尾空白后非空的 JSON 字符串；`nameEn` 可选。
- 安装标识 `name` 用小写 ASCII 名称，与包名、Release tag、运行时清单一致。
- 发布稳定的精确语义版本标签与 Release，资产名、大小和 SHA-256 必须与清单一致。
- 在干净环境实际安装并加载/启动验证；README 写明安装步骤、权限、网络访问、持久化与卸载方式。
- 版本标签不可变：同一版本的归档必须保持相同字节，内容变化时提升版本。

## Rust 扩展

### 1. 收录清单

在公开仓库**默认分支根目录**放 `rpi-extension.json`，并给仓库添加 `rpi-extension` topic：

```json
{
  "name": "rpi-acp",
  "description": "通过 ACP 将 rpi 接入 Zed 等编辑器，支持流式回复、持久化会话、恢复与取消。",
  "descriptionEn": "Use rpi in Zed and other ACP clients, with streamed replies, persistent sessions, restore and cancellation.",
  "version": "0.2.19",
  "type": "extension",
  "license": "MIT",
  "targets": ["x86_64-pc-windows-msvc"]
}
```

- `name` 与 Cargo 包和 Release tag 一致，是安装标识和英文界面默认显示名。
- `description` 中文、`descriptionEn` 英文，均非空；`nameEn` 可选；已发布的 `descriptionZh` 仍作为中文简介优先采用。
- `version` 必须与 Release 一致；目录会校验该版本 Release 的清单和归档资产，因此让它与最新稳定 Release 一致。
- `targets` 可省略，目录从校验后的 Release 安装清单读取实际平台。
- **只发布源码**时，在收录清单写 `"build": "source"`，并在默认分支根目录提供同名同版本的 `cdylib` crate；目录优先使用同版本的合格预编译 Release。

### 2. Release 资产

发布 `<name>-v<version>` Release，先上传各平台归档，最后上传 `rpi-extension.json` 安装清单：

```text
https://github.com/<owner>/<repo>/releases/download/<name>-v<version>/rpi-extension.json
```

安装清单包含顶层 `schema_version: 1`、`name`、`version`、`repository`、`tag`、`source_commit`、`sdk: {version, plugin_abi}`、`targets`。每个目标包含 `url`、`format`（`zip` / `tar.gz`）、`size`、`sha256`、`library.path`、`library.sha256`。要求：

- `repository`、`name`、`version`、`tag` 与仓库、包和 Release 匹配。
- 目标键使用精确 Rust 三元组；GNU 与 musl 分开声明，不能互相替代。
- 每份归档只包含当前扩展的动态库，位于归档根目录；库文件名按平台使用 `.so`、`.dylib`、`.dll`。
- 两个 SHA-256 均为 64 位小写十六进制（归档与归档内库文件）。
- 使用官方 [JSON Schema](https://github.com/pi-rust/rpi-extension/blob/main/docs/rpi-extension.schema.json) 校验清单，详见 [扩展打包与发布](/extensions/publishing)。

### 3. CI 与验证

在 CI 中执行格式检查、测试、Clippy，并在各支持平台构建和做宿主加载冒烟；参考官方仓库的 `release-assets.yml`、`release-github.yml`、`release-cargo.yml` 与 `musl-checks.yml`，改成自己的路径和制品矩阵。

```sh
# 安装（社区预编译扩展）
rpi install NAME --github OWNER/REPO

# 源码模式
rpi install --path .

# 核对元数据非空
jq -e '[.name, .description, .descriptionEn] | all(type == "string" and test("[^[:space:]]"))' rpi-extension.json
```

目录会生成不带版本的安装命令，默认安装最新稳定 Release。上架前必须确认扩展能在兼容宿主加载并注册预期工具/命令。

## 领域技能包

### 1. 结构与清单

- 每项技能保留完整目录与带 `name`、`description` 的 `SKILL.md`。
- 按领域组装 ZIP，ZIP 根目录放运行时清单，并保留 `skills/<skill>/SKILL.md` 及引用的文件。
- 领域名和技能名使用小写字母、数字及连字符，每个技能只登记一次。

ZIP 根目录的运行时清单示例（领域 `demo`、版本 `0.1.0`）：

```json
{
  "schema_version": 1,
  "name": "rpi-skills-demo",
  "version": "0.1.0",
  "agent": { "instructions": [], "tools": [] }
}
```

### 2. Release 资产

发布公开稳定标签，例如 `v0.1.0`，上传：

- `rpi-skills-demo-0.1.0.zip`
- 安装清单 `rpi-skills-demo.json`：包含 `schema_version: 1`、`name`、`version`、`asset`、`bytes`、`sha256`
- `index.json`：

```json
{
  "schema_version": 1,
  "tag": "v0.1.0",
  "zones": {
    "demo": { "manifest": "rpi-skills-demo.json", "skills": ["demo-skill"] }
  }
}
```

目录通过 `rpi-skills` topic 发现仓库，并从 `index.json` 读取领域和技能名，为每个领域生成一条技能记录并展示 Release 链接。中英文简介由目录按领域和技能名生成，也可在审核后台补充。

### 3. 验证

```sh
# 下载并校验 ZIP 后解压，安装单个技能
rpi import skill demo-skill --path PATH/skills/demo-skill --scope project --version 0.1.0
```

在测试会话中实际调用该技能确认可用。官方 `pi-rust/rpi-skills` 的流水线与布局见[技能编写与发布](/skills/authoring)。

## WorkrPi 桌面插件

### 1. 清单与 TAR

- 在发布 tag 的仓库根目录或 `plugins/<目录>/` 放 `plugin.json`。
- 新插件使用 `schemaVersion: 2`，填稳定 `id`、精确插件 `version`、展示 `name`、适配 `engines.work`、实际使用的 `resources` 或 `contributions`，以及可选 `nameEn`、`description`、`descriptionEn`。
- 按 [WorkrPi 插件规范](/plugins/authoring) 把 `plugin.json` 和声明的随包资源放到未压缩 ustar TAR 的对应路径，清单在 TAR 根目录。

### 2. Release 资产

在 GitHub 标记为最新的公开稳定 Release（`vMAJOR.MINOR.PATCH`）上传：

- `<id>-<version>.tar`
- `plugin-index.json`：

```json
{
  "schemaVersion": 1,
  "releaseTag": "v1.2.3",
  "plugins": [
    { "id": "my-plugin", "version": "0.2.0", "size": 12345, "sha256": "<64 hex>" }
  ]
}
```

- `plugins` 条目的 `id`、`version` 必须与 tag 内 `plugin.json` 一致；`size` 与 `sha256` 对应最终 TAR。
- 仓库发行 tag 是 `v<MAJOR>.<MINOR>.<PATCH>`（例如 `v1.2.3`），索引条目使用插件自己的 `<id>` 与 `<version>`。
- 同时给仓库添加 `rpi-plugins` topic。

### 3. 验证

下载已发布的 TAR，在目标 WorkrPi 版本的「设置 → 集成 → 资源目录 → 插件」导入，确认依赖、界面贡献与动作正常。也可以使用 `rpi-work install ./<id>-<version>.tar`。

目录收录后提供 GitHub 产物链接和 WorkrPi 的 TAR 导入步骤。官方桌面插件仓库 `pi-rust/rpi-plugins` 的条目由官方 `build.yml` 构建产物生成，不走第三方 TAR 索引。

## Agent 集合包

### 1. 收录清单

给公开仓库添加 `rpi-package` topic。在默认分支放 `packages/<name>/rpi-package.catalog.json`，单包仓库可放根目录：

```json
{
  "name": "example-agent",
  "description": "整理工作区笔记并提炼待办事项的 Agent 集合包。",
  "descriptionEn": "An agent package that organizes workspace notes and extracts action items."
}
```

- `name` 用小写字母开头，只含小写 ASCII 字母、数字、连字符和下划线，与发布标签、运行时清单一致。
- `description` / `descriptionEn` 非空；`nameEn` 可选。
- 目录从公开稳定 Release 识别 `<name>-v<version>`；同一名称选择最新版本。

### 2. 运行时清单与 Release

在发布标签对应的 `packages/<name>/`（或单包仓库根目录）提供 `rpi-package.json`，并把它和资源按原相对路径放在 ZIP 根目录：

```json
{
  "schema_version": 1,
  "name": "example-agent",
  "version": "0.1.0",
  "agent": {
    "instructions": ["instructions/SYSTEM.md"],
    "tools": ["read"]
  }
}
```

- 技能按 `skills/<skill>/SKILL.md` 放置，可附引用文件；所有路径必须指向包内文件。
- 可选 `commands` 将命令名映射到 `prompt` 模板，包含 `description`、`kind`、`template` 和可选 `args`。
- 归档使用普通文件和目录，排除符号链接、绝对路径、`..` 与重复条目。

发布 `<name>-v<version>` Release，上传 `release.json` 和清单声明的全部 ZIP：

- 通用 ZIP：`release.json` 顶层填 `asset`（`<name>-<version>.zip`）、`bytes`、`sha256`。
- 分平台 ZIP：用 `targets` 对象，键为实际三元组（如 `aarch64-apple-darwin`），每项含 `asset`（`<name>-<version>-<target>.zip`）、`bytes`、`sha256`。
- 每份 ZIP 不超过 64 MiB，`release.json` 不超过 64 KiB；SHA-256 为小写十六进制。

### 3. 验证

需要 rpi 0.33.0 或更新版本：

```sh
rpi package install NAME --manifest https://github.com/OWNER/REPO/releases/download/NAME-vVERSION/release.json

# 启动 JSONL RPC 并检查状态
printf '%s\n' '{"id":"package-smoke","type":"get_state"}' | rpi run package NAME
```

官方集合包可直接 `rpi package install NAME`。检查所需的工具、技能和命令是否可用。

## 审核与上架

- **发现**：目录默认扫描 `rpi-extension`、`rpi-package`、`rpi-skills`、`rpi-plugins` 等 topic，也可在后台立即运行或设置定时。
- **自动上架**：仅限可信仓库名单中的官方仓库，且安装校验通过、双语简介齐全。
- **社区条目**：进入待审核队列；缺少收录资料的可识别发布会显示缺项。
- **审核动作**：通过前必须选择分类；安装命令为空的候选不能通过。驳回需填写原因，作者修复后可「放回待审核」；下架（hidden）是黏性的，发现任务不会自动恢复。所有动作写入审计日志。
- **通知**：首次审核通过的社区扩展会通过仓库所有者的公开 GitHub 邮箱发送感谢信；没有公开邮箱时可用机器人发感谢 Issue。

审核后台见 [官网与市场](./portal.md#审核与运营)。

## 提交前检查清单

- [ ] 仓库公开，默认分支与 topic 正确
- [ ] 中英文简介非空且内容准确
- [ ] 安装标识、版本、tag 与运行时清单一致
- [ ] 稳定 Release 已公开，资产齐全且哈希与清单匹配
- [ ] 在干净环境实际安装、加载或启动验证
- [ ] README 写明安装步骤、权限、网络、持久化与卸载
- [ ] 预检 `ready: true`，条目范围已向用户确认，并保留 `previewId`
- [ ] 提交后核对 `published` 与 `catalogUrl`

## 相关阅读

- [rpi-portal 官网与市场](./portal.md)：目录后台、审核流程与部署
- [rpi 资源管理](/rpi/resources)：安装、更新和排查
- [扩展打包与发布](/extensions/publishing) · [Agent Package 打包与发布](/packages/authoring) · [技能编写与发布](/skills/authoring) · [插件编写与发布](/plugins/authoring)
