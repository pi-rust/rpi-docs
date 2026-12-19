# Collaboration and Remote Nodes

A WorkrPi node stores projects, sessions, and history. The desktop app can use the local node or connect to another computer; when a phone connects to the same node, it sees the same projects, sessions, and tasks.

## Three ways to access this computer

On the computer providing the service, open "Settings → Collaboration":

1. Click "Enable Local Collaboration", prepare `rpi-node` as prompted, and restart the app.
2. Turn on "Allow WorkrPi connections".
3. To enable LAN discovery, turn on "LAN Discovery".
4. View this computer's address and certificate fingerprint under "Addresses & Certificates".

| Entry point | Default port | Purpose |
| --- | --- | --- |
| Remote collaboration | `13031` | Desktop clients and the CLI connect to the node |
| Web access (rpi-web) | `13032` | Open the current session in a browser |
| Authorized HTTPS | `13033` | Phones or desktops connect through a one-time QR code |

When there is no shared preference yet, remote collaboration and web access are both off by default. The three entry points are independent: turning off one only affects that entry point's authorization and connections, while local tasks can continue to run.

::: tip Pausing and disabling
Pausing "Allow WorkrPi connections" ends external collaboration sign-ins and subscriptions; confirming "Disable Local Collaboration" also revokes all external network bindings and turns off collaboration auto-start. Local tasks and the web toggle remain as they are. After re-enabling, you need to scan the QR code or sign in again.
:::

## Connecting to another computer from the desktop

Under "Settings → Collaboration → Connect to Another Computer", you can choose:

- Nearby nodes (the target computer must have "LAN Discovery" enabled)
- Enter an address
- Recent connections
- Connect from a QR code image

You can also specify a node directly from the command line:

```sh
task desktop -- --connect http://127.0.0.1:13031
```

When sign-in is required, provide `RPI_WORK_PASSWORD` through an environment variable or `.env.local`. When two-factor authentication is enabled, you can provide the one-time code via `RPI_WORK_VERIFICATION_CODE`.

The nearby list only shows nodes on the same LAN that have announcements enabled and pass identity checks. Discovery only provides candidate addresses; after selecting one, the app still probes the node's identity, protocol, and health status.

Right-click a remote node in the left sidebar, or click "⋯" on the node row:

- **Disconnect**: keeps the recent connection record.
- **Remove node**: removes it from the sidebar and recent connections; this also works while the node is offline or disconnected. Saved passwords, remote data, projects, and running tasks are all kept.

## One-time QR authorization

1. On the computer providing the service, open the Collaboration home page and click "Show This Computer's QR Code".
2. Scan it with the WorkrPi mobile app, or import the QR code image into the desktop app under "Connect to Another Computer → Connect from a QR Code Image".
3. Verify the computer information, then choose:
   - **Confirm binding and sign in**: binds the device and signs in (supports automatic reconnection across networks).
   - **Authorize and open**: direct connection only, for this sign-in.
4. The QR code is valid for two minutes and can be used only once. After it expires, click "Regenerate QR Code".

The client first verifies the TLS certificate fingerprint and node identity, then exchanges it for a short-lived ticket. The authorized HTTPS entry point uses `13033` by default; in multi-NIC or forwarding environments, you can use `RPI_WORK_APP_TLS_PUBLIC_URL` to specify an HTTPS address reachable from the phone.

## Shared password and two-factor authentication

Set or change the password under "Settings → Collaboration → Sign-in & Security → Shared Password":

- The desktop app, mobile app, and web share this password.
- Changes take effect immediately after saving; existing sign-ins and unused QR authorizations are invalidated.
- The mobile sign-in account is `work`.
- When you need to verify the certificate, check the app sign-in certificate fingerprint under "Addresses & Certificates" on the computer.

### Two-factor authentication (2FA)

1. Turn on the "Two-factor authentication (2FA)" switch; if no QR code is shown, click "Generate Binding QR Code".
2. Scan the code with an authenticator app (TOTP apps such as Bitwarden Authenticator are supported), then enter the 6-digit one-time code and save.
3. After that, signing in with a password on the desktop app or mobile app requires the current code from the authenticator.

If the QR code cannot be scanned, you can click "Copy Setup Key" to add it manually (TOTP, SHA-1, 6 digits, 30 seconds), or "Copy Configuration Link" to import `otpauth://`. To replace the authenticator, click "Rebind"; the old authenticator stops working immediately.

One-time QR authorization is not restricted by 2FA; the standalone browser entry point uses its own sign-in settings.

## Strict security mode

Turn on "Strict security mode" under "Settings → Collaboration → Sign-in & Security", then fully quit and reopen WorkrPi.

When enabled:

- This computer provides WorkrPi clients with an HTTPS entry point protected by a self-signed certificate.
- When the desktop app connects to other nodes, HTTPS sign-in and real-time subscriptions must match the verified SHA-256 certificate fingerprint; system CA trust cannot substitute for the fingerprint.
- If the certificate does not match, the connection terminates before sending the password or authorization ticket.
- "Nearby nodes" discovery is unavailable; use an authorized QR code or the shared password to sign in.
- The command-line `--connect` option can provide the full fingerprint via `RPI_WORK_NODE_CERT_SHA256`.

