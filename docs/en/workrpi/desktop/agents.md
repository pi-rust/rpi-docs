# Agents and ACP Backends

WorkrPi runs conversations with rpi (RPI) by default, and can also connect to other agents installed on the node: Claude, Codex, OpenCode, and Pi. They run through ACP (Agent Client Protocol).

## Choosing the default agent

Open "Settings → Agents → Default Agent" and choose the agent used for new conversations. The initial value is **RPI**.

- The selection is saved in the local desktop settings.
- After saving your preference, click `+` next to a project or send the first message from the project welcome page to create a conversation with the selected backend.
- The agent starts in that project directory; a project may also point to a separate Git worktree.
- Running sessions keep their persistent bindings; changing the default agent does not affect them.

You can also click the agent icon or model name at the bottom of the input box to do the following in the same panel:

- Search agents, models, and providers
- Click the icons on the left to preview different agents
- Click the gear icon to open the corresponding settings
- On the welcome page or for a connected agent, view the models and thinking levels it returns

When you select a different agent, you need to confirm the new conversation. Existing conversations and the default agent remain unchanged, and drafts are not sent automatically.

## Installed, not signed in, and available

The desktop app distinguishes three states:

| State | Meaning |
| --- | --- |
| Installed | The launcher was found |
| Not signed in | You need to sign in to the agent or configure a model first |
| Available | The connection test passed |

"Test connection" creates a blank ACP session in a temporary directory and does not send a prompt, so it cannot verify model quota or the actual inference service.

If the agent requires authentication, click "Sign in or configure models" in the input box, complete sign-in, and then test the connection again. The workbench keeps drafts, which you need to resend manually.

## One-click installation and manual installation

After connecting to the local workbench, click "One-click install" at the end of the row for an unavailable agent. WorkrPi uses the npm bundled with Node.js 22.19 or later to install the agent under `agents/` in the desktop configuration directory. It automatically re-detects once ACP initialization succeeds.

When connected to a remote node, expand "Installation instructions" in the agent's row and run the installation and sign-in commands on the remote machine.

