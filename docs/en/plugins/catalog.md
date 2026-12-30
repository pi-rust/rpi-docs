---
title: "WorkrPi Desktop Plugin Catalog"
description: "Find WorkrPi plugins for Git reviews, project tests, token usage and scheduled jobs. Compare entry points, permissions and dependencies."
---

# Plugin Catalog

Start with [Using desktop plugins](./usage.md) to check token usage, extract a JSON field, prepare a Git review, or ask the agent to open a panel.

The `rpi-plugins` repository currently contains 20 desktop plugins. Most plugin READMEs indicate a 0.2.0 candidate/preview status; follow the version, permissions, and dependency descriptions on the install preview page. Icon and entry names follow the Chinese interface.

## Projects and Code

### project-runner — Project Tests {#project-runner}

Open "Project Tests" in the project tree, choose a check, and verify the actual command and directory in a system window; every run requires confirmation.

| Check | Scope |
| --- | --- |
| Git | Staged whitespace issues and conflict markers (excludes unstaged content and unit tests) |
| Cargo | `cargo test --locked --offline` in the project root |
| npm | `npm --offline test` in the project root |
| Python | `python3 -B -m unittest discover -v` |

- Permissions: `desktop.tasks.run`, `desktop.tasks.status`, `desktop.insertDraft`, `desktop.observeWorkspace`, `desktop.storage.get`, `desktop.storage.set`.
- Stores summaries of the most recent 10 checks per node and project (does not store log bodies), and supports comparison with the previous run of the same check; a single run is limited to 180 seconds, keeping the last 4 KiB each of stdout/stderr.
- On failure, you can filter logs and use "Prepare Diagnostics" to write a draft (references up to the last 800 characters, attempts to hide common secrets but does not guarantee complete redaction).
- Only use in trusted projects: test scripts can read and write local files and access the network.

### git-workbench — Git Change Review {#git-workbench}

Read-only review of Git status, diffs, and file history; can write review scope and grouped commit suggestions to a draft; does not modify the staging area, commit, or push.

- Permissions: four items (read Git status/diff/history, append drafts).
- Staged and unstaged changes are listed separately; large diffs are paginated by UTF-8 bytes, with a preview of about 256 KiB.
- After reading all fragments returned by the host, you can mark it as read; refresh is required after switching branches, staging, or external edits.
- "Prepare Review" generates an editable path/scope/diff summary (does not automatically attach patches), with a draft of at most 4096 bytes; verify the branch, paths, status, and staging scope before writing.
- "Prepare Grouped Commit Suggestions" supports up to 12 read entries; if any entry becomes invalid, the entire draft is not written.
- Requires WorkrPi 0.1.x (minimum 0.1.61).

### prompt-manager — Prompt Management {#prompt-manager}

Maintain prompt templates, variable substitution, favorites, and the last three versions of history in the current project.

- Permissions: four items; data is stored in plugin storage within 15 KiB per node and project.
- Template body and final draft are each at most 4096 UTF-8 bytes; at most 16 variables, which exist only in the current preview.
- On edit conflict, you can "Load latest template and keep edits as a new copy"; storage is not suitable for saving secrets.
- Unsaved edits are lost when closing or reloading; to clear templates before uninstalling, delete them in each project.

### file-compare — File and Directory Comparison {#file-compare}

Read-only comparison of files or directories at two project-relative paths, with three-way merge.

- Permissions: file listing, text reading, appending drafts, and local file saving.
- File mode: at most 256 KiB of UTF-8 content per side; directory mode: at most 300 entries per side, compared by relative path and digest.
- Three-way merge: line-based comparison of base/left/right (each at most 256 KiB), up to 100 conflicts; **saving replaces the left file**, so verify the digests of all three files and the native confirmation dialog before saving.
- The merge result can be saved only if it is at most 8192 bytes; after merging, running project tests is recommended.

### markdown-preview — Markdown Preview {#markdown-preview}

Preview, edit, and export Markdown documents in the project.

- Permissions: file name search, text reading, writing drafts, and local file saving.
- Only shows `.md`, `.mdown`, `.markdown`; supports outline, source view, headings/tables/quotes/task lists/code blocks.
- Raw HTML is displayed as text; it does not open web pages or download images; preview limit is 128 KiB.
- "Export Static HTML" includes only the body and styles; external links/images/original HTML remain text.
- **Saving replaces the entire original file**: back up first; preserves uniform LF or CRLF; when line endings are mixed, legacy CR is used, or content exceeds 8192 bytes, only preview and copy are available.

