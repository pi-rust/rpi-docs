---
description: "Install rpi-server on a development machine and connect with rpi --connect. Test authentication, SSH tunneling and event subscriptions from a second terminal."
---

# Remote sessions with rpi-server

To work on a development machine from your laptop, **install the `rpi-server` extension on the development machine and run `rpi --connect` on your laptop**. The project, model credentials, tools, and session files stay on the development machine. Commands and file operations run with the privileges of the account that started the server.

| Goal | Where to start |
| --- | --- |
| Chat, switch models, or inspect tools from another terminal | [Try two terminals](#quick-start), then add an [SSH tunnel](#ssh) for a second machine |
| Manage multiple child sessions inside an existing rpi session | [`rpc_server` and `rpc_client` tools](/en/extensions/packages/rpi-server#tools) |
| Stream events to an application or browser | [Choose TCP, WS, or WSS](/en/extensions/packages/rpi-server#transport) and [follow the JSON-RPC example](/en/extensions/packages/rpi-server#protocol) |
| Connect to a WorkrPi desktop workspace | See [WorkrPi collaboration and remote nodes](/en/workrpi/desktop/collaboration) for its separate node protocol |

## Try two terminals {#quick-start}

### 1. Prepare the project and model on the server

Open terminal A in the project directory where the agent should work. [Configure the model and credentials](/en/rpi/configuration) on this machine, then run the following commands.

```sh
rpi auth check
rpi install rpi-server --github pi-rust/rpi-extension --version 0.3.15
rpi --server --bind 127.0.0.1 --port 9800
```

`rpi --server` starts a headless session. The loaded `rpi-server` extension opens the listener at session start. With the default address and port, the last command is simply `rpi --server`. Running `rpi --mode rpc` alone reads commands from standard input.

Look for **TCP**, `127.0.0.1:9800`, and an automatically generated `token` in the startup output. Keep terminal A running and copy the token privately for the next step. A running process or a `ready` event alone does not confirm that the listener started. Anyone with the token can control sessions. Keep logs and screenshots private.

### 2. Connect from the client

Open interactive terminal B on the same machine. The client only needs rpi installed. This Bash example hides input and scopes the environment variable to a subshell so it disappears on exit.

```bash
(
  read -rs -p 'Server token: ' RPI_SERVER_TOKEN &&
  printf '\n' &&
  export RPI_SERVER_TOKEN &&
  rpi --connect 127.0.0.1:9800
)
```

`--connect` takes `host:port` and speaks TCP only. The client checks `--token` first, then `RPI_SERVER_TOKEN`, ignoring blank environment values. A token typed directly on the command line can appear in process listings or shell history.

The client authenticates, requests a new `rpi --mode rpc` child process, subscribes to events, and reads the initial state. It skips local model, extension, and session loading. Each new terminal connection requests a new child session.

### 3. Check the session and exit

1. Enter `/state` to refresh the model and thinking level, then `/tools` to see the tools enabled on the server. Neither command calls the model.
2. Enter “Reply with connected and do not call any tools.” A streamed reply confirms that the server can reach its model. This step uses the server's model quota.
3. Enter `/exit`. The client requests cleanup of its child session. Terminal A continues accepting connections. After other users disconnect, press `Ctrl+C` in terminal A to stop the service.

## Connect across machines over SSH {#ssh}

Start the listener on the development machine as in step 1, keeping `127.0.0.1:9800`. On the laptop, replace `devbox` with your SSH host alias or `user@host` and run the following command.

```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:19800:127.0.0.1:9800 devbox
```

Keep this SSH window open. In another laptop terminal, reuse the Bash example from step 2 with `rpi --connect 127.0.0.1:19800` as the last command. Enter the development machine's listener token. SSH forwards laptop port `19800` to port `9800` on the development machine. After exiting the remote session, press `Ctrl+C` in the SSH window to close the tunnel.

The TCP token provides authentication only. Setting `--bind` to `0.0.0.0` exposes plaintext traffic on every IPv4 interface. The tunnel lets you keep inbound port `9800` closed. For direct browser connections, see [WSS and certificates](/en/extensions/packages/rpi-server#tls).

## Remote terminal commands {#commands}

| Action | Effect |
| --- | --- |
| Text followed by `Enter` | Send a prompt and stream replies and tool events |
| `/state`, `/tools` | Refresh state, then display the active tools. Neither changes permissions |
| `/model <id>` | Switch to a model available on the server. Run `rpi --list-models` there to find model IDs |
| `/thinking <level>` | Set a thinking level such as `/thinking medium`. Supported levels depend on the model |
| `/abort` | Request cancellation and keep the session open. Completed operations remain in effect |
| `/help` | Show commands supported by this client |
| `/exit`, `/quit`, `/q` | Exit and request child session cleanup |
| `Ctrl+C` | Request cancellation while streaming or exit when idle with no dialog open |

The remote terminal lacks local session tree and resource commands such as `/tree`, `/fork`, `/switch`, `/export`, `/name`, and `/reload`. You cannot combine `--connect` with `--console`, `--mini`, or `--host`.

## Troubleshooting connections and sessions {#troubleshooting}

| Symptom | What to check |
| --- | --- |
| `No API key` or no listening address | Check model configuration and `rpi auth check` on the server. Verify the extension is installed for this account, extension loading is enabled, and rpi was restarted after installation |
| `Address already in use` or connection refused | Check the reported address. If the port is busy, use `--port 9899` and update the client or tunnel destination |
| `authentication required` or `invalid token` | Use the token from this launch. Check for a stale `--token` overriding the environment. Reconnect after a token mismatch |
| The port accepts connections but the terminal hangs | Use an interactive terminal and a TCP listener. `--connect` cannot speak WS, WSS, or HTTP |
| `/state` works but prompts get no reply | Check child process output, provider credentials, and network access on the server. If only older clients miss streamed text, check [message updates](/en/extensions/packages/rpi-server#events) |
| Reconnecting opens a new session | The previous child may still be running. Use [the session API](/en/extensions/packages/rpi-server#protocol) to call `list_sessions`, verify handles, and stop only the sessions you own. Events missed during disconnection are not replayed |
