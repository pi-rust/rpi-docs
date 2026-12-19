# Files, Git, and Review

The "Files" and "Changes" panels on the right side of WorkrPi let you browse projects, edit text, inspect Git diffs, and commit code. Agents can also open files, jump to line numbers, or add annotations in the same panels.

## Files Panel

Click "Files" in the right sidebar to open the current project's file tree. When connected to a remote node, you see the project files on that computer.

| What you want to do | Action |
| --- | --- |
| Open a file | Click a file, or enter `@` in a session to reference a project file. |
| Create / paste | Right-click a directory or the project title → create a file, create a directory, or paste a file copied within the same project. |
| Move a file | Right-click a file and choose "Cut File", then go to another directory in the same project and choose "Paste File". A successful paste moves the file. |
| Copy path / view changes | Right-click a file → copy the path, view changes, or add a file reference to the current session draft. |
| Rename / delete | Use the right-click file actions. Handle unsaved edits before renaming or deleting; deleting shows a confirmation prompt. |
| Search files | `⌘P` / `Ctrl+P` opens a file by name; `⌘⇧F` / `Ctrl+Shift+F` searches project text, or right-click a directory and choose "Find in This Directory". |
| Locate a file | The tab menu for an open file lets you locate it in the tree or close the tab. |

### Editing and Preview

- Right-click source code to copy, paste, find in file, and jump to a specified line.
- Markdown and HTML can switch between "Preview" and "Source".
- Markdown preview supports relative-path images within the project and public HTTP(S) images; click a thumbnail to enlarge it. Loading a network image exposes the request address and client IP to the image server.
- When you have write permission, press `⌘S` / `Ctrl+S` to save.
- Opening a text search result jumps to the matching line.
- Both the file tree and the changes list let you open a single file's commit history or compare the current working tree with the last commit.

### Unsaved Edits

Before disconnecting a node, WorkrPi checks that node's unsaved files; before quitting the app or restarting to install an update, it checks all windows. You can choose:

- Save All
- Discard Changes
- Cancel

If saving fails, the window and unsaved changes are kept. On macOS, hiding the window does not show this prompt.

::: tip Remote project file writes
When connected through remote collaboration, the node by default only allows the desktop app to save existing text files (up to 1 MiB). To create, copy, rename, and delete remote project files, set `RPI_WORK_REMOTE_PROJECT_FILE_WRITES=1` before starting the node and enable remote collaboration. The desktop app shows available write actions based on the capabilities reported by the node.
:::

## Changes and Git

View the Git working tree under "Changes" in the right sidebar:

- Switch between staged and unstaged diffs separately.
- When the panel is open, local file changes refresh automatically; remote projects refresh periodically.
- The selection is retained while the current file still has changes.
- In local projects, right-click files to stage or unstage them individually; partially staged files show a dash.
- Right-click a diff line to jump to the current source or add an annotation; annotations are sent to the agent with your next message.
- Both the file tree and the changes list provide commit history and comparison with the last commit.

### Commit and Push

For local projects, open the action panel from the Git icon in the upper-right corner of "Changes". If the toolbar does not show Git quick actions, confirm that they are enabled under "Settings → General → Quick Access".

1. Stage the files to commit.
2. Click the sparkle icon to draft a commit message from the **staged diff** using the current or default model.
3. Edit the commit message.
4. Choose "Commit Staged Changes" or "Commit and Push".

Push uses the upstream configured for the current branch. If the local commit succeeded but the push was not confirmed, use the up arrow to retry only the push; it will not create a duplicate commit.

## Reviewing the Working Tree

- Click "Run Review" to review the current working tree.
- Choosing "Separate Session" creates a new review conversation and preserves the original session's draft.
- You can also review in the current session; assistant replies and tool activity appear in the conversation area.

For a more complete review plan, checklist, or Git change review interface, install the official desktop plugins [Git Workbench](/en/plugins/catalog#git-workbench) or [Review Workbench](/en/plugins/catalog#review-workbench). You can also use the [rpi-lens](/en/extensions/packages/rpi-lens) extension directly to run whitelisted diff checks, Cargo check, formatting, and Clippy in a session.

## Common Shortcuts

| Action | macOS | Windows / Linux |
| --- | --- | --- |
| Open by file name | `⌘P` | `Ctrl+P` |
| Search text within project | `⌘⇧F` | `Ctrl+Shift+F` |
| Save file | `⌘S` | `Ctrl+S` |
| Global search for projects and actions | `⌘K` | `Ctrl+K` |
| Find in conversation | `⌘F` | `Ctrl+F` |
