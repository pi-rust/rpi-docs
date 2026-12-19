# Mobile Guide

WorkrPi Mobile (Android / iOS) connects to a WorkrPi node to view and continue projects, sessions, and tasks on that node. The mobile app does not run agents directly; tasks always execute on the computer or server node.

## Get and install

- **Android**: Download `WorkrPi-android-arm64.apk` from [GitHub Releases](https://github.com/pi-rust/rpi-work/releases/latest). Official APKs have a fixed signing certificate; devices that have installed a temporarily signed build need to uninstall the old version first. The new package name `com.pirust.rpiwork.mobile` can coexist with the old Android client. Eligible Android ARM64 devices can check for, download, and install stable releases under "Workbench Settings → App Updates".
- **iOS**: Use the Ad Hoc IPA exported by the repository's **WorkrPi iOS signed IPA** workflow, which must be installed on registered devices; development builds require Xcode and signing. See the [Mobile build instructions](https://github.com/pi-rust/rpi-work/blob/main/apps/work-mobile/README.zh-CN.md) for details.

## Connecting to your computer

First, on the computer, open "Settings → Collaboration", enable local collaboration, and turn on "Allow WorkrPi connections". See [Collaboration and Remote Nodes](./desktop/collaboration.md) for details.

### Scan to connect (recommended)

1. On the computer's Collaboration home page, click "Show This Computer's QR Code".
2. On your phone, tap "Open Camera" or "Choose from Gallery" to scan the QR code.
3. Verify the target address and computer information.
4. Choose "Confirm binding and sign in" (supports automatic reconnection across networks) or "Authorize and open" (direct connection only).

Each QR code can be used only once and is valid for two minutes.

### Sign in with password

1. Select the computer from recent connections or nearby nodes, or tap "Sign in with Password".
2. Enter the address and shared password (account `work`, no username needed). If you enter only an IP, the HTTPS port `13033` is used by default.
3. If two-factor authentication is enabled on the node, a 6-digit one-time code field appears after password verification.

On first sign-in, if the system cannot verify the self-signed certificate, the phone shows the first two groups of the certificate fingerprint. Compare them with the app sign-in fingerprint under "Settings → Collaboration → Sign-in & Security → Addresses & Certificates" on the computer; once they match, tap "Match and Sign In".

### Nearby nodes and recent connections

- After "LAN Discovery" is enabled on the computer, the phone sees nearby nodes on the same LAN.
- "Recent connections" are stored locally. You can open cached session data from recent connections and view the last synced content while offline.

## New conversations, models, and thinking levels

1. Open the sidebar from the top left to filter sessions by project or search session titles.
2. Create projects and sessions here.
3. On the welcome page, tap the RPI icon or model name in the input box to open the model panel:
   - Browse agents on the left and select models with the checkmarks on the right.
   - Search by agent, provider, model ID, or name.
   - Tap or drag the slider at the bottom to adjust the thinking level; the panel stays open and closes when you tap outside.
4. The session is created on the first send, and the model and thinking level are verified in order. If verification fails, the draft is kept.

Model and thinking level selections follow the node and project's new-conversation draft. Manual changes in RPI sessions also update the node defaults; existing sessions keep their own selections. New sessions can be set to follow the node or use a local override.

### Other agents

RPI is the default. To use another agent provided by the node (such as Claude or Codex), tap the agent icon and confirm the new conversation. The mobile app verifies the binding and keeps unsent drafts. Models and options for other agents are returned after connecting and apply only to that session. These agents are installed and configured on the computer node under "Settings → Agents".

## Drafts and attachments

- Drafts (text, images, and text files) are stored in app storage keyed by the remembered node, project, and session; saving is triggered when the app enters the background.
- After reopening a session, you can see the draft indicator. After a send confirmation or queue operation, submitted content is cleared, while content typed afterward is kept.
- When the result is unknown, check the history and queue first before deciding whether to retry. Drafts are not resent automatically.
- Tap the paperclip to choose files on the welcome page, or open the attachment panel in a session. Tap a thumbnail or filename to preview it, copy text, or remove it.
- Long-press to paste files, images, or text; images or text files can be sent separately.
- Each message supports up to 4 PNG / JPEG images (depending on session capabilities); when sending, images may be scaled proportionally and converted to PNG to meet the limits of 1 MiB per image, 2 MiB total, and 2000 pixels on the longest side. Drafts keep the original images.
- Messages and UTF-8 text attachments share a 32 KiB limit.

## Follow-up messages and recovery

While a task is running, the input box shows a send button when there is content or an attachment and a stop button when it is empty.

| What you want to do | Mobile action |
| --- | --- |
| Queue plain text | Tap "Add to Message Queue". |
| Add to the current task | Tap "Send Now" next to plain text; it is handed to the current task after the node confirms withdrawal. A tool that is already running may finish first. |
| Prioritize for the next turn | Tap "Next-turn priority" for a local message. |
| Attachment present or earlier local messages exist | Tap "Save locally and send when idle"; at most 8 local follow-up messages per session. |
| Review after restart | When you see "Paused on this device — please review", check the history, queue, and model first, then choose "Next turn", "Put back in input box", or remove. |
| Send result unknown | Tap "Back to Review". Only tap "Send Anyway" after confirming it was not delivered. |

The computer processes accepted messages independently. The phone refreshes the queue when unlocked; on Android, adding a follow-up message to an active session requests a foreground service for up to 30 minutes, and the notification does not contain message content; on iOS, the system determines background time. Nothing is delivered after you leave the session or the queue finishes.

### Offline and reconnection

- On startup, cached projects and sessions are read and nearby nodes are searched for. Credentials are stored in system secure storage.
- During reconnection, the welcome page shows that it is connecting or updating sessions; within a session, it shows that it is loading messages or filling in missed events.
- Disconnecting does not stop tasks on the computer.
- For up to 5 minutes after switching apps, the phone can respond to the computer's WebSocket ping when the system allows, and buffer up to 1024 events or 4 MiB of event frames. After returning to the app, it first checks access permissions, state, and connection, then displays buffered messages.
- If authorization expires or certificate verification fails, retries pause until you sign in again or verify the certificate.
- Paired Android devices prefer the last successful route and, if needed, try a backup path after about half a second; both paths verify the same certificate.
- "Connection Diagnostics" shows the route, protocol, service version, latency, elapsed time, and failure reason.

## Goal mode

When the session loads `rpi-goal` and the node supports reading goal state:

- When there is an incomplete goal, a Goal bar appears above the input box, between the follow-up message queue and the input box.
- Tap the title to read the goal and notes.
- Pause, resume, edit, or clear the goal from the bar. Editing opens a separate dialog and keeps drafts and attachments.
- Replacing the goal restarts the timer, keeps the token budget, and resets the turn and time limits.
- Goal notifications show "Started", "Continuing", "Auto-continue", or "Status update".

## Tablet and multi-pane layout

| Available logical width | Layout |
| --- | --- |
| Below 720 | Session drawer; files and Git use separate pages |
| 720 and above | Resizable, collapsible sidebar with session tabs that have independent drafts |
| 1000 and above | The folder button opens a resizable right sidebar for files and Git changes, where files or line numbers can be referenced in drafts |

Right-click, long-press, or the row menu opens more actions; hovering over a message or file allows copying or referencing.

## Files and Git changes

- View project files and Git changes in the right sidebar or the Files page.
- Reference files or line numbers in drafts.
- Expand or maximize code, switch between unified and side-by-side diffs, and copy the full patch.
- Adding a project: tap the folder icon with a plus sign next to the computer → "Add Existing Folder", then browse from the default projects directory or enter a path; "New Project" creates an empty directory in the default location.
- Hidden projects are hidden only on this device; restore them from "Projects hidden on this device". Removing from the node affects all devices.
- Archived sessions sync to other devices. Permanent deletion requires confirmation and deletes the node record and the corresponding local cache.

## Settings and preferences

- Search settings: theme, accent color, avatar, timestamps, font, spacing, width, line numbers, and context display.
- Notifications: completion, failure, and approval alerts can be configured separately; system notification permission must be granted manually. System sounds, vibration, and suspension rules still apply.
- Offline storage: manage node caches; view version and updates under "About".
- Project resources: new sessions use the resources configured for the project. Modifying an existing session requires waiting until it is idle. You can select installed Packages, skills, extensions, instructions, and tool permissions. Resources must be installed on the desktop first.
- Session menu: status, usage, approvals, stop, branch, pin, icon, and unread state. Other completed sessions show as unread until opened; stopping returns queued text to the draft.
- Session links require the node to have web access enabled and require sign-in.

## Replies and tools

Once a compatible native session is connected, the mobile app registers read-only mobile reply instructions and two tools (`app-docs` and `app-tools`). When the phone is offline, the node can still continue normal work, and queued messages keep the client binding.

HTTP(S) links open in the system browser. Local network images in assistant replies can be fetched directly from the displayed address by tapping "Load LAN Image"; HTTP(S) bitmaps on private IPv4 addresses with ports are supported, without following redirects. Other external images show alternative text.

## Mobile capability boundaries

- The mobile app handles viewing, conversation, queueing, approvals, and read-only/lightweight file operations; **native agents, ACP backends, and resource installation all run on the node**.
- For resource installation, extension configuration, agent installation, and desktop plugin panels, return to the desktop app.
- Cross-network connections require the computer and pairing service to be available; after a certificate change, you must verify again and scan a new QR code.
