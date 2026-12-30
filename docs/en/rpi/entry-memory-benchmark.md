---
description: "Reproduce rpi memory and concurrency measurements across terminal, Web and desktop clients using the same coding task. Check sampling limits and process scope."
---

# Entry Memory & Concurrency Benchmark Methodology

This document describes how to benchmark rpi ecosystem entries (and comparison
competitors) on **one real coding task** for memory, startup, concurrency, and
plugin overhead. It complements the repository's startup microbenchmarks,
session-history probes, and shared-Harness stress probes; it does not replace
them as version-regression tests.

## Scope

- **Question**: Under an identical coding task, how much memory does each entry
  actually use? Do multiple sessions scale linearly? How much overhead do
  plugins, host mode, and desktop GUIs add?
- **Non-goal**: This is not an official standard benchmark and does not
  represent every real-world codebase. Results are reproducible observations
  for a fixed model, task, machine, and binary version.
- **Relationship to official benchmarks**: `scripts/bench.sh`,
  `scripts/bench-vs-pi.mjs`, `scripts/bench-session-history.py`, and
  `scripts/bench-shared-host.py` measure startup, history loading, and the
  internal execution substrate. This method adds end-to-end, multi-entry
  coverage with real tool loops.

## Fixed Task

The main task uses a synthetic self-authored fixture `shop_tdd`, not a test
suite shipped with the rpi repository:

- Project: `shop/store.py`, `shop/cart.py`;
- Tests: `tests/test_shop_spec.py`, 5 pytest tests;
- The model reads code, runs the test suite, fixes all bugs, and must not edit
  the tests;
- Independent verification: `<pyenv>/python -m pytest -q tests/test_shop_spec.py`.

The long-context task generates 8 bundles of about 400 KB each
(`bundles/bundle_XX.txt`), with a `SPECIAL_MARKER_BUNDLE_XX=XYZx987` marker at
the end of each file. The first 4 rounds read the files; the last 2 rounds
recall all 8 markers without reading new files. Verification checks how many
markers are recalled correctly.

A fixed task ensures every entry faces the same code, tests, prompt, and
objective acceptance criteria.

## Fixed Variables

| Variable | Value |
|---|---|
| Model | `teleai/Xing4.1-Preview` |
| Thinking | `low` |
| Default plugin state | No extensions (isolated agent dir with provider config only) |
| Plugin comparison | Same 9 `~/.rpi/agent/extensions/*.so`; web entry also requires `rpi-web.so` |
| Concurrency | 1 / 2 / 4 sessions or processes running the same task simultaneously |
| Main rounds | 3 rounds per entry; report median and min–max range |
| Isolation | Fresh agent directory, project copy, and cgroup v2 leaf per round |
| Display server | Xvfb runs outside the measured cgroup |

## Measurement Definitions

| Metric | Definition |
|---|---|
| Peak RSS | Max summed `VmRSS` of the whole process tree (entry + children + tool subprocesses) over 200ms samples; includes shared libraries and file mappings, so GUI runtimes appear larger |
| Peak Anon | Max summed `RssAnon` of the same tree; private anonymous memory, the best proxy for real heap growth |
| cgroup peak | Kernel `memory.peak` of the dedicated cgroup v2 leaf; includes anon + file cache, the strict upper bound for the whole tree |
| Idle RSS | Median steady-state RSS of a persistent entry after startup (last 30% of samples); N/A for one-shot entries |
| Ready | Time until the entry is usable: RPC `ready`, HTTP health 200, TUI first frame, desktop window, Rune service, etc.; always record the exact method |
| Verification | External pytest or marker recall check; never rely on model self-report |

**Interpretation note**: cgroup peak can exceed summed RSS because file pages
are counted in the cgroup; use Anon to judge true heap growth. Desktop RSS is
inflated by Vulkan/X11/font file mappings and should not be read as heap usage.

## Entry Matrix and Drivers

| Entry | Driver |
|---|---|
| `rpi --webserver` | HTTP API session creation and prompt; `rpi-web.so` is loaded because the entry requires it |
| `rpi --mode rpc` | JSONL RPC `prompt`, wait for `agent_settled` |
| `rpi -p` | One-shot print mode; no ready state |
| `rpi --native-tui` | PTY driver, first frame readiness |
| `rpi --host <area> --mode rpc` | Shared persistent `__rpi_local_host` + N lightweight clients; used for host-gain tests |
| `WorkrPi rpi-work serve` | Headless node HTTP API; multiple sessions share one node |
| `WorkrPi Desktop` | GUI + `--rpi-work-local-service` + `host-supervisor` + `rpi __rpi_local_host`; single session via GUI input, concurrency via N `rpi --host` RPC clients attached to the desktop's own host |
| `pi 1.11` | Node 22 RPC; pi does not emit `ready`, so readiness is the first `get_state` response |
| `opencode CLI` | `opencode run --auto --dir <proj> --variant low -m teleai/Xing4.1-Preview` |
| `OpenCode (Rune)` | Rust/GPUI desktop + bundled `opencode-cli serve --service`, driven by the v2 HTTP API |

## Known Traps

1. **pi readiness and tool count**: pi does not emit an rpi-style `ready` event,
   and `get_state` does not expose `activeTools`. Use the first `get_state`
   response as readiness; built-ins come from `--help` (read/bash/edit/write).
2. **WorkrPi Desktop path length**: keep GUI working directories short so
   `local-host-v1/area-*/rpc.sock` stays below the Unix socket 108-byte limit.
   Long paths can silently break `host-supervisor` and prevent the GUI from
   sending a new session.
3. **opencode CLI environment isolation**: parallel processes sharing
   `XDG_DATA_HOME` collide on SQLite locks; give each episode separate
   `XDG_DATA_HOME/CACHE/STATE`. In offline environments provide a local `rg`
   shim so opencode does not stall downloading ripgrep.
4. **opencode CLI occasional long-conversation spike**: a short task is usually
   around 600 MiB RSS, but longer output/conversation paths can produce ~1 GB
   GC sawtooth peaks. Report multi-round medians and document occasional peaks.
5. **OpenCode Rune service discovery**: the GUI's bundled
   `opencode-cli serve --service` writes connection info to
   `state/opencode/service.json`; `/api/model` may become ready slightly later,
   so poll it.
6. **cgroup file pages**: cgroup peak often exceeds summed RSS under
   concurrency or desktop workloads due to pytest caches, GPU/Vulkan/font file
   pages. Do not infer heap growth from cgroup alone.
7. **rpi TUI subprocess variance**: whether the model forks bash tool
   subprocesses changes process-tree RSS; median plus range is more reliable
   than a single absolute value.

## Interpretation Boundaries

- This is a **synthetic task** end-to-end comparison for unified, objective,
  reproducible entry-level profiling; it is not an official standard benchmark
  or a proxy for every real codebase.
- Model tool paths vary, so single-round fluctuations are normal; the main
  table uses 3-round medians, while single-round concurrency/plugin results
  must be labelled as such.
- Competitor versions change quickly; every report must record binary
  versions, model, thinking level, plugin mode, and measurement date.
- The executable runner, fixtures, and result schema live in the main `pi-rust`
  repository under `scripts/bench-entries/`; historical reports and screenshots
  are archived in the `rpi-benchmarks` repository.

## Related measurements {#host-comparison}

To compare separate RPC processes with a shared host, see the [Host, Web and TUI benchmark materials](https://github.com/pi-rust/rpi-docs/tree/main/docs/rpi/host-web-tui-perf-optimization) (Chinese). The Linux measurements report cgroup memory and process-tree RSS separately. Compare runs that use the same metric and platform.
