# rpi 扩展

rpi 的官方扩展包由 `pi-rust/rpi-extension` 仓库维护，以 Rust 原生动态库（`cdylib`）的形式发布。安装后，扩展可以为 `rpi` 增加工具、斜杠命令、模型供应商、界面组件或服务入口。

[扩展总览](#扩展分类) · [完整目录](./catalog.md) · [编写扩展](./authoring.md) · [打包与发布](./publishing.md) · [如何收录](/ecosystem/submit)

## 安装扩展

```sh
# 安装最新稳定版
rpi install rpi-mcp-adapter

# 指定版本
rpi install rpi-todo --version 0.3.7

# 显式从官方仓库安装（不依赖 crates.io 元数据）
rpi install rpi-goal --github pi-rust/rpi-extension
```

安装完成后重启 `rpi` 或执行 `/reload`，扩展会在新会话中加载。`rpi install` 会：

1. 从 crates.io 解析最新未撤回版本，通过包元数据找到 GitHub 仓库；
2. 读取 `<包名>-v<版本>` Release 中的 `rpi-extension.json`；
3. 按当前平台三元组匹配预编译归档；
4. 校验压缩包大小、SHA-256、解压后的库文件 SHA-256、平台架构和 SDK ABI；
5. 以事务方式写入 `~/.rpi/agent/extensions`（或 `RPI_CODING_AGENT_DIR` 指定的目录）。

也可以从源码安装：

```sh
rpi install rpi-todo --path packages/rpi-todo --force
rpi install rpi-todo --build
```

## 版本与兼容性

- 扩展与 `rpi-plugin-sdk` ABI 绑定。宿主和扩展必须兼容；预编译安装会在写入前检查 SDK 版本与 ABI。
- 不同扩展独立版本发布，不使用仓库的全局 latest Release。
- 宿主缺少扩展需要的可选能力时，扩展应返回清晰错误或降级，而不是让宿主崩溃；但有些扩展明确要求较新的宿主（例如 `rpi-btw` 需要 rpi 0.6.0+ 的侧聊协议）。
- GNU 与 musl 库不能互换；Linux musl 用户需安装 musl 宿主的对应构建。
- 想让扩展在项目中固定使用，而不安装到全局，可用 `rpi package link --path <目录> --package <名称>`；详见 [资源管理](/rpi/resources)。

## 管理扩展

```sh
rpi extension update               # 更新全部可更新扩展
rpi extension update rpi-todo      # 更新指定扩展
rpi extension update --cdn https://cdn.example/
rpi uninstall rpi-todo
```

更多说明见 [rpi 资源管理](/rpi/resources)。

## 扩展分类

| 分类 | 代表扩展 | 详细文档 |
| --- | --- | --- |
| 终端与界面 | `rpi-tui`、`rpi-run-stats`、`rpi-web`、`rpi-server`、`rpi-http`、`rpi-acp`、`rpi-ui-adapter` | [界面与服务入口](./guides/frontends.md) |
| 智能体工作流 | `rpi-subagents`、`rpi-orchestrator`、`rpi-workflow`、`rpi-plan-mode`、`rpi-goal`、`rpi-todo`、`rpi-optchat`、`rpi-btw`、`rpi-ask-user`、`rpi-permissions`、`rpi-permission-gate`、`rpi-background-tasks` | [任务、规划与协作](./guides/agent-workflow.md) |
| 代码与联网 | `rpi-codemode`、`rpi-codegraph`、`rpi-lens`、`rpi-edit-diagnostics`、`rpi-websearch`、`rpi-webfetch` | [代码工具与联网](./guides/code-and-web.md) |
| 集成与平台 | `rpi-mcp-adapter`、`rpi-mcp-server`、`rpi-im-message`、`rpi-provider`、`rpi-voice`、`rpi-office`、`rpi-langfuse`、`rpi-node`、`rpi-mess`、`rpi-a2a` | [模型、消息与平台集成](./guides/integrations.md) |
| 完整目录（35 个可安装扩展） | — | [扩展目录](./catalog.md) |

## 相关文档

- [rpi CLI 文档](/rpi/)：安装、配置、资源与远程模式
- [扩展编写指南](./authoring.md)：ABI、工具生命周期、最佳实践与本地调试
- [扩展打包与发布](./publishing.md)：预编译分发协议、manifest、GitHub Release 与 CDN
- [WorkrPi 资源中心](/workrpi/desktop/resources)：在桌面中安装和使用扩展
- [扩展市场提交指南](/ecosystem/submit)：把第三方扩展收录到官网目录