| Backend | Install command | Entry point the node looks for |
| --- | --- | --- |
| Claude | `npm install -g @agentclientprotocol/claude-agent-acp` | `claude-agent-acp` |
| Codex | `npm install -g @agentclientprotocol/codex-acp` | `codex-acp` |
| OpenCode | Install according to the [official installation instructions](https://opencode.ai/docs/#install) | `opencode`, with `acp` passed automatically by WorkrPi |
| Pi | `npm install -g @earendil-works/pi-coding-agent pi-acp` | `pi-acp`, and `pi` must also be on the node's PATH |

You can also install globally with pnpm. Auto-detection searches managed installations, the node's PATH, `PNPM_HOME/bin`, and `PNPM_HOME` in that order.

After a manual installation, click "Re-detect agents" and then "Test connection". If the program is found in your terminal but not by the node:

1. Click the folder button in that row to manually choose the launcher; or
2. Restart WorkrPi or the node service from an environment that includes the updated PATH.

If you previously selected an invalid path, click "Restore auto-detection" first.

## Manually configuring launch commands

By default, the node looks up each backend's entry point in PATH. You can override this with environment variables set before starting the desktop app or the headless node:

| Backend | Binary variable | Arguments variable (JSON array of strings) |
| --- | --- | --- |
| Claude | `RPI_WORK_CLAUDE_ACP_BIN` | `RPI_WORK_CLAUDE_ACP_ARGS` |
| Codex | `RPI_WORK_CODEX_ACP_BIN` | `RPI_WORK_CODEX_ACP_ARGS` |
| OpenCode | `RPI_WORK_OPENCODE_ACP_BIN` | `RPI_WORK_OPENCODE_ACP_ARGS` |
| Pi | `RPI_WORK_PI_ACP_BIN` | `RPI_WORK_PI_ACP_ARGS` |

The program must be an absolute path, or a single name that resolves in a directory on the node host's PATH.

On Windows, after installing Claude, Codex, or Pi through npm, explicitly specify `node.exe` and the actual entry file in PowerShell:

```powershell
$node = (Get-Command node.exe -ErrorAction Stop).Source
$packages = npm root -g

$env:RPI_WORK_CLAUDE_ACP_BIN = $node
$env:RPI_WORK_CLAUDE_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages '@agentclientprotocol/claude-agent-acp/dist/index.js')) -Compress

$env:RPI_WORK_CODEX_ACP_BIN = $node
$env:RPI_WORK_CODEX_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages '@agentclientprotocol/codex-acp/dist/index.js')) -Compress

$env:RPI_WORK_PI_ACP_BIN = $node
$env:RPI_WORK_PI_ACP_ARGS = ConvertTo-Json -InputObject @((Join-Path $packages 'pi-acp/dist/index.js')) -Compress
$env:Path = "$(npm prefix -g);$env:Path"
```

Start WorkrPi or the node from the same PowerShell session so the process inherits these variables. When running the node as a system service, set them in the service's runtime environment and then restart the service.

## Pi sign-in and model sources

Pi uses a separate configuration by default:

- After clicking "Sign in", enter `/login` in the terminal.
- After clicking "Model configuration", you can enter `/model` to choose a model.

After installing Pi through WorkrPi, you can also choose a locally saved custom provider under "Pi model source" and click "Allow reuse":

- Providers with an API key, standard API, and model list are supported.
- OAuth, extra authentication headers, and a manually specified Pi launcher are not supported for reuse.
- Reuse only applies to **newly started** locally managed Pi processes; child processes may also inherit this environment variable.
- Click "Pi dedicated configuration" to stop providing the key to new processes; running sessions are not restarted automatically.

## ACP session rules

- The node sidecar file `<data>/rpc/agent-sessions.json` stores session bindings, summaries, and message events.
- Workbench session IDs and the session IDs returned by agents are stored separately.
- ACP processes are owned by the node workspace. Switching pages does not cancel a running prompt; stopping requires an explicit action.
- Deleting a session cleans up the local binding and its managed process, but does not delete the native history saved by the agent itself.
- ACP runs on the **node host**, not in the web or Android client. Remote access depends on the capabilities advertised by the node.
- ACP model and reasoning options come from the `configOptions` published by the agent, apply only to the current session, and are not written as RPI defaults.
- Resuming depends on the agent actually supporting load/resume; missing capabilities or failed resumption produce a clear error.
- Fork/Clone is not yet supported for ACP sessions, and RPI-equivalent resource installation, queues, compaction, native side-question limits, and multimodal capabilities are not guaranteed.
- Cancellation uses an ACP notification: prompts have a separate 10-minute deadline, while ordinary control requests time out after 30 seconds.

## Permissions and security

ACP agents are local CLIs running with the current user's privileges and are **not a security sandbox**. Switching the permission mode in `configOptions` may change the agent's permission policy; read each agent's own documentation. The workbench does not automatically select the permission-free mode, and it does not approve tools for connection tests.

After a node restart, checkpointed interrupted output is retained as history and marked as failed or interrupted; permission requests made during load/resume are canceled rather than automatically approved.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Works in the terminal but WorkrPi cannot detect it | Start WorkrPi/node from the same environment, or choose the launcher manually |
| On macOS, PATH only applies in the terminal | Run `/Applications/WorkrPi.app/Contents/MacOS/WorkrPi` in the terminal |
| "Installed" but "Not signed in" | Click "Sign in" or "Model configuration" in that agent's row, then test the connection again |
| Connection test succeeds but models are unavailable | The test only verifies the handshake; create an actual conversation to verify quota and models |
| Installing when prompted fails | Confirm Node.js 22.19+; for a remote node, install on the remote machine |
