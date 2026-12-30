---
description: "用相同的编码任务复现 rpi 终端、Web、桌面入口的内存与并发测试，核对采样边界、进程归属和结果限制。"
---

# 入口内存与并发基准方法

本文说明如何对 rpi 生态入口（以及对照竞品）做**同一真实编码任务下的内存、启动、并发与插件开销评测**。这套方法用于产品形态层面的横向画像，与仓库内的启动微基准、历史加载 probe、共享 Harness 压力探针互补，不替代它们的版本回归作用。

## 适用范围与定位

- **回答的问题**：同一个编码任务下，各个入口实际占用多少内存？多会话并发是否会线性叠加？插件、host、桌面 GUI 各带来多少额外开销？
- **不回答的问题**：不作为官方标准 benchmark，也不代表所有真实项目负载；结果是特定模型、特定任务、特定机器与特定版本下的可复现观测。
- **与官方基准的关系**：仓库内 `scripts/bench.sh`、`scripts/bench-vs-pi.mjs`、`scripts/bench-session-history.py`、`scripts/bench-shared-host.py` 主要测启动、历史加载和内部执行底座；本方法补的是「真实任务 + 多入口 + 端到端内存」。

## 固定任务

主任务使用自造合成夹具 `shop_tdd`，不来自 rpi 仓库自带测试套件：

- 项目：`shop/store.py`、`shop/cart.py`；
- 测试：`tests/test_shop_spec.py`，共 5 个 pytest 测试；
- 模型需阅读代码、运行测试、修复全部 bug，且不得修改测试文件；
- 外部独立验证命令：`<pyenv>/python -m pytest -q tests/test_shop_spec.py`。

长上下文任务另用脚本生成 8 个约 400 KB 的 `bundles/bundle_XX.txt`，每份末尾埋一个 `SPECIAL_MARKER_BUNDLE_XX=XYZx987` 标记；前 4 轮读文件，后 2 轮不读新文件回忆 8 个标记，验证最终回答命中数。

固定任务的价值在于：所有入口面对完全相同的代码、测试、提示词与客观验收，避免「谁的题目更难」造成误判。

## 固定变量

| 变量 | 取值 |
|---|---|
| 模型 | `teleai/Xing4.1-Preview` |
| thinking | `low` |
| 默认插件状态 | 无插件（隔离 agent 目录中仅注入 provider 配置，不加载全局 `*.so`） |
| 插件对照 | 同一组 9 个 `~/.rpi/agent/extensions/*.so`；web 入口另需 `rpi-web.so` |
| 并发 | 1 / 2 / 4 个会话或进程同时跑同一任务 |
| 主表轮次 | 每入口 3 轮，报告取中位数并保留 min–max 范围 |
| 隔离 | 每轮独立 agent 目录、独立项目副本、独立 cgroup v2 叶子 |
| 显示服务器 | Xvfb 在被测 cgroup 外，不计入桌面入口内存 |

## 测量口径

| 指标 | 定义 |
|---|---|
| 峰值 RSS | 200ms 采样下整棵进程树（入口本体 + 子进程 + 工具子进程）的最大 `VmRSS` 总和；包含共享库和文件页，桌面 GUI 会被放大 |
| 峰值 Anon | 同一进程树的最大 `RssAnon` 总和；匿名私有内存，最能反映真实堆增长 |
| cgroup 峰值 | 独立 cgroup v2 叶子的内核 `memory.peak`；包含匿名内存 + 文件缓存，是最严格、不可漏采的整树口径 |
| 空载 RSS | 常驻型入口启动完成、稳定空闲时的 RSS 中位数（取采样尾部 30%），一次性进程标 N/A |
| 就绪 | 入口可用耗时：RPC `ready`、HTTP health 200、TUI 首帧、桌面窗口出现、Rune service 可用等；按入口明确记录方法 |
| 验收 | 外部 pytest 或标记回忆检查，不依赖模型自述 |

**解释提醒**：cgroup 峰值在并发/桌面场景可能明显大于 RSS，因为文件页计入 cgroup；判断「真实堆内存」以 Anon 列为准。RSS 中桌面 GUI 的 Vulkan/X11/字体映射会被放大，不能直接等同于堆占用。

