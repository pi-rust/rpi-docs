# RPI 极限性能基准（宿主 / 宿主 + RPI Web / 宿主 + rpi-tui）

本目录提供可复现、零外部 PR 依赖的内存/吞吐基准脚本。基准在本机以独立 cgroup v2 叶子节点运行，与正在运行的 RPI 服务（默认 3030 端口）完全隔离。

## 内存口径说明

为了避免单一口径产生误导，报告同时给出两种口径：

1. **cgroup v2 精确物理内存（`memory.current` / `memory.stat` 的 `anon`）**
   - 由内核按 cgroup 精确记账，共享的二进制代码页只计算一次；
   - 同时记录 `anon`（进程私有匿名驻留页）、`file`（页缓存）、`pagetables`（页表）、`kernel_stack`、`slab`；
   - 基准监督进程（Python）放在 cgroup **外部**，不污染测量结果。
2. **进程树 RSS 总和（`VmRSS` 累加）**
   - 各进程 `VmRSS` 直接相加，共享代码页在每个进程中被重复计数；
   - 这是 `ps` / 普通进程监控面板最常报告的口径。

## 运行方法

依赖：
- Linux + cgroup v2，且 `memory` 控制器已委派给当前用户（通过环境变量 `RPI_BENCH_CGROUP_ROOT` 指定已委派的父 cgroup）。
- 编译好的 `rpi`、`rpi-web.so`、`rpi-tui` 二进制。

```bash
# 1. 宿主单独能力（独立 RPC 进程 vs 共享宿主 socket）
python3 scripts/rpi-perf/bench.py host \
  --rpi-bin /path/to/rpi \
  --levels 1,10,32,64,100

# 2. 宿主 + RPI Web（baseline 子进程模式 vs optimized 共享池模式）
python3 scripts/rpi-perf/bench.py web \
  --rpi-bin /path/to/rpi \
  --rpi-web-so /path/to/rpi-web.so \
  --levels 1,10,32,64,100

# 3. 宿主 + rpi-tui（每个 TUI 跑在独立 PTY 伪终端中，含真实渲染与键盘输入）
python3 scripts/rpi-perf/bench.py tui \
  --rpi-bin /path/to/rpi \
  --rpi-tui-bin /path/to/rpi-tui \
  --levels 1,10,32,64,100
```

结果默认写入 `./perf-results/`，可用 `--out-dir` 修改。

## 功能回归验证

`verify.py` 验证共享宿主开启后核心功能无回退：
- Web：项目列表、跨项目准入、创建/重命名/快照/克隆/幂等打开/删除会话；
- 模型端到端（加 `--with-model`）：`Xing4.1-Preview` 通过 bash 工具执行命令并正确返回结果、多会话并发互不串扰；
- `rpi-tui`：真实 PTY 中启动、输入提示词、收到模型真实回复、且不产生独立 RPC 子进程。

```bash
python3 scripts/rpi-perf/verify.py \
  --rpi-bin /path/to/rpi --rpi-web-so /path/to/rpi-web.so \
  --rpi-tui-bin /path/to/rpi-tui --with-model \
  --provider teleai --model Xing4.1-Preview
```