### data-toolbox — JSON / YAML Toolbox {#data-toolbox}

Validate, format, convert between JSON and YAML, and search and extract by JSON Pointer.

- Permissions: append drafts only; processing does not upload, write files, or persist input.
- Input limit 128 KiB, output 512 KiB, at most 48 levels and 10000 nodes.
- Supports indented JSON, compact JSON, and YAML (JSON_SCHEMA of js-yaml 4.3.0); rejects duplicate keys, anchors, merge keys, negative zero, non-finite numbers, and long numbers that may lose precision.
- Conversion only preserves parsed data values: comments, quoting style, and field order may change; do not overwrite the original file directly.
- Requires WorkrPi 0.1.x (minimum 0.1.61).

### project-knowledge — Project Knowledge Base {#project-knowledge}

Search the workspace on demand (no vector index), select citation lines, and generate question drafts with citations.

- Permissions: `desktop.files.search`, `desktop.files.read`, `desktop.insertDraft`.
- Keywords up to 256 bytes; host result limit 100 items; the panel filters Markdown, MDX, TXT, RST, and AsciiDoc.
- Select up to 5 citations, with a total draft size of 4096 bytes; re-check SHA-256 before writing and prompt if the original text has changed.
- After the original text moves, provide the new position only when the complete line matches uniquely in the same file; stop if the original text has changed or is duplicated.

### log-diagnostics — Log Diagnostics {#log-diagnostics}

Read a single UTF-8 log file in the project, filter errors/warnings, set a baseline, and retest.

- Permissions: `desktop.files.read`, `desktop.insertDraft`.
- A single file is at most 512 KiB and 50,000 lines; each displayed line is at most 500 characters.
- Common credential lines are hidden automatically, and processing stops when private key markers are detected; still use redacted samples.
- You can set a baseline to compare the number of matched lines; after manually enabling "Track Changes", the digest is checked every 3 seconds, up to 20 times; hiding the panel stops tracking.
- Drafts contain only statistics, not paths, filter terms, or raw content.

## External Systems

### api-client — API Debugging {#api-client}

Only supports public, unauthenticated HTTPS GET requests, verifying status codes and JSON fields.

- Permissions: `desktop.files.read`, `desktop.network.get`, `desktop.insertDraft`.
- URL path/query parameters can use <code v-pre>{{variables}}</code>, up to 16 variables, with values kept only in the current panel; do not put secrets in URLs.
- Up to 12 distinct JSON Pointer assertions; expected values are compared as JSON (the number `42` and the string `"42"` are different).
- Each request requires native local confirmation; project check configurations (`checks/*.json`) can be saved to reuse templates and expected values.
- Does not cover authentication, POST, or local endpoints; timeouts or rejections are not retried automatically.

### database-manager — SQLite Queries {#database-manager}

For SQLite databases in the project, inspect the schema and write read-only query drafts; executed in the session by the bundled skill `work-sqlite-read-v2`.

- Permissions: panel only `desktop.insertDraft`; the script requires Python 3.11+, and `read` and `bash` authorization in the session.
- Supports `.db`, `.sqlite`, `.sqlite3`; lists tables/views, columns, indexes, and foreign keys; `SELECT` / `WITH` parameterized queries (up to 32 parameters) and query plans.
- Read-only connection, rejecting symlinks, attached databases, extension loading, and write operations; at most 100 rows and 64 columns, long text truncated to 512 characters, and execution interrupted after 3 seconds.
- Operating on redacted copies is recommended; active WAL databases may involve shared-memory files. Only SQLite is supported.

### docker-manager — Docker Inspection {#docker-manager}

View service status, health checks, and logs in the local Docker Engine (Compose), executed by `work-compose-read-v2`.

- Permissions: panel `desktop.insertDraft`; the script requires Python 3.11+, `read`, and `bash`.
- Supports Docker Desktop / system sockets; when Colima is selected manually, uses `~/.colima/default/docker.sock`.
- Filters by Compose project name and root directory labels, up to 50 containers; multiple replicas require specifying the short container ID; GET only, does not restart or load project configuration.
- Details include status, health, restart count, OOM flag, and exit code; logs read the most recent 1–100 lines; request timeout is 15 seconds.
- Container labels can be forged; use only with trusted engines.

### ssh-manager — SSH Diagnostics {#ssh-manager}

Perform fixed read-only checks on authorized hosts, executed by `work-ssh-check-v2`.