## Cross-network connections

1. On the computer providing the service, open "Settings → Collaboration → WAN Discovery", turn on "Allow cross-network pairing and automatic reconnection", and restart as prompted.
2. Complete a one-time QR pairing between the phone and the computer.
3. The phone stores a device key (Android uses system secure storage). After switching Wi-Fi or mobile networks, open the computer from "Recent connections" to reconnect automatically and renew sign-in.
4. Under "WAN Discovery → Manage Bindings" on the computer, you can view bound devices and revoke individual ones by binding ID. "Forget node" on the phone only clears local records on the phone.

The default pairing entry point is `wss://rpi-net.bigfisharc.cn/workrpi/v1/bridge`. For a self-hosted service, set the following before starting the desktop app:

```sh
RPI_WORK_PAIR_BRIDGE_URL=wss://your-bridge.example/workrpi/v1/bridge
```

### Controlled route configuration

Configure `remoteAccess` in `settings.json` under "Settings → General → Advanced Editor" to customize cross-network entry points:

```json
{
  "remoteAccess": {
    "enabled": true,
    "discoverable": true,
    "routes": [
      {"mode": "p2p", "url": "wss://new.example/mesh"},
      {"mode": "p2p", "url": "udp://backup.example:11010"},
      {"mode": "relay", "url": "tcp://relay.example:11010"}
    ]
  }
}
```

- `routes` are ordered by initial dialing order and support 1 to 8 distinct addresses.
- `p2p` only performs hole punching, `relay` only relays, and `auto` lets EasyTier choose the path.
- Supports `wss://`, or `tcp://` and `udp://` with a port.
- Legacy fields `relay`, `privatePeer`, and `officialRelay` are still read; remove them when switching to `routes`.
- When changing domains, it is recommended to put the new entry point first while keeping the old one, and to remove the old address after the phone has reconnected once.

### Device isolation

Roaming enables device isolation by default:

- The phone only makes service connections to the bound node's virtual address `10.201.17.2` and the app TLS port; other inbound, outbound, and subnet-forwarding traffic is dropped by default.
- The node only allows service connections to its own app TLS port and does not forward phone traffic to other devices or the LAN.
- If the `rpi-node` extension does not declare the `isolation = app-tls-only-v1` capability, the desktop app disables EasyTier; direct connections or connections through a standalone pairing service still work.
- Update the desktop app, `rpi-node`, and every Android phone together, then reconnect.

## Accessing from a browser

Under "Settings → Collaboration → Browser Access":

1. Save the shared password.
2. Turn on "Allow browser to send messages" as needed (off by default).
3. Install or enable the `rpi-web` extension, set the port, and turn on web access.
4. Edit "Web trusted domains" (ports optional, comma-separated); domains are used only for browser access.

After signing in to rpi-web in the browser, you can choose a session already open on the desktop and continue the conversation. Sleeping sessions must first be opened on the desktop. Text sent from the browser is limited to 16 KiB, and desktop replies are visible through the same event stream. Closing the browser or disabling rpi-web does not stop desktop sessions.

### Related configuration

| Environment variable | Purpose |
| --- | --- |
| `RPI_WORK_HTTP_BIND`, `RPI_WORK_HTTP_PORT` | Remote collaboration listen address and port, default `0.0.0.0:13031` |
| `RPI_WORK_HTTP_PASSWORD` | Node sign-in password; falls back to `RPI_HTTP_PASSWORD` when unset |
| `RPI_WORK_HTTP_PUBLIC_URL`, `RPI_WORK_HTTP_ALLOWED_HOSTS` | Public origin and additional allowed hosts |
| `RPI_WORK_HTTP_BIND=127.0.0.1` | Recommended explicit loopback binding for local-only use |
| `RPI_WORK_WEB_ALLOW_PROMPTS=1` | Startup default when "Allow browser to send messages" has not been saved |
| `RPI_WORK_REMOTE_PROJECT_FILE_WRITES=1` | Allow authenticated remote endpoints to modify project files; off by default |
| `RPI_WORK_APP_TLS_PORT`, `RPI_WORK_APP_TLS_PUBLIC_URL` | App TLS listen port and external HTTPS address |

For public deployments, use an HTTPS same-origin entry point and a reverse proxy, and restrict source networks. Plaintext HTTP is suitable only for trusted networks.

## Running in the background

Under "Settings → General → Background Mode":

- Click "Enter Background" directly to keep the local node and tasks running without enabling remote access.
- After enabling "Allow WorkrPi connections", you can scan the one-time QR code from your phone.
- After enabling web access, you can choose "Open Web and Enter Background".
- On macOS, restore the window from the menu bar; on Windows, click the tray icon; on Linux, restore from the taskbar or window switcher.

## Security checklist

- Do not commit node passwords, model keys, or certificate private keys to repositories or share them publicly.
- One-time QR codes are short-lived credentials; do not screenshot them publicly or reuse them.
- For public access, enable strict security mode, a shared password, and two-factor authentication, and restrict access at the router or reverse proxy layer.
- To revoke a lost device: revoke it by binding ID under "WAN Discovery → Manage Bindings" on the computer, then change the shared password.
- Remote file writes are off by default; enable them only when you trust the client and the network.
