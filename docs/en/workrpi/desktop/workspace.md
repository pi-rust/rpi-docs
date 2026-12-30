---
description: "Navigate WorkrPi projects, sessions and tabs. Manage drafts, attachments, queued messages, approvals, notifications and background operation."
---

# Desktop Workspace

This page covers the parts of WorkrPi Desktop you use most often day to day: projects and nodes, sessions, tabs, search, drafts and queues, approvals, notifications, and background operation.

## Projects and Nodes

The title bar shows "Projects / Sessions". When connected to a remote node or viewing multiple nodes at once, the node name also appears before projects; in a narrow window, hover over a session name to see its full path.

| Action | Location and result |
| --- | --- |
| Add a project or node | Click "＋" next to the "Projects" heading. The "＋" on a project row starts a new conversation. |
| Adjust the sidebar | Click "⋯" next to the "Projects" heading to switch layout and session sorting. |
| Expand a project | When expanded, shows the project's first 5 sessions, with an option to show more; sort by recently updated or recently created. |
| Project default resources | Right-click a project → "Project Default Resources" to set the main package, skills, and extensions used by new sessions in that project. |
| Hide project on this device | Right-click a project → "Hide Project on This Device". Restore it later from "Hidden & Archived". |
| Remove project from node | Right-click a project → "Remove Project from Node". The project disappears from all devices connected to that node, but the directory, files, and session history are kept; re-adding the same directory restores it. |

Running sessions still appear under "Recent" even when their project is expanded. Other sessions already in the project tree are hidden from "Recent"; "Pinned" and "Needs Attention" are always grouped separately.

## Session Tabs and Navigation

- **Open sessions in new tabs**: Enable "Settings → General → Open Sessions in New Tabs". Once enabled, switching sessions keeps the current tab, and opening the same session again switches back to its existing tab. You can also hold `⌘` (use `Ctrl` on Windows/Linux) and click a session in the sidebar, or right-click a session and press `T`.
- **Tab management**: Right-click a session tab to create a new tab, rename the session, or close the current tab, other tabs, tabs to the right, or all tabs. Closing a tab does not delete the session.
- **Common shortcuts**: `⌘T` / `Ctrl+T` creates a new session tab; `⌘W` / `Ctrl+W` closes the current tab; `Ctrl+Tab` and `Ctrl+Shift+Tab` cycle between tabs.
- **Global search**: `⌘K` / `Ctrl+K` searches project names and session titles on connected nodes; type `>` to search actions only.
- **Find in conversation**: `⌘F` / `Ctrl+F` searches loaded messages; when earlier messages exist, click "Search All History", or select "Include Tool Output". `Enter` and `Shift+Enter` move between results.
- **Quick open**: `⌘P` / `Ctrl+P` opens a file by name; `⌘⇧F` / `Ctrl+Shift+F` searches for text within a project.
- **Settings**: The gear icon in the lower-left corner, or `⌘,` / `Ctrl+,`. In a narrow window, click "Browse Categories".
- **Other**: `⌘N` starts a new session in the current project, `⌘B` toggles the sidebar, and `⌘⇧B` toggles the browser panel. `Esc` closes the narrow drawer.

## Session Management

Right-click a session in the left sidebar, or click "⋯" next to the current session title:

| Action | Description |
| --- | --- |
| Current session capabilities | View loaded skills, tools, and extensions, or open "Manage Capabilities" to modify this session's resources. |
| Copy session ID / link | The link requires web access to be enabled on the node and requires you to be logged in. |
| View usage | View token and cost statistics for the current session. |
| Stop | Running sessions can be stopped at any time; queued messages return to drafts. |
| Approval | When waiting for approval, jump directly to the corresponding request. |
| Rename, pin | Takes effect immediately and is saved to the node. |
| Archive / restore | Archiving syncs to all devices connected to that node; restore from "Hidden & Archived" at the bottom of the left sidebar. |
| Delete permanently | Requires a separate confirmation; once deleted, the session record on the node cannot be recovered. |