## 入口矩阵与驱动方式

| 入口 | 驱动方式 |
|---|---|
| `rpi --webserver` | HTTP API 创建会话并发送 prompt；`rpi-web.so` 仅因入口必需而加载 |
| `rpi --mode rpc` | JSONL RPC，发送 `prompt`，等待 `agent_settled` |
| `rpi -p` | 单次打印模式，一次性进程，无就绪态 |
| `rpi --native-tui` | PTY 驱动，记录首帧就绪 |
| `rpi --host <area> --mode rpc` | 共享常驻 `__rpi_local_host` + N 个轻客户端；用于 host 增益测试 |
| `WorkrPi rpi-work serve` | 无头节点 HTTP API，多会话共享同一节点 |
| `WorkrPi 桌面` | GUI + `--rpi-work-local-service` + `host-supervisor` + `rpi __rpi_local_host`；单会话由 GUI 输入框驱动，并发通过同一桌面 host 挂 N 个 `rpi --host` RPC 客户端 |
| `pi 1.11` | Node 22 RPC；注意 pi 不发 `ready` 事件，就绪按首个 `get_state` 响应计 |
| `opencode CLI` | `opencode run --auto --dir <proj> --variant low -m teleai/Xing4.1-Preview` |
| `OpenCode (Rune)` | Rust/GPUI 桌面 + 随附 `opencode-cli serve --service`，v2 HTTP API 驱动单/多会话 |

## 已知陷阱

1. **pi 的就绪与工具数**：pi 不发送 rpi 风格 `ready` 事件，`get_state` 也不返回 `activeTools`；应使用首个 `get_state` 响应作为就绪点，内置工具来自 `--help`（read/bash/edit/write）。
2. **WorkrPi 桌面路径长度**：GUI 工作目录过短有助于避免 `local-host-v1/area-*/rpc.sock` 超过 Unix socket 108 字节上限；长路径会导致 host-supervisor 静默失败、GUI 无法发送新会话。
3. **opencode CLI 环境隔离**：多进程并行时共享 `XDG_DATA_HOME` 会撞 SQLite 锁，应按 episode 独立 `XDG_DATA_HOME/CACHE/STATE`；离线环境需本地 `rg` shim 避免下载 ripgrep。
4. **opencode CLI 偶发长对话峰值**：单次短任务通常约 600 MiB RSS，但长输出/长对话路径可能出现约 1 GB 的 GC 锯齿峰值；主表应报告多轮中位数并注明偶发峰值。
5. **OpenCode Rune 服务发现**：GUI 启动的 `opencode-cli serve --service` 信息写在 `state/opencode/service.json`，模型列表可能稍晚于服务文件出现，需要轮询 `/api/model`。
6. **cgroup 文件页**：并发或桌面场景 cgroup 峰值常大于 RSS，例如 pytest 缓存、GPU/Vulkan/字体文件页；不要仅凭 cgroup 判断堆增长。
7. **rpi TUI 子进程波动**：模型是否 fork bash 工具子进程会改变进程树 RSS；中位数 + 范围比单轮绝对值更可靠。

## 结果解释边界

- 这是**自造合成任务**上的端到端横评，用于统一、客观、可复现地比较入口形态；不是官方标准 benchmark，也不代表所有真实项目负载。
- 模型路径有随机性，单轮波动正常；主表采用 3 轮中位数，并发与插件单轮结果需明确标注。
- 竞品版本变化很快，报告必须记录二进制版本、模型、thinking、插件模式与测量日期。
- 可执行 runner、夹具与结果 schema 见主仓库 `scripts/bench-entries/`，历史报告与截图归档见 `rpi-benchmarks` 仓库。

## 相关测量 {#host-comparison}

要比较独立 RPC 进程与共享宿主，可查阅 [Host、Web 与 TUI 测量说明](./host-web-tui-perf-optimization/README.md)、[报告摘要](./host-web-tui-perf-optimization/summary.md)和[复现材料](https://github.com/pi-rust/rpi-docs/tree/main/docs/rpi/host-web-tui-perf-optimization)。这组 Linux 数据分别报告 cgroup 内存和进程树 RSS，比较时应使用同一平台、同一口径。
