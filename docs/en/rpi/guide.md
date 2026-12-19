# Terminal Usage Guide

This page covers day-to-day use of rpi: command-line options, the interactive interface, slash commands, session operations, built-in tools, project resources, and themes.

## Launch Modes

| Command | Description |
| --- | --- |
| `rpi` | Default TUI. Uses the extension UI when `rpi-tui` is installed, otherwise falls back to the built-in TUI |
| `rpi --console` | Line-by-line chat without depending on the TUI; enters the console even when `rpi-tui` is installed |
| `rpi "question"` | Starts interactive mode with the question as the first message |
| `rpi -p "question"` | One-shot run, prints output and exits |
| `rpi --mode json -p "question"` | One-shot run that outputs a JSON event stream |
| `rpi --mode rpc` | Runs as JSONL RPC for program-driven control |
| `rpi --mini -p "question"` | One-off run using an in-memory session with no persistence |
| `rpi @file "question"` | Puts file contents into the first message |
| `rpi --server` / `rpi --connect` | Headless server and remote TUI, see [Remote Mode](./remote.md) |

## Common Global Options

```text
--provider <name>              Specify the Provider name
--model <pattern>              Model ID; supports provider/model and thinking suffix
--api-key <key>                Override credentials for this run
--base-url <url>               Override the model endpoint
--timeout <seconds>            Total LLM request timeout (default 600)
--stream-idle-timeout <sec>    Max wait between streaming response bytes (default 300, 0 disables)
--thinking <level>             Standard levels or native levels declared by the model
--console                      Line-by-line chat
--print, -p                    One-shot run and exit
--mode text|json|rpc           Output mode
--continue, -c                 Continue the most recent session
--resume, -r                   Choose a past session
--session <id|path>            Resume a saved session
--session-id <id>              Use an exact session ID, creating it if it does not exist
--fork <id|path>               Create a new session from history
--session-dir <dir>            Specify the session directory
--name, -n <name>              Session display name
--tools <list>                 Only allow the specified tools
--exclude-tools <list>         Disable the specified tools
--no-tools                     Disable all tools
--no-builtin-tools             Disable built-in tools (read/bash/edit/write/docs)
--no-skills                    Skip skill discovery
--no-prompt-templates          Skip prompt template discovery
--no-context-files             Skip AGENTS.md / CLAUDE.md discovery
--no-extensions                Disable extension loading
--extensions-dir <dir>         Also scan an extension directory
--package-only / --project-only Load only current project resources, excluding global resources
--list-models [search]         List available models (with optional fuzzy search)
--offline                      Disable network checks at startup
--export <file>                Export a JSONL session as HTML
--tui-mode <mode>              TUI buffer: regular or fullscreen
--system-prompt <text|file>    Replace the default system prompt
--append-system-prompt <text>  Append to the system prompt (repeatable)
--debug-system-prompt          Print each resolved system prompt section to stderr
--verbose                      Show startup warnings
--no-themes                    Disable theme directory discovery and extension themes
```

When looking up a session by name, exact session IDs match first; an ID prefix or filename fragment must match exactly one session, otherwise pass the exact path. Relative paths are resolved against the launch directory. `--session` files must be inside the configured session directory; `--fork` can read files outside that directory.

## Interactive Interface

### Startup and Context

After installing `rpi-tui`, `Context` on the startup page lists the system prompt and project instruction file paths that actually loaded:

- `SYSTEM.md`, `APPEND_SYSTEM.md`
- `AGENTS.md`, `CLAUDE.md`

Project-level `SYSTEM.md` and `APPEND_SYSTEM.md` take precedence over global files of the same name. When no files are loaded, the startup page omits `Context`. Set `quietStartup: true` to hide the startup resource list.

`/context` shows the full current resource list in a temporary panel; type to filter, use ↑/↓ to browse, and press `Esc` or `Enter` to close. Closing only removes the panel and does not clear chat history, model context, or loaded files.

### Terminal Modes and History

- macOS defaults to `regular` mode, with native scrolling provided by the terminal.
- Other platforms default to `fullscreen` mode.
- Both modes support paging with `/history older`, `/history newer`, and `/history latest`.
- In fullscreen mode, press `Ctrl+Shift+F` to search the current history page, and `Enter` / `Shift+Enter` to jump to the next or previous match.
- When scrolling up in fullscreen mode or over `--connect`, the bottom shows `↓ Jump to latest message · End`; click it or press `End` to return to the latest message while preserving the draft and focus.
- You can set `"tui.altScreen.bottom": "ctrl+end"` in the `keybindings` section of `settings.json`; set it to `null` to disable the key (the clickable entry still works).

### Math Formulas

LaTeX formulas in assistant replies render as readable Unicode text, with no terminal image protocol required:

- Inline formulas `$e^{i\pi}+1=0$` display as `e^(iπ)+1=0`.
- Display formulas `$$…$$`, `\[…\]`, and environments such as `\begin{aligned}`, `\begin{pmatrix}`, and `\begin{cases}` preserve multi-line, multi-column structure.
- Covers common Greek letters, operators, `\frac`, `\sqrt`, superscripts and subscripts, `\mathbb`, `\mathcal`, `\text`, `\operatorname`, `\hat`, `\vec`, `\overline`, and more.
- Terminals cannot typeset TeX precisely; unknown commands keep the command name. `$` inside code blocks and inline code is left as is, and `$5` is not treated as a formula.

### Changelog

- `/changelog` shows the latest release notes for the current binary.
- `/changelog all` shows the full history.
- After an update, the first new session shows release notes since you last read them; when resuming a session, the notice is deferred until the next new session.
- The last-read version is recorded in the global `settings.json` as `lastRpiChangelogVersion`.
- `collapseChangelog: true` shows a brief notice.

