# 生态、市场与文档站

这一部分介绍 rpi 生态的发布与运营项目：官网与扩展市场（rpi-portal）、行业方案与 Agent 市场（rpi-home），以及如何把自己的扩展、技能、插件或集合包收录进官网目录。

| 项目 | 作用 | 文档 |
| --- | --- | --- |
| `rpi-portal` | 官网与扩展市场：静态网站、Rust 市场 API、审核后台 | [官网与市场](./portal.md) |
| `rpi-home` | 行业方案与 Agent 市场网站、运营后台、博客写作助手下载授权 | [行业方案与市场](./home.md) |
| `rpi-extension` | 官方 Rust 原生扩展发布仓库 | [扩展目录](/extensions/) |
| `rpi-package` | 官方 Agent 集合包（rpi-help、rpi-devflow、blogs） | [Agent Packages](/packages/) |
| `rpi-skills` | 官方技能库，按领域发布 ZIP | [技能](/skills/) |
| `rpi-plugins` | WorkrPi 桌面插件仓库与发布流水线 | [桌面插件](/plugins/) |
| `rpi-work` | WorkrPi 桌面端、移动端、节点与 CLI | [WorkrPi 文档](/workrpi/) |
| `pi-rust` | rpi CLI、运行时与 SDK | [rpi CLI 文档](/rpi/) |
| `rpi-docs` | 本资料站（VitePress），部署到 NAS RustFS | [文档站维护](./docs-site.md) |

## 如何收录

| 我想发布… | 需要准备 | 入口 |
| --- | --- | --- |
| Rust 原生扩展 | `rpi-extension` topic + 根目录 `rpi-extension.json` + `<name>-v<version>` 预编译 Release | [收录：Rust 扩展](./submit.md#rust-扩展) |
| 领域技能包 | `rpi-skills` topic + 领域 ZIP 与 `index.json` Release | [收录：技能包](./submit.md#领域技能包) |
| WorkrPi 桌面插件 | `rpi-plugins` topic + `plugin.json` TAR + `plugin-index.json` Release | [收录：桌面插件](./submit.md#workrpi-桌面插件) |
| Agent 集合包 | `rpi-package` topic + `rpi-package.catalog.json` + `release.json` 与 ZIP Release | [收录：Agent 集合包](./submit.md#agent-集合包) |

可以直接在项目中让 Agent 调用目录 MCP（`https://rpi.bigfisharc.cn/api/agent/mcp`）完成查重、预检、补齐资料和提交审核。完整流程与提交前检查清单见 [如何收录](./submit.md)。

## 官方与社区

- **官方仓库**：列入目录的可信仓库名单，经过安装校验与双语简介检查后可自动上架，并显示官方标记。
- **社区仓库**：添加 topic 并补齐元数据后进入待审核队列，由维护者在审核后台上架、驳回或下架。作者修复后可重新提交。
- 收录不代表审核通过；目录只展示已上架条目，公开 API 只读 `published` 状态。
