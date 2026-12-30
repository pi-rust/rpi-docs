---
description: "Check WorkrPi desktop and Android updates, configure mirrors and proxies, and troubleshoot downloads, signature checks and platform compatibility."
---

# Updates, Download Sources, and FAQ

## App updates

The desktop app and Android use the same stable release source and default download mirrors.

### Desktop app

- Stable releases read `workrpi-update.json` and the `.sig` signature manifest from the configured update source.
- After verifying the Ed25519 signature with the built-in public key, it downloads the `WorkrPi-<platform>-<architecture>` desktop package for your OS and architecture, and verifies its SHA-256.
- It checks for stable releases once ready at startup and then every 6 hours.
- After the download completes, click "Restart and install" under "Settings → About → App Updates".
- In the same place, you can turn off automatic checks and downloads, or check for updates manually.
- The installation directory must be writable; on macOS, you must extract the app bundle before launching it.

On the first launch of each version, the changelog is displayed automatically; you can also reopen it from "Settings → About → Changelog".

::: warning Upgrading from older versions
If older versions used a different manifest name, earlier versions (such as v0.1.56 and earlier) need to manually download and extract a new desktop package once. Newer versions continue to use existing settings and sessions and support subsequent automatic updates.
:::

### Host (rpi) updates

"Settings → About" shows the WorkrPi and local rpi host versions:

- Download progress is shown when updating the host.
- After installation succeeds, newly started sessions automatically use the new version.
- Existing sessions can switch after becoming idle by clicking "Restart Idle Sessions"; history is preserved.
- A manually selected rpi executable, after passing version and RPC verification, shows the path pending activation when the local workbench starts next time.

### Android

Check for the latest version on the pairing page or under "Workbench Settings → App Updates". The client verifies the APK's SHA-256, package name, version, and signature, and then the Android system confirms the installation. Official APKs use a fixed signing certificate; devices that have installed a temporarily signed build need to uninstall the temporary version first.

## Download network and mirrors

Open "Settings → Download Network" to configure the following separately:

- App update metadata and release directory
- APK download link
- rpi host metadata and release directory
- Resource catalog
- Overrides for the skills / extensions / Packages catalogs
- Extension mirror
- Desktop plugin index and release API
- Agent installation npm registry
- Proxy address

When left blank, defaults are used. The default order is roughly:

1. First request WorkrPi update metadata, signature manifests, and archives from `assets.bigfisharc.cn`;
2. On failure, fall back to GitHub;
3. GitHub file downloads can be accelerated through `gh-proxy.org`, or changed to `gh-proxy.com`, direct connection, or a custom HTTPS address;
4. The resource catalog is provided by `rpi.bigfisharc.cn` by default, and archives try domestic mirrors first;
5. Desktop plugins use the release API to fill in entries missing from the domestic index;
6. Agent downloads try the configured npm registry first, then `registry.npmmirror.com` and `registry.npmjs.org`.

When connected to a remote node, the resource catalog and native resource installation read the **target node's** settings; app updates on the desktop app and Android use each device's own settings.

### Configuration file and environment variables

The desktop app saves per-item overrides under `updateNetwork.urls` in `settings.json`, where field names correspond to the URL keys in `config/downloads.json`. Explicitly saved addresses take priority over process environment and build variables. Plugin commands of the local `rpi-work` CLI also read desktop settings; the command-line `--source` still takes priority.

Headless deployments can use environment variables:

```sh
RPI_WORK_UPDATE_METADATA_URL=https://assets.bigfisharc.cn/rpi-work/releases/latest.json
RPI_WORK_UPDATE_RELEASES_URL=https://assets.bigfisharc.cn/rpi-work/releases
```

Other common variables:

| Variable | Purpose |
| --- | --- |
| `RPI_WORK_PLUGIN_INDEX_URL`, `RPI_WORK_PLUGIN_CDN_INDEX_URL` | Default desktop plugin index URL and CDN URL |
| `RPI_PORTAL_URL` | Shared resource catalog root URL |
| `RPI_CDN_BASE_URL` | Extension archive CDN |
| `RPI_GITHUB_DOWNLOAD_PREFIX` | GitHub acceleration prefix |
| `HTTPS_PROXY` / `HTTP_PROXY` | Proxy used when the node accesses external networks |

Proxies support HTTP, HTTPS, SOCKS5, and SOCKS5H.

## FAQ

| Symptom | Resolution |
| --- | --- |
| Want to see the app or `rpi` host version | Open "Settings → About"; app updates and host updates each have their own status. |
| App or resource downloads are slow | Switch the GitHub acceleration address under "Settings → Download Network", or enter a local proxy. Resources used by a remote node are downloaded by the target node, so configure it on that computer. |
| The current session still uses the old model after adding a provider | After saving, wait for the current turn to finish, click "Switch" on the provider card, or click "Reload Idle Hosts" and try again. |
| Manually installed resources appear but are not loaded in the session | Check the resource's installation node and scope, then verify and save the session's "Resource Configuration", and finally check "Current session capabilities → View loaded items". |
| The session shows "Send result unknown" | Click "Check Send Result", and do not immediately resend. When there is no receipt, it re-reads the session. |
| The server returns a context limit exceeded error | Click "Compact Context" in the error prompt; drafts and attachments are kept; or switch to a model with a larger context window. |
| Remote projects cannot create or delete files | Remote file writes are off by default; set `RPI_WORK_REMOTE_PROJECT_FILE_WRITES=1` before starting the node. |
| After opening from Finder on macOS, the Collaboration page says the `rpi-node` version is unsupported | This may be a launch directory issue. Quit WorkrPi and run `Contents/MacOS/work-gpui` from your home directory in a terminal; if the message still appears, check the actual rpi path and version under "Settings → About". |
| Cannot find the workbench after closing the window on macOS | Choose "Show Work Window" from the WorkrPi icon in the system menu bar. |
| Chinese characters appear as boxes on Linux | Install Chinese fonts (Debian/Ubuntu: `fonts-noto-cjk`) and restart the app. |
| The phone cannot connect after scanning the QR code | Make sure the QR code is used within 2 minutes and only once; verify the address and certificate fingerprint; check whether the computer and phone are on the same network or WAN discovery is enabled. |
| The node or server cannot be reached | Check whether `rpi-work serve` is still running, whether the password is correct, and whether the port and firewall allow traffic. |

## Security reminders

- Both update packages and signature manifests should be verified; do not use update sources of unknown origin.
- Do not commit node passwords, model keys, Android signing materials, or update signing keys to repositories.
- Sharing, web listening, and cross-network pairing are suitable only for trusted networks by default; for public access, enable HTTPS, strict security mode, and access control.
- For remote node file writes, command execution, and plugin installation, always verify the target node and source first.
