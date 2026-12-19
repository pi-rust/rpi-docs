# rpi CLI 文档

rpi 是一个用 Rust 编写的 coding-agent 运行时，也是一个开箱即用的终端 Agent。它把模型供应商适配、可中断恢复的 Agent 循环、工具执行、会话、上下文压缩和稳定的插件 ABI 组合在一起。

- **直接使用**：在项目目录运行 `rpi`，用终端界面或控制台让 Agent 读写文件、执行命令。
- **嵌入 SDK**：依赖 `rpi-agent`、`rpi-ai`、`rpi-tools`，在自己的 Rust 程序里构建 Agent。
- **扩展能力**：用 `rpi-plugin-sdk` 编写 `cdylib` 原生扩展，为所有会话增加工具、Provider 或事件处理器。

[GitHub 仓库](https://github.com/bigfish1913/pi-rust) · [官网](https://rpi.bigfisharc.cn/) · [扩展目录](/extensions/)

## 从哪里开始

| 我想… | 阅读 |
| --- | --- |
| 安装 rpi 并完成第一次运行 | [安装与第一次运行](./getting-started.md) |
| 了解交互界面、斜杠命令、会话和内置工具 | [终端使用指南](./guide.md) |
| 配置模型、凭据、settings.json 和超时 | [配置与模型](./configuration.md) |
| 安装扩展、Package、技能和资源快照 | [资源管理](./resources.md) |
| 把 Agent 跑到服务端，用远程 TUI 连接 | [远程模式](./remote.md) |
| 在自己的 Rust 程序里嵌入 Agent | [SDK 集成](./sdk.md) |
| 排查模型、扩展或资源问题 | [故障排查](./troubleshooting.md) |
| 编写原生扩展 | [扩展编写指南](/extensions/authoring) |

## 三种使用方式

| 目标 | 依赖 | 入口 |
| --- | --- | --- |
| 直接使用终端 Agent | 无（安装 `rpi-cli`） | `rpi` |
| 在自己的进程中嵌入 Agent | `rpi-agent` + `rpi-ai` + `rpi-tools` | `AgentBuilder` |
| 编写跨会话可复用的扩展 | `rpi-plugin-sdk` | `cdylib` 扩展 + `rpi install` |

三者共享同一套实现：先在嵌入的 Agent 中调试工具，再把同一份代码打包成 `cdylib` 供全局 `rpi` 加载。

## 命令行一览

```sh
rpi                                   # 默认 TUI
rpi --console                         # 逐行对话
rpi -p "总结 README.md"               # 单次运行
rpi --mode json -p "列出项目的风险"   # 机器可读事件流
rpi --mini -p "解释这个错误"          # 一次性、不保存会话
rpi @README.md "给出改进建议"         # 把文件放进第一条消息
rpi --model provider/model -p "hello" # 指定模型
rpi auth check                        # 检查凭据
rpi install rpi-tui                   # 安装推荐终端界面
```

## 核心概念

- **模型与供应商**：`~/.rpi/agent/models.json` 定义自定义 Provider，`auth.json` 保存登录凭据，环境变量作为后备。
- **会话**：默认以 JSONL 保存在当前项目的 `.rpi/sessions`，支持中断后从最后一个已提交帧恢复、继续、恢复、分叉与导出。
- **资源**：项目级 `.rpi/` 与全局 `~/.rpi/agent/` 下的技能、提示词、主题、扩展和 Package。同名资源项目优先。
- **扩展**：通过 `rpi-plugin-sdk` 构建的原生动态库，由 `rpi` 在启动时加载。
- **压缩**：上下文接近模型窗口时自动摘要较早消息，保留最近消息原文，历史仍保存完整记录。

## 相关项目

- [WorkrPi](/workrpi/)：桌面工作台和移动客户端，默认把 rpi 作为执行宿主。
- [扩展目录](/extensions/)：官方扩展包的安装、用法与编写指南。
- [Agent Packages](/packages/)：`rpi-devflow`、`rpi-help` 等可直接安装的完整 Agent。
- [技能](/skills/)：按领域打包的技能库。
