---
description: "创建包含 SKILL.md 的技能目录，填写名称和描述，在本地验证后按领域构建、校验并发布技能包。"
---

# 编写与发布技能

## 添加技能

目录结构：

```text
skills/<业务域>/<技能名>/
├── SKILL.md
└── references/   # 可选：参考文档、脚本、模板
```

规则：

- 业务域目录和技能名使用小写字母、数字和连字符。
- `SKILL.md` 的 YAML frontmatter 必须包含 `name` 和 `description`。
- `name` 与目录名一致，并在整个仓库内唯一。
- `description` 说明何时使用该技能，模型会依据它选择技能；`disable-model-invocation: true` 只阻止模型自动选择，不影响 `/skill:名称` 显式调用。
- 技能的脚本和参考资料放在自己的目录内，使用相对路径引用，以便单独安装。
- 保留随附的上游许可证和来源说明。

`SKILL.md` 示例：

```markdown
---
name: my-skill
description: 说明这个技能解决什么问题，以及什么时候应该使用。
---

# 技能标题

在这里写步骤、边界和验证方法。参考资料放在 `references/` 下，用相对路径引用。
```

## 本地预览与安装

仓库根目录的 `.rpi/settings.json` 把 `./skills` 配置为技能目录，可以在仓库根目录运行：

```sh
rpi --project-only
```

或在目标项目中导入已准备好的 `./my-skill/SKILL.md` 所在目录：

```sh
rpi import skill my-skill --path ./my-skill --scope project
rpi skills list --scope project
```

`--scope global` 安装到全局。技能会在下次启动 rpi 时被发现；交互界面中可用 `/skills` 查看，`/skill:my-skill` 显式调用。

## 构建与发布

`rpi-skills` 的 GitHub Actions 在 PR 上校验并打包；每次推送 `main` 后，流水线按该提交在 `main` 第一父链上的序号生成 `v0.1.x` 版本，并发布：

- `rpi-skills-<领域>-<版本>.zip`：该领域全部技能
- `rpi-skills-<领域>.json`：领域发行清单（名称、版本、资产、SHA-256）
- `index.json`：标签与各领域清单索引

技能集 [v0.1.7](https://github.com/pi-rust/rpi-skills/releases/tag/v0.1.7) 已统一清单、ZIP 和包内名称。rpi 1.4.0 和 1.5.0 均可按名称安装。旧版 v0.1.5 的清单名缺少 `rpi-skills-` 前缀，会触发 `invalid Skill index entry`。需要该旧版时可从本地目录导入。

### CDN 镜像

GitHub Release 验证通过后，工作流把同一批文件镜像到 RustFS：

```text
https://assets.bigfisharc.cn/rpi-skills/releases/<标签>/
```

流水线逐个下载 CDN 文件核对 SHA-256，最后验证索引。需要 Actions secrets：

- `RPI_RUSTFS_ENDPOINT`
- `RPI_RUSTFS_BUCKET`
- `RPI_RUSTFS_ACCESS_KEY`
- `RPI_RUSTFS_SECRET_KEY`

可用 `RPI_CDN_BASE_URL` 覆盖 CDN 域名。配置补齐后，可重跑失败的镜像任务，沿用同一个 GitHub Release。

### 作为 Package 安装

发布物可以直接作为领域 Package 安装：

```sh
rpi package install rpi-skills-rust --manifest https://github.com/pi-rust/rpi-skills/releases/download/v0.1.7/rpi-skills-rust.json
```

随后在精确资源配置中选择 `main_package`（对应包名和 `scope: "global"`），并启用 `read` 工具让模型读取技能。

## 第三方技能

第三方可以：

1. 把技能目录放进自己的项目 `.rpi/skills/`，或通过 `skillDirs` 指定目录；
2. 用 `rpi import skill NAME --path <目录> --scope project|global` 安装；
3. 把技能与指令、命令、扩展组合为 Agent Package 发布（见 [Agent Package 打包与发布](/packages/authoring)）。

## 相关阅读

- [技能概览与安装](./index.md)
- [技能目录](./catalog.md)
- [rpi 使用指南：技能命令](/rpi/guide#技能命令)
- [rpi 资源管理](/rpi/resources)
