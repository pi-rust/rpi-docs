---
description: "Install and authorize WorkrPi plugins, open the usage panel, extract JSON fields, draft Git reviews and verify tools loaded in a session."
---

# Using desktop plugins

**For usage reports, click the chart icon on the left. To inspect project files, expand a local project. To use bundled tools with an agent, check what the current session loaded.** Desktop entries, panel permissions, and session resources control different parts of the experience.

This guide follows [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/tree/v0.1.71). Plugin versions and release channels are listed separately. On other versions, check the installation preview and the operations available in your workbench. Some plugin controls retain their Chinese labels.

| Goal | Where to start | How to verify |
| --- | --- | --- |
| [Check token usage and costs](#usage) | Far-left rail → column chart | A Token Usage tab opens on the right with node and model filters |
| [Extract a JSON field](#data) | Expand a local project → JSON / YAML Toolkit | The extracted value appears alongside the original input |
| [Prepare a Git review](#git) | Expand a local project → Git Change Review | An editable draft appears in the composer for you to send |
| [Use plugin commands or native tools](#session) | Type `/` in an empty composer or open current session capabilities | Select a template or find the extension in loaded items |
| [Ask the agent to open a panel](#agent) | Select the target session in the local workbench | The agent lists available panels and requests one. Check its tab on the right |

## Install, grant access, and locate entries {#install}

1. Open **Settings → Integrations → Resource Catalog → Discover Resources → Plugins**. Search by plugin ID and click **Install** to preview. If you already have the official `.tar`, select it directly via **Installed → Plugins → Import plugin TAR**.
2. Review the source, ID, version, compatibility, archive digest, native dependencies, and panel permissions. Choose **Trust and Install** or **Trust, Grant and Install** as appropriate. Native dependencies require the local rpi node. If a global resource is missing, match the name, version, and digest in the preview.
3. Follow the download, then check the installed version under **Installed → Plugins**. Open **Settings → Integrations → Plugin Management**. If the plugin is disabled, click **Enable**. Turn on **Show plugin** and expand **Entry settings** to check visibility and order.
4. Return to the workbench and select the node, project, or session required by the plugin. Device entries can open independently. Project and session entries require a corresponding selection. Actions marked `localOnly` require a local project.

Closing a right-hand tab closes only that panel. Turning off **Show plugin** hides the UI on this device and preserves settings, entry preferences, and slash commands. Select **Revoke all panel permissions** in plugin details to withdraw access. Reimport a trusted archive to grant access again. To remove a plugin, use **Go to uninstall** and verify its name. Check bundled global resources separately in the catalog.

## Check token usage and costs {#usage}

This example uses [Token Usage 1.2.2, stable](https://github.com/pi-rust/rpi-plugins/releases/tag/token-usage-v1.2.2). The plugin ID is `token-usage`. You need a node supporting incremental usage queries and a desktop build with plugin storage.

1. Check the five permissions in the preview. `desktop.usageNodes` lists available nodes, `desktop.queryUsageEntries` retrieves usage records, and `desktop.storage.get`, `desktop.storage.set`, and `desktop.storage.delete` manage the plugin's own cache.
2. Click the column chart on the far-left rail to open **Token 用量** on the right. The default `1h` covers the last hour. Choose `7d` for the last 168 hours. Start with all nodes and models, then narrow the filters.
3. Wait for synchronization and expand a session to inspect input, output, cache, request counts, and costs. Refresh to update the end time. A complete sync with no records shows `0`. Missing coverage with no records shows `—`. Hatching indicates incomplete coverage.

![Seven-day Token Usage dashboard showing trends, breakdown, models, and sessions](/images/plugins/token-usage-en.jpg)

The image uses [official plugin demo data](https://github.com/pi-rust/rpi-plugins/tree/token-usage-v1.2.2/plugins/token-usage/screenshots). See the [image license](/images/plugins/LICENSE.txt).

## Extract a JSON field {#data}

[JSON / YAML Toolkit 0.2.1](https://github.com/pi-rust/rpi-plugins/releases/tag/data-toolbox-v0.2.1-preview) is a preview. If it is absent from Discover Resources, download the matching TAR from that release and import it locally.

1. Expand a local project and open **JSON / YAML 工具箱**. Choose JSON for both input and output. Paste the following data and click **校验并处理** (validate and process).

```json
{"items":[{"name":"rpi"},{"name":"WorkrPi"}]}
```

2. Expand **结构与路径** (structure and paths), enter `/items/1/name`, and click **提取为 JSON** (extract as JSON). Array indexing starts at `0`, so expect `"WorkrPi"`. The original input and full output remain intact.
3. Validation and extraction run inside the panel. To ask the agent a question, click **准备提问** (prepare question), review the text, and click **写入草稿** (insert draft). This action uses `desktop.insertDraft`. By default, the draft references only format, node count, and byte count. Add a redacted example if needed and send it yourself.

## Prepare a review from Git changes {#git}

Use [Git Change Review 0.2.1 preview](https://github.com/pi-rust/rpi-plugins/releases/tag/git-workbench-v0.2.1-preview). Select a local Git project with visible changes and open the session that should receive the draft.

1. Open **Git 变更审查** from the project tree. Staged and unstaged edits to the same file appear separately. Choose the intended scope.
2. Select a path to inspect the diff. For large files click **继续读取差异** (continue reading). After all segments load, use **标记已读** (mark as read). Click **文件历史** to inspect file history.
3. Click **准备评审** (prepare review). Check branch, path, and scope, then click **核对并写入** (verify and insert). Review the draft in the composer. It includes a change summary without attaching the entire patch. Send it manually when ready.
4. If verification detects changes, click **刷新变更** (refresh changes) and reselect the file. Refreshing clears read markers. The panel does not stage, commit, or push changes.

## Use plugin commands and tools in an existing session {#session}

The [Review Workbench 0.1.2 manifest](https://github.com/pi-rust/rpi-plugins/blob/549e6ab6790ab93d375ec7870d65c0d35ed426e4/plugins/review-workbench/plugin.json) provides a template and bundled native resources without a standalone interactive tab.

| Goal | Action | Expected result |
| --- | --- | --- |
| Use the desktop template | Type `/` in an empty composer and select `/review-plan` | An editable review plan appears. Add the change scope and send it yourself |
| Use the native extension | Right-click the RPI session → Current session capabilities → Manage capabilities. Select `review-workbench-extension-0-1-2`, save, and wait for application | Verify the extension in **Show loaded items**, then run `/review-checklist` to see the checklist |
| Use bundled resources | Select `review-workbench-kit` as the main package or `review-workbench-checklist` as a skill as needed | Verify the package, skills, and tools. Check existing selections before changing the main package |

Configure project defaults for future sessions. Apply changes separately to existing sessions. Granting a panel file access does not add file tools to the agent. Enabling a tool for a session does not grant the panel access to it.

## Ask the agent to open a panel {#agent}

Select the target session in the local workbench. Check available actions under **Settings → Integrations → Tools & MCP → Desktop Tools**. Try this request in chat.

> List the available plugin panels. Open Token Usage if available. Otherwise check whether it is installed and has permission. Leave my settings unchanged.

The following are `desktop-tools` inputs. Each JSON object represents one tool call. Start with `capabilities` to check which actions are enabled.

```jsonl
{"action":"capabilities"}
{"action":"resources.list","arguments":{"kind":"plugin"}}
{"action":"plugins.panels"}
```

`resources.list` checks installation. `plugins.panels` lists right-hand tabs that can bind to the current context, with `plugin`, `panel`, `title`, `scope`, `selected`, and `closed`. Use the pair `token-usage` and `usage` below only if the list contains it. For any other panel, use the IDs returned by the workbench.

```jsonl
{"action":"plugins.permissions","arguments":{"id":"token-usage"}}
{"action":"plugins.open_panel","arguments":{"plugin":"token-usage","panel":"usage"}}
```

`open_requested` confirms the request reached the host. Inspect the tab and recheck `selected` in `plugins.panels`. Opening a panel does not automatically expose its controls or data to the agent. To call host capabilities from a panel, see the [developer example](./authoring.md#panel-call).

## Troubleshooting {#troubleshooting}

| Symptom | First check |
| --- | --- |
| Installed but no entry | Check enabled state, **Show plugin**, and **Entry settings**. Expand a local project or select a session. Template-only plugins have no panel listing |
| Text appears without interactive controls | Check host version, isolated web component, and permissions. macOS uses WKWebView, Windows uses WebView2, and Linux X11 uses WebKitGTK. The host may show fallback text if it cannot create the isolated view |
| Template works but a native command is missing | Check the execution node, extension version, and **Show loaded items**. Installed, pending, and loaded are separate states |
| `Open the calling session in the local workbench first` | Open and select the calling session in the local WorkrPi window. Ask the agent to query capabilities again |
| No reply after inserting a draft | Check the composer for the current project and session. Review and send the draft manually. `desktop.insertDraft` appends up to 4096 UTF-8 bytes per call |
| A test continues after closing the panel | Reopen the same plugin version in the same project and verify the task ID before retrying. [Project Tests](./catalog.md#project-runner) can run scripts that modify files or use the network |

[Plugin catalog and permissions](./catalog.md) · [Installation, updates, and CLI](./index.md) · [Project and session resources](/en/workrpi/desktop/resources) · [WorkrPi plugin specification](https://github.com/pi-rust/rpi-work/blob/v0.1.71/docs/guides/work-plugin-spec.md)
