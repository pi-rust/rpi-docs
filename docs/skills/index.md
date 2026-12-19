# 技能（Skills）

`rpi-skills` 是面向 pi-rust 的官方技能仓库。技能是按用途组织的 `SKILL.md` 与参考资料；Agent 可以在需要时自动发现并读取，也可以用 `/skill:名称` 显式调用。仓库按业务域（zone）由流水线打包成 ZIP 发布，并通过 `index.json` 记录版本、校验值和技能归属。

[GitHub 仓库](https://github.com/pi-rust/rpi-skills) · [技能目录](./catalog.md) · [编写与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 业务域

| 业务域 | 用途 | 技能数 |
| --- | --- | --- |
| [`rpi`](./catalog.md#rpi) | rpi 日常使用、WorkrPi 插件开发、原生扩展开发、资源管理和打包发布 | 12 |
| [`rust`](./catalog.md#rust) | 所有权、资源生命周期、类型设计、错误处理、并发、性能、Cargo 生态与依赖分析 | 17 |
| [`writing`](./catalog.md#writing) | 通用技术写作 | 1 |
| [`blogs`](./catalog.md#blogs) | 博客写作、图表、SEO 和运营 | 24 |

技能保留脚本、模板、参考文件和上游许可证。`blogs` 域的 `write-router` 内另有六个按需读取的写作模式。部分技能依赖来源项目的工作区或工具。

`rpi` 域收录了 rpi-portal 的 Extension 和 Package 发布指南，并依据 pi-rust 文档补充原生资源、扩展开发和 RPC 会话配置。`rust` 域包含来自 actionbook/rust-skills v2.0.9 的 14 个专题与 `rust-deps-visualizer`，并适配了 rpi 下的 Cargo 检查用法。

## 安装技能

### 从发布版本安装

```sh
rpi install rust-borrow-triage --kind skill
rpi install rust-borrow-triage --kind skill --version 0.1.4 --scope project
rpi skill install rust-borrow-triage
rpi skills install rust-borrow-triage
```

- 安装器读取 rpi-skills 最新稳定发布（或 `--version` 指定版本）的 `index.json`，校验对应领域归档，再把请求的技能安装为独立快照。
- 默认安装到全局；`--scope project` 安装到当前项目。
- `rpi skill` 与 `rpi skills` 命令等价。

### 从本地仓库安装

```sh
rpi skills install rust-borrow-triage \
  --path /path/to/rpi-skills/skills/rust/rust-borrow-triage \
  --scope project
```

安装后在下次启动 rpi 时发现；用 `rpi skills list --scope project` 查看。

### 下载领域包

每个领域按版本发布 `<领域>-<版本>.zip`、`<领域>.json` 和 `index.json`。安装领域下所有技能的流程（macOS / Linux）：

```sh
tag=v0.1.X                                   # 替换为发布标签
release="https://github.com/pi-rust/rpi-skills/releases/download/$tag"
zone=rpi                                     # 选择业务域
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

# 解压并逐个安装领域下的技能
(
  set -eu
  unzip -oq "$work/$asset" 'skills/*' -d "$work"
  for directory in "$work"/skills/*/; do
    skill=$(basename "$directory")
    rpi skills install "$skill" --path "$directory" --scope project --version "$version"
  done
)
```

- 安装单个技能时把 `unzip` 改为只解压 `skills/<技能名>/*`，再安装该目录。
- 使用 `--scope global` 安装到全局作用域。
- 也可以把整个领域安装为全局 Package：`rpi package install "$name" --manifest "$release/$manifest"`，然后在会话的精确资源配置中把 `main_package` 指向对应包名和 `scope: "global"`，并启用 `read` 工具让模型读取技能。
- 国内可用 CDN 前缀替换 `release`：`https://assets.bigfisharc.cn/rpi-skills/releases/$tag/`。

## 在会话中使用技能

- 模型会根据技能描述自动选择并读取。
- 显式调用：

```text
/skill:review 检查本次改动，重点关注并发问题
```

- `/` 补全会列出技能名；`/skills` 查看已发现技能。
- 技能 frontmatter 中的 `disable-model-invocation: true` 只阻止模型自动选择，不影响显式调用和补全。
- `settings.json` 中 `enableSkillCommands: false` 可隐藏 `/skill:` 补全，但手动输入仍有效。
- 普通模式每次调用读取当前技能文件正文；`--resource-config` 精确资源模式使用启动时验证的正文快照。

## 技能结构

```text
skills/<业务域>/<技能名>/
├── SKILL.md        # YAML frontmatter（name、description）+ 正文
└── references/     # 可选参考资料、脚本、模板
```

- 业务域目录和技能名使用小写字母、数字和连字符。
- `SKILL.md` 的 `name` 必须与目录名一致，并在仓库内唯一；`description` 说明何时使用该技能。
- 技能内的脚本和参考资料放在自己目录中，用相对路径引用，以便单独安装。

## 相关阅读

- [技能目录](./catalog.md)：全部 54 个技能及用途
- [编写与发布技能](./authoring.md)：添加技能、版本流水线、CDN 镜像
- [rpi 资源管理](/rpi/resources)
- [Agent Packages](/packages/)：把技能与指令、命令、扩展组合成完整 Agent
