# 技能（Skills）

`rpi-skills` 是面向 pi-rust 的官方技能仓库。技能是按用途组织的 `SKILL.md` 与参考资料；Agent 可以在需要时自动发现并读取，也可以用 `/skill:名称` 显式调用。仓库按业务域（zone）由流水线打包成 ZIP 发布，并通过 `index.json` 记录版本、校验值和技能归属。

[GitHub 仓库](https://github.com/pi-rust/rpi-skills) · [技能目录（54 个）](./catalog.md) · [编写与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 技能是什么

一个技能是包含 `SKILL.md` 的目录（可附带 `references/`、脚本与模板）。`SKILL.md` 的 YAML frontmatter 提供 `name` 与 `description`，正文给出操作步骤、边界和验证方法。与扩展不同，技能不需要编译，不直接运行原生代码；模型通过阅读说明并按需调用会话工具来使用技能。

技能可以在三个层面加载：

1. **发现**：宿主启动时扫描项目 `.rpi/skills`、全局 `~/.rpi/agent/skills`、`settings.json` 中 `skillDirs`/`skills` 追加的目录、扩展通过 `resources_discover` 提供的路径，以及已安装包内的 `skills/`。
2. **选择**：模型根据技能 `description` 自动选择；`disable-model-invocation: true` 只阻止模型自动选择，不影响显式调用与补全。
3. **调用**：交互界面输入 `/skill:名称 [附加要求]`；`/` 补全列出技能名。`/skills` 列出已发现技能。普通模式每次调用读取当前技能文件正文；`--resource-config` 精确资源模式使用启动时验证的正文快照，文件修改需重启生效。

相关设置：

| 设置 | 作用 |
| --- | --- |
| `enableSkillCommands: false` | 隐藏 `/skill:` 补全；手动输入 `/skill:名称` 仍有效 |
| `--no-skills` | 跳过技能发现 |
| `--skill ./extra-skills` | 追加技能目录（可重复） |
| `.rpi/settings.json` 中 `skillDirs` / `skills` | 声明项目级额外技能目录 |

## 业务域总览

| 业务域 | 用途 | 技能数 | 典型技能 |
| --- | --- | --- | --- |
| [`rpi`](./catalog.md#rpi) | rpi 日常使用、WorkrPi 插件开发、原生扩展开发、资源管理和打包发布 | 12 | `rpi-usage`、`rpi-extension-authoring`、`rpi-package-packaging`、`workrpi` |
| [`rust`](./catalog.md#rust) | 所有权、资源生命周期、类型设计、错误处理、并发、性能、Cargo 生态与依赖分析 | 17 | `m01-ownership`、`m06-error-handling`、`rust-borrow-triage` |
| [`writing`](./catalog.md#writing) | 通用技术写作 | 1 | `technical-writing` |
| [`blogs`](./catalog.md#blogs) | 博客写作、图表、SEO 和运营 | 24 | `write-router`、`blog-charts`、`ai-seo`、`blog-qa` |

- `rpi` 域收录了 rpi-portal 的 Extension 和 Package 发布指南，并依据 pi-rust 文档补充原生资源、扩展开发与 RPC 会话配置。
- `rust` 域来自 actionbook/rust-skills v2.0.9 的 14 个专题与 `rust-deps-visualizer`，并适配了 rpi 下的 Cargo 检查用法。
- `blogs` 域的 `write-router` 内另有六个按需读取的写作模式；部分技能依赖来源项目的工作区或工具。
- 技能保留脚本、模板、参考文件和上游许可证。完整列表与逐项说明见 [技能目录](./catalog.md)。

## rpi 实操入口

| 任务 | 技能 |
| --- | --- |
| 首次使用 rpi、选择模型、调用技能、判断该写扩展还是 Package | [`rpi-usage`](./catalog.md#rpi) |
| 写 WorkrPi 桌面按钮、面板或设置并打包成 TAR | [`workrpi`](./catalog.md#rpi) |
| 用 Rust 编写原生工具并发布到各平台 | [`rpi-extension-authoring`](./catalog.md#rpi) · [`rpi-extension-packaging`](./catalog.md#rpi) |
| 把技能、指令和工具组合成 Agent Package | [`rpi-package-packaging`](./catalog.md#rpi) |
| 安装、检查、更新资源或排查不可见问题 | [`rpi-resource-management`](./catalog.md#rpi) · [`rpi-session-resources`](./catalog.md#rpi) |
| 配置 RPC 会话的精确资源选择 | [`rpi-session-resources`](./catalog.md#rpi) |

## 安装技能

### 1. 从发布版本安装（最简单）

```sh
rpi install rust-borrow-triage --kind skill
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
rpi skill install rust-borrow-triage
rpi skills install rust-borrow-triage
```

- 安装器读取 `pi-rust/rpi-skills` 最新稳定发布（或 `--version` 指定版本）的 `index.json`，按发行清单校验对应领域归档，再把请求的技能安装为独立快照。
- 默认全局；`--scope project` 安装到当前项目。
- 安装后在下次启动 rpi 时发现；`rpi skills list --scope project` 查看结果。
- 官方技能发布同时提供领域 ZIP 与清单，详见 [编写与发布](./authoring.md#构建与发布)。

### 2. 从本地仓库安装

```sh
rpi skills install rust-borrow-triage \
  --path /path/to/rpi-skills/skills/rust/rust-borrow-triage \
  --scope project
```

适合本地开发与修改后测试。使用 `rpi skill` 子命令的旧版本把 `rpi skills` 改为 `rpi skill` 即可。

### 3. 从领域 ZIP 安装

在 [GitHub Releases](https://github.com/pi-rust/rpi-skills/releases) 选择版本，从 `index.json` 找到领域清单，下载并校验 ZIP：

```sh
tag=v0.1.X                                   # 替换为发布标签
release="https://github.com/pi-rust/rpi-skills/releases/download/$tag"
zone=rpi                                     # rpi / rust / writing / blogs
version=${tag#v}
work=$(mktemp -d "${TMPDIR:-/tmp}/rpi-skills.XXXXXX")

manifest=$(curl -fsSL "$release/index.json" | jq -er --arg tag "$tag" --arg zone "$zone" '
  select(.tag == $tag) | .zones[$zone].manifest
  | select(. == ($zone + ".json") or . == ("rpi-skills-" + $zone + ".json"))
') &&
curl -fsSL "$release/$manifest" -o "$work/$manifest" &&
name=${manifest%.json} &&
asset="$name-$version.zip" &&
digest=$(jq -er --arg name "$name" --arg version "$version" --arg asset "$asset" '
  select(.name == $name and .version == $version and .asset == $asset)
  | .sha256 | select(test("^[0-9a-f]{64}$"))
' "$work/$manifest") &&
curl -fsSL "$release/$asset" -o "$work/$asset" &&
printf '%s  %s\n' "$digest" "$work/$asset" | shasum -a 256 -c

(
  set -eu
  unzip -oq "$work/$asset" 'skills/*' -d "$work"
  for directory in "$work"/skills/*/; do
    skill=$(basename "$directory")
    rpi skills install "$skill" --path "$directory" --scope project --version "$version"
  done
)
```

- 安装单个技能时只解压 `skills/<技能名>/*` 并按同样方式安装该目录。
- 国内可用 CDN 前缀替换 `release`：`https://assets.bigfisharc.cn/rpi-skills/releases/$tag/`。
- 也可以把整个领域安装为全局 Package：`rpi package install "$name" --manifest "$release/$manifest"`，然后在精确资源配置中将 `main_package` 指向对应包名与 `scope: "global"`，并启用 `read` 工具让模型读取技能。

### 4. 直接在项目中使用

把技能目录放入项目 `.rpi/skills/`，或在项目 `.rpi/settings.json` 中声明 `skillDirs`；下次启动 rpi 即可发现，也可以用 `.rpi/settings.json` 的 `skillDirs` 指定相对路径。

## 管理技能

```sh
rpi skills list --scope project
rpi skills list --scope global
rpi skill inspect NAME --scope project
rpi skill update NAME --scope project
rpi skills reinstall NAME --path ./my-skill --scope project
rpi skill remove NAME --scope project
rpi package recover --scope project     # 事务中断后的恢复
```

- 技能作为不可变快照安装；修改源目录后需重新 `update`/`reinstall`。
- 移除前核对项目默认配置、现有与归档会话的引用；事务中断用 `rpi package recover` 回滚。
- 详细资源管理（与扩展、Package 共用）见 [rpi 资源管理](/rpi/resources)。

## 在 WorkrPi 中使用

- 在「设置 → 集成 → 资源目录 → 发现资源」按类型「技能」搜索安装；官网技能按领域打包发布，可在「已安装 → 技能」查看。
- 在「资源配置」的「项目默认配置」或「会话配置」中勾选技能并保存。
- 在「设置 → 集成 → 资源目录 → 已安装 → 技能」可导入本地 `SKILL.md` 或技能目录（每技能最多 128 个文件、1 MiB，`SKILL.md` 不超过 64 KiB）。
- 会话中 `/skills` 查看已加载技能，`/skill:名称` 调用。
- 详见 [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)。

## 技能与 Agent Package 的配合

- `rpi-skills` 的每个领域发布物本身就是可安装的 Package（带运行时清单 `rpi-package.json` 与 ZIP）。
- Agent Package 可以把技能放在 `skills/` 或 `optional-skills/` 中随包分发，例如 `blogs` 包包含 11 个默认技能与 13 个按需技能。
- 官方 `rpi-help` 包内含 `rpi-help` 技能及其参考资料。

## 技能格式

```text
skills/<业务域>/<技能名>/
├── SKILL.md        # YAML frontmatter（name、description）+ 正文
└── references/     # 可选参考资料、脚本、模板
```

- 业务域目录和技能名使用小写字母、数字和连字符。
- `SKILL.md` 的 `name` 必须与目录名一致，并在仓库内唯一；`description` 说明何时使用该技能。
- 技能的脚本和参考资料放在自己的目录内，用相对路径引用，以便单独安装。
- 保留上游许可证与来源说明。

## 版本与发布流水线

- PR 上校验并打包；每次推送 `main` 后，流水线按该提交在 `main` 第一父链上的序号生成 `v0.1.x`。
- 每个版本发布 `<领域>-<版本>.zip`、`<领域>.json` 与 `index.json`。
- GitHub Release 验证通过后镜像到 RustFS：`https://assets.bigfisharc.cn/rpi-skills/releases/<标签>/`，逐个下载校验 SHA-256 后再验证索引。
- 镜像需要 Actions Secrets：`RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY`、`RPI_RUSTFS_SECRET_KEY`；`RPI_CDN_BASE_URL` 可覆盖 CDN 域名。
- 详细步骤见 [编写与发布](./authoring.md)。

## 相关阅读

- [技能目录](./catalog.md)：全部 54 个技能及用途
- [编写与发布技能](./authoring.md)：添加技能、版本流水线、CDN 镜像
- [rpi 资源管理](/rpi/resources)
- [Agent Packages](/packages/)：把技能与指令、命令、扩展组合成完整 Agent
- [扩展目录](/extensions/catalog)：54 个技能之外的 35 个原生扩展