- Permissions: panel `desktop.insertDraft`; the script requires Python 3.11+, `read`, and `bash`.
- Checks: `uname -sr`, `uptime`, `df -Pk /`, and optionally the `systemctl show` status of a single systemd service.
- Requires POSIX OpenSSH and default public keys or a local authentication agent; ignores SSH configuration and disables forwarding, passwords, and interactive authorization.
- Connection timeout 8 seconds, overall 20 seconds, output limit 4 KiB / 10 lines; stops immediately if the host key does not match or a failure occurs.
- No interactive terminal is provided, and services cannot be started or stopped.

### forge-review — Hosted Platform Review {#forge-review}

Read GitHub / GitLab Issues, PRs / MRs, and CI status, executed by `work-forge-read-v2`.

- Permissions: panel `desktop.insertDraft`; the script requires Python 3.11+, `read`, and `bash`.
- POSIX systems use the logged-in `gh` (github.com) or `glab` (gitlab.com); GET only, does not send reviews or remote changes.
- You can paste a standard HTTPS link to parse the form; PRs/MRs can specify a full head commit SHA; verify the branch and commit before and after reading, and stop if they change during the read.
- Each CLI request is limited to 20 seconds and 1 MiB; when a check is truncated, report the number of visible items and the total; keep an unknown status when pipeline versions do not match or are not visible.
- Requires authorization for the target repository; be aware of API rate limits.

### rpi-browser — Chromium Browser {#rpi-browser}

Use a local headless Chromium / Google Chrome process in the WorkrPi right panel to browse web pages, and authorize the current session to view or operate on demand.

- Preview version 0.4.0, requiring a WorkrPi build that includes `browser.toolbar`, the `desktop.chromium` panel, and `chromium.*` tools; the TAR does not include browser binaries.
- Platforms: macOS requires `/Applications/Chromium.app` or `Google Chrome.app`; Linux looks for `/usr/bin/chromium`, etc. (not verified on real hardware); Windows is not supported yet.
- Account profiles are stored in the `chromium-profiles` configuration directory; up to 9 accounts, supporting side-by-side preview (2–4 in two columns, 5–9 in three columns).
- "Authorize AI" offers "View only" or "Allow operations", valid only for the current document and expiring after 15 minutes of idle time; takeover, refresh, switching tabs, or closing the view invalidates the authorization.
- Attachments: up to 8 per batch, ≤16 MiB each, ≤32 MiB total; same-origin direct-link save up to 4 MiB; web pages are blocked from downloading on their own by default.
- Handle login, passwords, CAPTCHAs, payments, publishing, and deletion manually.

## Collaboration and Operations

### agent-group-chat — Agent Group Chat {#agent-group-chat}

Let multiple agents discuss the same question in a WorkrPi session, or connect to an existing `rpi-mess` shared room.

- Requires the node to install the `rpi-mess` global extension (current instructions use 0.1.1) and enable `agent-group-chat-extension-0-3-2` and `rpi-mess` in the resource configuration.
- Supports mentioning (`@critic`, etc.) to select participants for the round; shared rooms store messages in the Mess service and can be read and written across nodes.
- Requires a WorkrPi 0.1.38+ compatible version and rpi 0.36.0+.

### rpi-agent-flow — Agent Flow {#rpi-agent-flow}

Split a goal into multiple tasks, let independent agents inspect the project in parallel, and then have subsequent tasks summarize the report; supports plan review, manual task assignment, and dependencies.

- Access from the "Bot Collaboration Center" icon on the far left of the window; the project setup wizard offers scenarios such as software development, product iteration, code review, and content operations.
- Includes Bot workflow, planning (project overview/stages/dependencies), inbox and task reassignment, team grouping, knowledge retrospective, and other panels.
- 0.52.0 is an enhanced preview; some entries can be adjusted via "Settings → Integrations → Plugin Management → rpi-agent-flow → Bot Navigation".
- Dependencies are used as hints and do not block dispatch from other panels; every dispatch requires explicit confirmation.

### review-workbench — Review Workbench {#review-workbench}

Draft a code review plan in a session, or use the native extension to view the review checklist.

- The `/review-plan` command in the input box fills expected behavior, boundary conditions, and regression test requirements into the draft.
- After enabling the review Package, Skill, and `review-workbench-extension-0-1-2` in the local project's resource configuration, you can run `/review-checklist` in the session.
- Requires WorkrPi 0.1.38+ and a ready local rpi node.

