---
description: "Use rpi-devflow for clarification, read-only planning, parallel delegation and verification. Check supported platforms, bundled extensions and session limitations."
---

# rpi-devflow Development Workflow

`rpi-devflow` is a collaborative development Agent package. Drawing on OpenMatrix's interactive questioning, task dependencies, and acceptance stages, it organizes development work into four stages:

1. **Clarify**: Discuss goals and acceptance criteria first, using `ask_user` from `rpi-ask-user` to confirm key decisions.
2. **Plan**: Enter read-only planning mode with `plan_mode_start` from `rpi-plan-mode`, investigate, then submit a Markdown plan with `plan_mode_complete`.
3. **Parallel execution**: Split tasks according to the plan and use `delegate_task` from `rpi-subagents` to run ready tasks in parallel whose write scopes do not overlap.
4. **Verify**: The parent Agent inspects the actual artifacts, runs applicable checks, and reports acceptance results item by item.

## Installation

```sh
rpi package install rpi-devflow --version 0.1.0
```

If the GitHub download times out, use the official mirror for this release.

```sh
rpi package install rpi-devflow --manifest https://assets.bigfisharc.cn/rpi-package/releases/rpi-devflow-v0.1.0/release.json
```

Archives with prebuilt extensions support Apple Silicon macOS (`aarch64-apple-darwin`) and Windows x64 (`x86_64-pc-windows-msvc`). Local build:

```sh
python3 scripts/build_package.py rpi-devflow --out dist/rpi-devflow
```

The local build directory can be served over HTTP, then pass `--manifest <URL>/release.json` to the install command.

## Usage

In a session with the package resources loaded, describe the development task in chat or use the package command:

```text
/om {"task":"Implement a feature and add missing tests"}
```

In WorkrPi, select the primary package `rpi-devflow` and the required extensions in "Resource Configuration" (`rpi-ask-user`, `rpi-plan-mode`, and `rpi-subagents` are included with the package), then start a new conversation and describe the task.

### When Using rpi 0.34.0

In this version, `rpi run package` uses a fixed resource configuration, and the host rejects switching toolsets for plan mode. Start a normal rpi session in the target project directory and load the installed package's extensions and instructions directly:

**macOS**

```sh
bundle="${RPI_CODING_AGENT_DIR:-$HOME/.rpi/agent}/packages/rpi-devflow"
rpi --local-only --no-skills --no-prompt-templates \
  --extensions-dir "$bundle/extensions" \
  --append-system-prompt "$(cat "$bundle/instructions/SYSTEM.md")" \
  --tools read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task
```

**Windows PowerShell**

```powershell
$agentDir = if ($env:RPI_CODING_AGENT_DIR) { $env:RPI_CODING_AGENT_DIR } else { Join-Path $HOME '.rpi/agent' }
$bundle = Join-Path $agentDir 'packages/rpi-devflow'
$instructions = Get-Content (Join-Path $bundle 'instructions/SYSTEM.md') -Raw -Encoding UTF8
rpi --local-only --no-skills --no-prompt-templates `
  --extensions-dir (Join-Path $bundle 'extensions') `
  --append-system-prompt $instructions `
  --tools 'read,bash,edit,write,docs,ask_user,plan_mode_start,plan_mode_complete,delegate_task'
```

For JSONL RPC, add `--mode rpc` to the startup command and use `prompt` to start the workflow; after receiving `ui_dialog_request`, send `ui_dialog_response` with the same `requestId`.

## Package Contents

```text
packages/rpi-devflow/
├── rpi-package.json
├── rpi-package.catalog.json
├── extensions.lock.json           # Exact versions and per-platform checksums for the three extensions
├── instructions/SYSTEM.md
└── commands/om.md
```

| Setting | Contents |
| --- | --- |
| Tools | `read`, `bash`, `edit`, `write`, `docs`, `ask_user`, `plan_mode_start`, `plan_mode_complete`, `delegate_task` |
| Bundled extensions | `rpi-ask-user`, `rpi-plan-mode`, `rpi-subagents` |
| Command | `om` (`task` string argument) |

## Notes

- `rpi-plan-mode` only allows `read`, `bash`, `docs`, and `plan_mode_complete`; `bash` is intended only for non-modifying inspection and is not a read-only sandbox.
- `delegate_task` creates a host-managed in-memory child session that shares the workspace and extension state with the parent session; it is not a filesystem sandbox. Parallel tasks must have explicit, non-overlapping file ownership.
- A child Agent's `status: "completed"` or exit code 0 does not mean the task passed acceptance; inspect artifacts, run verification commands, and handle `turnLimited`.
- Every delegation should be self-contained: goal, context, allowed scope, constraints, acceptance checks, and expected report.

## Related Reading

- [Extensions: Tasks, Planning, and Collaboration](/en/extensions/guides/agent-workflow)
- [Agent Package Packaging and Publishing](./authoring.md)