The "Needs Attention" group lists sessions awaiting approval, waiting for your reply, or with unread failure results. Opening a failed session clears its reminder; sessions awaiting approval or a reply remain until the request finishes.

## Context and Usage

Click "Context" below the input bar to view:

- The current project and execution node
- The model and thinking level
- Turns, pending messages, and context usage
- Missing execution permissions

Below the input bar, real-time statistics for the current or most recent turn are also shown: input (including cache read/write), output, cache read percentage, context usage, context window, utilization, and elapsed time. Estimated values are marked with an approximation symbol `≈`, and missing data is shown as `—`.

## Drafts, Attachments, and References

Drafts are stored locally by node, project, and session:

- Message text, image and file attachments, project file references, inline feedback, and web annotations are all restored.
- A new conversation has its own project-level draft.
- Remote nodes without a stable identity keep drafts only in the current window.
- Attachments are saved as copies at the time they are added. If the original file changes, the attachment remains the old copy; remove the old attachment and add it again.
- If the local attachment cache is corrupted, click "Remove Invalid Attachments" and add them again.

In the input box:

- Enter `@` to select a project file reference; `@directory/` filters to a directory.
- Click "＋" to choose attachments, or drag files in directly or paste screenshots.
- When pasted plain text reaches 24 KiB, it is automatically converted to `pasted-text.txt`. When typed body text reaches the same threshold, you can click "Convert Body to Attachment" below the input box; you can also select part of the text, right-click, and choose "Convert Selected Text to Attachment".
- The local node reads larger attachments through file references, up to 24 MiB.
- The attachment threshold presets can be adjusted under "Settings → General → Chat → Long Text to Attachment Threshold", or by setting `pasteTextAttachmentKiB` to 1 through 32 in advanced editing.

Image messages support PNG, JPEG, WebP, GIF first-frame, and BMP previews; click an image to zoom, pan, and switch between images in the same group.

## Follow-up Message Queue

While a task is running, "Follow-ups" above the input box shows the status of each message.

| What you want to do | Action and result |
| --- | --- |
| Wait for the current task to finish before sending | Press `Enter`. Plain text shows "Queued on Node". |
| Add to the current task | Click the up arrow next to a queued message to send it immediately. Text attachments are sent along with it; for local sessions, copies of images and binary attachments are stored under `attachments/` in the app data directory, and the current task receives absolute paths. Images in remote sessions still wait for the next turn. |
| Prioritize for the next turn | Click the play icon. |
| Edit or remove | Click the pencil to put the message back into the draft, or click the × to remove it. |
| Stop | Click the square "Stop (Esc)" button in the input bar, or press `Esc` in the conversation. |

Messages with attachments, waiting for configuration, or preceded by local messages first enter "Pending Locally", with up to 8 per session. After switching sessions, they still wait for the original session to become idle. Once the node confirms, the message moves into the conversation area and shows "Sent · Waiting for Processing".

After switching sessions or restarting, messages marked "Local · Needs Verification" are paused. First check the history, node queue, and model, then decide for each message whether to send it with priority, return it to the draft, or remove it. If "Send Result Unknown" appears, click "Check Send Result" to query the receipt read-only; it will not resend the message.

## Questions, Approvals, and Error Recovery {#questions-approvals-and-error-recovery}

- **Question card**: Options are listed directly above the input box; select one and click "Submit Answer". When free-form input is supported, click "Other Answer". Question-and-answer records stored by the node appear in the message area, where you can copy the answer or expand "Call Details".
- **Approval card**: Shown separately above the input box while waiting for the node to close the approval. Multiple-choice or text questions can be submitted through "Edit Answer".
- **Error messages**: Actions are offered based on the error type, such as "Compact Context", "Switch Model", "Edit Credentials", "Reconnect", "Check Session Resources", or "Reload Session".
- **Automatic compaction**: Native rpi sessions check context usage before a task starts and after a tool returns. Thresholds and retained amounts can be adjusted through `compaction.enabled`, `compaction.reserveTokens`, and `compaction.keepRecentTokens` in rpi's `settings.json`, then reopen the session. Compaction does not delete the original history text.
- **Side questions**: After loading the `rpi-btw` extension, enter `/btw question` to ask a read-only side question while the main task is running; `/btw cancel` stops it.