### token-usage — Token Usage {#token-usage}

View Token usage, cache, cost trends, and session details for nodes and sessions.

- Requires WorkrPi desktop and nodes that support incremental usage queries and plugin storage.
- Permissions: `desktop.usageNodes`, `desktop.queryUsageEntries`, `desktop.storage.get`, `desktop.storage.set`, `desktop.storage.delete`, etc. (confirm during installation).
- Open it by clicking the bar-chart icon in the far-left icon bar of the window; the demo screenshots use fictional data.

### session-trace — Session Trace {#session-trace}

View native messages, model requests, and tool results of a session by turn, and correlate Langfuse Traces and Observations (sub-agents, parallel calls, elapsed time, Tokens, and costs).

- Requires WorkrPi 0.1.52 or a compatible version; remote nodes must also be upgraded.
- Create `langfuse-read.json` (`baseUrl`, `publicKey`, `secretKey`) in the data directory of the node that holds the session, and restrict file permissions; the panel reloads the configuration when reading.
- By default, matches the Langfuse `sessionId` by the WorkrPi session ID; mapping via `sessionIds` is available.
- Long content is shown as a preview with truncation hints.

### job-scheduler — Scheduled Tasks {#job-scheduler}

Open the project scheduled task panel from the far-left clock icon, configure tasks with fixed intervals, specific times, or Cron expressions, and view the most recent result.

- 0.2.x is a desktop preview version and requires WorkrPi and a node that support plugin interactive panels and `node.scheduler.*` capabilities; six scheduling capabilities must be authorized during installation.
- On the known WorkrPi 0.1.39, the panel opens but the node does not yet support `node.scheduler.list`, so new tasks are unavailable. Use it in a host with complete node scheduling capabilities.
- See `rpi-cron` below for the native command-line scheduler.

## rpi-cron

The native extension in `rpi-plugins/crates/rpi-cron` lets a foreground rpi process run local commands or send prompts on a schedule.

```sh
cargo build --locked -p rpi-cron
rpi --extension <path-to-dynamic-library> --cron
rpi --cron-list
rpi --cron-run=git-status
rpi --cron=/path/to/jobs.json
```

Example `.rpi/cron.json` configuration:

```json
{
  "jobs": [
    {
      "id": "weekday-digest",
      "schedule": { "type": "cron", "expression": "0 9 * * 1-5", "offset": "+08:00" },
      "action": { "type": "prompt", "text": "Read TODO.md and summarize the unfinished items.", "tools": ["read"] },
      "timeoutSeconds": 120
    },
    {
      "id": "git-status",
      "schedule": { "type": "every", "seconds": 300 },
      "action": { "type": "command", "argv": ["git", "status", "--short"] },
      "timeoutSeconds": 30
    }
  ]
}
```

| Setting | Meaning |
| --- | --- |
| `cron` | Five-field Cron (minute, hour, day, month, weekday); `offset` is a fixed UTC offset (default `+00:00`, no daylight saving time) |
| `every` | Repeats at a fixed number of seconds, counted from when the schedule state was first saved |
| `at` | Runs once at the RFC 3339 specified time |
| `prompt` | Uses the same rpi and local model configuration, launching an independent temporary session each time; disables extensions, skills, and project context; no tools by default, and built-in tools can be enabled with `tools`; `model` can be omitted |
| `command` | Executes directly with an argument array, running with the launching user's privileges |

- `enabled` defaults to `true`; `cwd` defaults to the project root; `timeoutSeconds` defaults to 1800 (1–86400).
- Up to 4 tasks run concurrently; the same task runs only once at a time; trigger points passed during execution are skipped.
- `catchUp` defaults to `true`: on restart, missed triggers are merged into one; set to `false` to skip them.
- State is saved in `<config-file-name>.state/` next to the configuration; each task keeps its most recent result, keeping the first 32 KiB each of stdout/stderr.
- After a crash, running tasks are marked `interrupted` and are not automatically rerun after restart; a normal stop cancels running tasks and terminates the process tree.
- The native entry point has been verified on rpi 0.36.0; host startup requires a valid model configuration, and `command` tasks themselves do not send model requests.

## Related Reading

- [Plugin Authoring and Release](./authoring.md)
- [WorkrPi Desktop Guide: Resources and Plugins](/en/workrpi/desktop/resources)
- [Plugin Repository Delivery Checklist](https://github.com/pi-rust/rpi-plugins/blob/main/docs/OFFICIAL_PLUGINS.md)
