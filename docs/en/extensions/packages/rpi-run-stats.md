# `rpi-run-stats` — Runtime Stats Panel

`rpi-run-stats` adds a line of live monitoring below the terminal's built-in Token / Cache / Context footer, showing runs, LLM requests, tool executions, output speed, time to first token, request latency, rolling TPM, error count, and cumulative cost. The panel is hidden by default at startup; enable it with `/stats on` or F8.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-run-stats` (Runtime Stats Panel) |
| Category | Terminal, UI & Service Entry Points |
| Official catalog version | `0.1.10` |
| Latest crates.io version | `0.1.10` |
| Source | [packages/rpi-run-stats](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-run-stats/README.md) · [crates.io](https://crates.io/crates/rpi-run-stats) |
| Installation (recommended) | `rpi install rpi-run-stats` |
| Installation (official repo / specific version) | `rpi install rpi-run-stats --github pi-rust/rpi-extension --version 0.1.10` |
| Official build platforms | 6: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-unknown-linux-musl`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Versions

| Metric | Value |
| --- | --- |
| Cumulative crates.io downloads | 243 |
| crates.io downloads (last 90 days) | 243 |
| GitHub Release platform archive downloads | 37 (`rpi-run-stats-v0.1.10`, 6 platform archives; manifest `rpi-extension.json` downloads 68) |
| Release published | 2026-12-04 |
| Snapshot date | 2026-12-20 |

> Download data comes from snapshots of the crates.io API and GitHub Releases API and changes as releases and usage continue. For live data, visit the crates.io page or GitHub Release page above.

## Key Capabilities and Displayed Metrics

| Metric | Symbol | Meaning |
| --- | --- | --- |
| Runs | `↻` | Number of Agent runs in the current session |
| LLM requests | `◇` | Number of provider requests |
| Tool executions | `⌘` | Number of tool executions actually started (including failed or aborted calls) |
| Output speed | `t/s` | Output tokens of the latest response ÷ total request time (including TTFT) |
| Time to first token | `◴` | Time from sending the request to the first non-empty text, thinking, or tool-call delta |
| Response latency | `◷` | Total duration of the latest request |
| Rolling TPM | `/m` | Sum of `usage.totalTokens` for requests completed in the last 60 seconds (falling back to input + output + cache read/write tokens when missing) |
| Errors / aborts | `!` | Shown only when non-zero; counted in the count group |
| Cumulative cost | `$` | Cumulative model cost for the current session (from `usage.cost.total`, hidden when pricing is unavailable) |

Example line:

```text
↻ 1 ◇ 3 ⌘ 2 │ 39t/s ◴ 2.4s ◷ 16.2s │ 319k/m
```

- Only the two group boundaries have separators; fields have no fixed-width padding; narrow terminals truncate the line without wrapping, while the chat and editor areas keep their full width.
- Before the first token, TTFT shows the seconds waited and refreshes every second; at 10 seconds it switches to a warning color, at 30 seconds to an error color, with a `…10s` waiting indicator also appearing. Long streaming responses do not trigger the waiting warning.
- It refreshes every second during streaming and updates immediately when a request completes or the mode changes; stats continue to be collected and the 60-second token window is maintained while the panel is hidden.
- Starting a new session resets the counters and timings but preserves the current visibility setting.

## Commands and Shortcuts

| Command / Key | Effect |
| --- | --- |
| `/stats on` | Show the monitoring panel |
| `/stats off` | Hide the panel but keep collecting stats |
| `/stats` or `/stats toggle` | Toggle panel visibility |
| `F8` | Toggle the monitoring display without submitting a command or modifying the draft; holding the key does not toggle repeatedly; F8 with modifiers is not captured |

macOS keyboards may require `Fn+F8`; `/stats on` is unaffected by function-key settings. The legacy `/stats position <position>` command explains the new fixed position, and the visibility preference applies only to the current process.

## Cost Display and Custom Model Pricing

The USD cumulative value comes from each response's `usage.cost.total`, which the host computes from token usage and model rates (input, output, cache read/write, and tiered pricing). When using a custom model, you can add `cost` to the model entry in `~/.rpi/agent/models.json` (or `$RPI_CODING_AGENT_DIR/models.json`):

```json
{
  "id": "your-model-id",
  "cost": {
    "input": 2,
    "output": 8,
    "cacheRead": 0.2,
    "cacheWrite": 2.5
  }
}
```

Example rates are in **USD per million tokens**. An explicit zero rate shows `$0.000`; when a model lacks pricing, the entire USD field is hidden, and switching to a priced model restores the cumulative cost display. Restart rpi after modifying the configuration.

## Compatibility and Implementation Notes

- Requires the host to provide `UiComponent` action 22 (the text component interface). Old hosts do not show the panel; in headless mode data is still collected but not displayed.
- Counters start when the extension loads and reset on a new session; history is not replayed.
- Colors use the optional `highlights` text update field; hosts that do not support highlights fall back to a plain-text compact line.
- The panel position is registered only once, and subsequent updates send text only; F8 stays registered through show/hide, and the component is cleaned up when the host unloads it.
- Local build: `cargo build --release -p rpi-run-stats`; install the cdylib for the target platform into `~/.rpi/agent/extensions` and restart; test with `cargo test -p rpi-run-stats`.

## Related Links

- [Extension guide: UI and services](/en/extensions/guides/frontends#rpi-run-stats)
- [rpi configuration and model pricing](/en/rpi/configuration)
- [rpi-tui terminal frontend](/en/extensions/packages/rpi-tui)
- [rpi-run-stats README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-run-stats/README.md)
- [rpi-run-stats source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-run-stats)
- [crates.io: rpi-run-stats](https://crates.io/crates/rpi-run-stats)
- [GitHub Release: rpi-run-stats-v0.1.10](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-run-stats-v0.1.10)
- [Extension Catalog](/en/extensions/catalog)