## Slash Commands

| Command | Purpose |
| --- | --- |
| `/help` | Local help |
| `/abort` | Cancel the running request |
| `/exit`, `/quit` | Exit |
| `/context` | View the current resource list (filterable) |
| `/reload` | Reload resources, skills, and themes; updates the resource list and skill completion on success |
| `/usage` | View usage statistics |
| `/theme [name]` | Select a theme; opens the theme picker without arguments |
| `/history older|newer|latest` | Page through message history |
| `/changelog [all]` | View the changelog |
| `/skills` | List discovered skills |
| `/skill:name [extra instructions]` | Explicitly invoke a skill |
| `/skills name [extra instructions]` | Legacy syntax, still supported |
| `/btw question` | Ask a side question after loading the `rpi-btw` extension |

Installed extensions add more commands, such as `/goal` and `/plan`.

### Skill Commands

```text
/skill:review Check this change, focusing on concurrency issues
```

- `/` completion lists skill names.
- `disable-model-invocation: true` in skill metadata only prevents automatic model selection; it does not affect explicit invocation or completion.
- Setting `enableSkillCommands: false` hides completion, but manually typing `/skill:name` still works.
- In normal mode, each invocation reads the current skill file body; `--resource-config` exact resource mode uses the body snapshot verified at startup, so file changes require a restart to take effect.
- Extra instructions preserve original spaces and newlines.
- Commands for unknown skills or with read/parse failures pass through to normal input handling unchanged, without swallowing the request.

## Built-in Tools

Default tools include:

| Tool | Description |
| --- | --- |
| `read` | Read files |
| `bash` | Run commands |
| `edit` | Exact text replacement editing |
| `write` | Write files |
| `docs` | Look up the rpi manual, extension development, Agent project structure, Rust debugging, and architecture notes |

Windows also registers `powershell` by default: it prefers `pwsh` from `PATH`, then `%ProgramFiles%\PowerShell\7\pwsh.exe`, and finally falls back to Windows PowerShell 5.1. You can pin the interpreter path with `RPI_POWERSHELL_PATH`.

### Restricting the Tool Set

Set default tools in the project or global `settings.json`:

```json
{
  "defaultTools": ["read", "bash", "edit", "write", "docs"]
}
```

You can also specify them explicitly at launch (`default_tools` is an alias for `defaultTools`):

```sh
rpi --tools read,bash,edit,write,docs -p "Inspect and modify the project files"
rpi --tools read -p "Only read code"
rpi --exclude-tools bash -p "Do not run commands"
rpi --no-builtin-tools -p "Use only tools provided by extensions"
```

## Project Directory and Resource Precedence

rpi uses its own `.rpi` directory:

```text
project/
└── .rpi/
    ├── settings.json
    ├── SYSTEM.md
    ├── APPEND_SYSTEM.md
    ├── skills/
    ├── prompts/
    ├── themes/
    ├── extensions/
    └── sessions/
```

Global resources live in `~/.rpi/agent/` and contain the same kinds of `settings.json`, `models.json`, `skills/`, `prompts/`, `themes/`, and `extensions/`.

- When resources share a name, **project resources take precedence over global resources**.
- Project-level `.rpi/settings.json` can add custom directories:

```json
{
  "skillDirs": ["./team-skills"],
  "promptDirs": ["./prompts/shared"],
  "extensionDirs": ["./target/debug"]
}
```

Paths are relative to the project root. `skills`, `prompts`, and `extensions` are shorthands for the corresponding `*Dirs` fields.

### Load Only Project Resources

```sh
rpi --package-only
rpi --project-only   # Equivalent alias
```

Both load the current project's skills, prompts, themes, extensions, and Packages and read the project `.rpi/settings.json`, without loading global resources. `--local-only` has different semantics: it loads only extensions explicitly specified via `--extensions-dir` or `--extension`.

The configuration directory and session directory can be relocated:

```sh
RPI_CODING_AGENT_DIR=/work/rpi-agent rpi
RPI_CODING_AGENT_SESSION_DIR=/work/sessions rpi
```

Precedence: command-line `--session-dir` → `settings.json` `sessionDir` → `RPI_CODING_AGENT_SESSION_DIR` → default `<cwd>/.rpi/sessions`.

## Custom Themes

Theme files are pi-compatible JSON (`name` + `colors`), supporting `#rrggbb`, `oklch()` / `okhsl()`, 0–255 palette indices, and `vars` variable references; missing fields fall back to the default palette. Three sources:

1. Built-in presets: `dark`, `light`, `monochrome`
2. File path: `rpi --theme ~/ocean.json`, or the `"theme"` field in `settings.json` (`--theme` takes precedence)
3. Theme directory discovery: `~/.rpi/agent/themes/*.json` and `.rpi/themes/*.json` (project takes precedence over global)

The `/theme` picker lists discovered themes after the three built-in entries; selecting one applies and persists it immediately. `/theme <name>` applies it directly. Extension packages can also declare `themePaths` through resource discovery. `--no-themes` disables directory discovery and extension themes. Untrusted projects do not load `.rpi/themes/`, and `/reload` rebuilds the theme list.

## Remote Mode

Run the Agent on a headless server and drive it remotely with a TUI in another process:

```sh
rpi --server --port 9899
rpi --connect 127.0.0.1:9899 --token <token>
```

The server enables token authentication by default, and the client keeps no local Agent resources. See [Remote Mode](./remote.md) for the full protocol, available commands, and limitations.
