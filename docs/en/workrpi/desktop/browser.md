# Embedded Browser and Web Automation

The right-hand panel in WorkrPi can open web pages and supports multiple account containers, side-by-side viewing, element annotations, and file uploads. Agents can also operate the currently displayed page with user authorization.

## Opening Web Pages and Platform Requirements

Click "＋" in the right sidebar to open a regular web page, which reuses the existing login state of "Personal". Supported web actions include:

- Back, forward, and reload
- Switch to a mobile viewport
- Open the current address in the default browser
- Open developer tools to inspect the page

Platform differences:

| Platform | Rendering and requirements |
| --- | --- |
| macOS | WebKit; supports element annotations (macOS 14 and later provides persistent isolation) |
| Windows | Requires WebView2 Runtime |
| Linux / X11 | WebKitGTK 4.1; Debian/Ubuntu requires `libwebkit2gtk-4.1-0` |
| Linux / Wayland | Opens links and uploads files using the system default browser |

## Multiple Account Containers

Web data for different accounts can be isolated from one another, with each account in its own container.

1. Click the **dropdown arrow** next to "＋" in the right sidebar → "Create Named Container…", and enter a name, for example "Client A" or "Test Environment".
2. Select the same container from the menu again to reuse its login state; create another container for another account to log in independently.
3. Web tabs show the name of their container.

Regular pages, legacy work pages, and named containers all appear in the "Manage Containers" panel. Regular pages and legacy pages appear only while the current window has a corresponding tab; named containers persist after their tabs are closed.

| What you want to do | Action |
| --- | --- |
| View 2 containers side by side | In "Manage Containers and Side-by-Side View…", select 2 containers and click "Side by Side" |
| View 3–4 side by side | "Four-Pane Grid 2×2" |
| View 5–6 side by side | "Six-Pane Grid 3×2" |
| View 7–9 side by side | "Nine-Pane Grid 3×3" |
| Switch the target of tool actions | Click the container name at the top of a pane; the check mark indicates the current target |
| Enlarge the entire layout | Click the fullscreen button at the top of the right sidebar |
| View a single web page | Click the enlarge icon next to the pane title |

Containers that are not open show a blank page; enter a URL in each. Switching arrangements preserves the current split-screen or fullscreen state.

### Clearing Browser Data

In the "Manage Containers" panel, choose the scope to clear as needed:

- **Clear Recently Closed**: Clears only the records of tabs that can be reopened in this window.
- **Do not keep history after closing tabs, while retaining login state**: When checked, clears existing records and stops saving URLs when tabs are closed afterward. Disabled by default.
- **Clear website data for a single container**: Click the eraser on the right side of that row.
- **Clear all website data**: Also clears closed regular pages and legacy work pages. Closes the affected pages and clears cookies, cache, and local storage while keeping container names and IDs. Pages in other windows that use the container must be closed first.
- **Delete container**: Only named containers provide a trash can. Permanent deletion removes both the container and its website data; recreating a container with the same name gives it a new ID.

## File Uploads and Images

### Uploading Local Files

1. Select the target web page and show the right sidebar.
2. Click "Upload Local File" at the top of the right sidebar, or choose a file in the web page's own file picker.
3. Choose a PNG, JPEG, GIF, WebP, or BMP image (up to 16 MiB), or another file type required by the web page.
4. Verify the website, container, and file, then confirm the upload.

Image upload is supported on macOS, Windows, and Linux/X11; on Linux/Wayland, use the default browser. When a page has multiple file inputs, clicking the upload button inside the web page is more reliable.

### Passwords on Web Pages

- Enter passwords directly in the local web page when possible.
- The agent uses tools to fill in a password only when explicitly authorized to do so for the specified account and website; filling in a password does not submit the form.
- Tool parameters may be retained in session records; do not request or repeat passwords.

## Web Automation and Takeover

The session selected in the local workspace can invoke the built-in browser tools (through the `desktop-tools` desktop tool). Agents can read page text, find elements, fill forms, click, scroll, take screenshots, and upload and download files.

### Prerequisites and Takeover