## Help Session and Temporary Project

Click the "Use Help" question mark next to "New Conversation" to create a regular rpi session locally for asking how to use WorkrPi.

- You can use "Temporary Project", another folder, or the current project.
- Change the default directory under "Settings → General → Temporary Conversation Directory".
- You can upload screenshots and files, copy replies, stop the run, and adjust the thinking level.
- When this session is selected, enabled desktop tools are available.
- History sessions and the shared folder are kept; you can continue, archive, or delete them from the sidebar.

## Notifications and Background Operation

Under "Settings → Notifications → Session Completion and Approval Notifications", enable in-app or system notifications. Clicking an in-app notification jumps to the corresponding session; background notifications report only status and do not include titles, message bodies, or approval details. macOS requires system notification permission, and Linux requires a notification service and `notify-send`.

| Scenario | Behavior |
| --- | --- |
| Minimize to tray when closing the window | Enabled by default on Windows and macOS. After clicking "×", tasks continue running in the background. When this option is disabled, closing the last window checks for unsaved files before quitting. |
| Restore from tray | On macOS, choose "Show Work Window" from the menu bar; on Windows, click the tray icon; on Linux, restore from the taskbar or window switcher. |
| Background mode | Enter via "Settings → General → Background Mode". Keeps the local node and tasks running without remote access. After enabling "Allow WorkrPi Connections", you can restore access by scanning a QR code with your phone. |
| Quit the app | macOS: `⌘Q`; Windows: "Quit WorkrPi" in the tray menu. Quitting stops tasks owned by the local node. |

## Appearance and Settings File

- Edit `settings.json` directly under "Settings → General"; valid changes take effect automatically.
- Appearance supports avatars, information density, fonts, tool grouping (group summary or expanded), code wrapping, and theme import/export.
- `messageWidth` can be `narrow` (560 px), `standard` (720), `wide` (960), or `full`.
- Theme JSON must have a unique ID; version 2 supports conversation and code font sizes and line height. Built-in themes include `codex`, `paper`, `ocean`, `graphite`, and `reddit`, and you can also define themes in `customThemes`.
- User and assistant avatars are disabled by default; you can enable the rpi logo separately or choose PNG, JPEG, GIF, or WebP, saved as a 128×128 cropped image.

## Storage Locations

A fresh installation uses `~/.rpi/workrpi/` (on Windows, `%USERPROFILE%\.rpi\workrpi\`):

| Directory | Contents |
| --- | --- |
| `config/` | Settings, connections, drafts, reading positions, and plugins |
| `data/node/` | Project and session registry, resource copies, and shared configuration |
| `runtime/` | Managed rpi host versions and selection |
| `cache/updates/` | Update downloads and temporary files |

Upgrades keep using the old directories: on macOS, `~/Library/Application Support/rpi-work/`; on Windows, `%LOCALAPPDATA%\rpi-work`; on Linux, the XDG configuration and data directories. To migrate everything as a whole, set the absolute path `RPI_WORK_HOME` consistently before starting the desktop app, CLI, and node; `RPI_WORK_CONFIG_DIR` and `RPI_WORK_DATA_DIR` can override this further.

## Next Steps

- [Files, Git, and Review](./files-git.md)
- [Resources, Extensions, and Plugins](./resources.md)
- [Embedded Browser](./browser.md)
- [Models and Providers](./models.md)
- [Agents and ACP Backends](./agents.md)