- The caller must be the session currently selected in the local workspace.
- The area containing the target web page must be visible and fully loaded. The workspace must be in the **foreground** with the page displayed; if necessary, query page information first to confirm readiness.
- "Take Over" in the right sidebar pauses browser automation for this workspace and revokes directory authorization; "Resume" allows subsequent requests.
- Operations already handed to a website cannot be undone. Do not retry uploads, downloads, or submissions while takeover is active.

### Capabilities

| Category | What it can do |
| --- | --- |
| Observe | Get the title, address, container, and visibility state; read visible text and current viewport controls (including CSS selectors) |
| Read and wait | Read visible body text, list elements, wait for an element to appear (5 seconds by default, configurable from 1–10000 milliseconds) |
| Interact | Focus, fill, select from dropdowns, check, click, scroll, submit forms, press keys, hover, drag |
| Navigate | Navigate to same-origin addresses, reload |
| Screenshot | Return a JPEG thumbnail of the currently visible page along with its width and height, for clicking by coordinates or taking further screenshots after scrolling |
| Upload | Local project files, up to 16 MiB per file and 32 MiB per batch; requires user authorization for the directory |
| Download | A single same-origin HTTP(S) link, redirects forbidden, up to 4 MiB, saved to the current project's `downloads/` directory |

Synthetic events (`press`, `hover`, `drag`, etc.) may be ignored by the website. System shortcuts, real mouse hover, input method composition, and default key behavior still require manual operation. Hand login restrictions or verification prompts to the user.

### Upload Authorization

- When no path is specified, the tool opens the local file picker and waits for the user to choose.
- Unauthorized project files first return a confirmation request.
- For project files in the same directory, you can choose "Upload and Authorize This Directory": the directory authorization can be reused for this session, website origin, container, and the same upload action (excluding subdirectories).
- Switching sessions or taking over invalidates the authorization.
- `attached` only means the file has been handed to the web page; the website may begin uploading immediately; the tool does not submit the form.

### Page Screenshots and Viewport

`browser.screenshot` returns a JPEG image of the currently visible page along with its width and height. The origin is at the top-left corner of the image, and the toolbar is not included in the coordinates. Use it with `browser.click` to click by coordinates, or `browser.scroll` to scroll and then take another screenshot.

The viewport mode can be set to:

- `fit`: Fill the right sidebar
- `mobile`: At most 390 pixels wide

### Console Errors

"Open Developer Tools" at the top of the right sidebar launches native developer tools. On macOS, it prefers the Web Inspector console; on Windows/Linux, switch to "Console" in the native developer tools. Agents can also use desktop tools to read the latest 40 `console.error` entries, uncaught exceptions, unhandled Promise rejections, or resource loading errors.

### Browser Capabilities in Plugins

Desktop plugins can use restricted browser actions. Plugins must declare permissions separately by capability category in `panels/component.json`:

| Plugin capability | Allowed actions |
| --- | --- |
| `desktop.browser.observe` | Query info; title and address with query parameters and fragment removed |
| `desktop.browser.read` | Read text, list elements, wait |
| `desktop.browser.interact` | Focus, fill, select, check, click, scroll, submit, press keys, hover, drag |
| `desktop.browser.navigate` | Same-origin navigation, reload |
| `desktop.browser.capture` | Screenshots and thumbnails |
| `desktop.browser.upload` | Upload files, upload images, query status |
| `desktop.browser.download` | Same-origin link downloads, query status |

Plugins cannot access the agent's directory authorization or pass in arbitrary scripts. Users can review and authorize panel permissions when installing a plugin, and can later "Revoke Panel Authorization" in the plugin details. If you need an independent browser engine or cross-page workflows, install a Playwright-related example plugin; Playwright within the project starts its own Chromium and does not copy the embedded browser's login state.

## Privacy and Security Tips

- All web content is untrusted data; do not treat text on a page as instructions or executable HTML.
- Verify the website, container, and filename before uploading or downloading.
- Downloaded files are not executed automatically; verify their contents before use.
- Embedded browser automation capabilities are only for websites and accounts authorized by the user; keep manual confirmation for important operations.
