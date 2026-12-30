---
title: "Install rpi and Start Your First Session"
description: "Install rpi on macOS, Linux or Windows using Homebrew, Scoop, npm, Cargo or a prebuilt binary. Verify the version, configure a model and start a session."
---

# Installation and First Run

## Install rpi

### Prebuilt Binary (macOS / Linux)

Choose one installation method. The prebuilt option needs `curl`, `tar` and either `sha256sum` or `shasum`. It fetches the tagged installer from the GitHub API, downloads the platform archive from the official mirror and verifies its SHA-256.

<<< @/snippets/install-rpi.sh

The destination is `~/.local/bin`. Add `export PATH="$HOME/.local/bin:$PATH"` to your shell startup file. If the version differs, check `command -v rpi`.

For a preview, add `--dry-run` after `sh "$script"` and remove everything after `)` on the final line. Omit `--cdn https://assets.bigfisharc.cn` to download from GitHub Releases. You can also [download the archive and checksum manually](https://github.com/bigfish1913/pi-rust/releases/tag/v1.5.0).

### Windows (x64)

Run in PowerShell 5.1 or later:

<!-- @include: @/.vitepress/includes/install.md#powershell -->

The script verifies the SHA-256 and installs to `%LOCALAPPDATA%\Programs\rpi`, prompting you to add the directory to `PATH`. `-DryRun` previews the installation, while `-Version` and `-Dir` specify the version and directory.

### npm

Requires Node.js 20+, no Rust:

<!-- @include: @/.vitepress/includes/install.md#npm -->

The npm installer downloads the GitHub Release binary for your platform and verifies the SHA-256 of both the archive and the executable. Supports macOS x64/ARM64, Windows x64, Linux x64 (glibc/musl), and ARM64 glibc.

For `download interrupted`, check access to GitHub Release assets or use the prebuilt installer above. See [installation troubleshooting](./troubleshooting.md#install).

### Cargo

Requires Rust 1.88+:

<!-- @include: @/.vitepress/includes/install.md#cargo -->

### Package Managers

**Homebrew** supports Apple silicon Macs and Linux (glibc on x64 or ARM64). On Intel Macs, use the prebuilt installer above.

<!-- @include: @/.vitepress/includes/install.md#brew -->

**Scoop** supports Windows x64. Run these commands in PowerShell. Skip the first line if you already added the `bigfish1913` bucket.

<!-- @include: @/.vitepress/includes/install.md#scoop -->

## First Run

Run in a project directory:

```sh
rpi
```

By default this opens the terminal interface (TUI). The host does not install extensions automatically; it is recommended to install the official `rpi-tui` extension once:

```sh
rpi install rpi-tui --github pi-rust/rpi-extension --version 0.24.4
```

If no extension is installed, rpi still uses the built-in TUI, but the built-in interface is no longer updated and will be removed in a future version. You can also use `rpi --native-tui` to select the built-in interface for a single run.

### Other Ways to Run

```sh
# Line-by-line chat without depending on the TUI extension
rpi --console

# Single question, then exit
rpi -p "Summarize this project's README"

# Machine-readable JSON event stream
rpi --mode json -p "List the project's risks"

# One-off run that does not save a session
rpi --mini -p "Explain this error"

# Put file contents into the first message
rpi @README.md "Suggest improvements for this project"
```

In the console, enter `/help` for local help, `/abort` to cancel the current request, and `/exit` or `/quit` to quit.

## Configure a Model

### Use Environment Variables or Login

```sh
# Anthropic
export ANTHROPIC_API_KEY='your-anthropic-api-key'

# Or an OpenAI-compatible provider
export OPENAI_API_KEY='your-openai-api-key'

rpi -p "hello"
```

You can also use the login command and check credentials (without making network requests):

```sh
rpi auth login
rpi auth check
rpi auth check --provider gateway --json
rpi auth logout
```

### Custom OpenAI-Compatible Gateway

Create or edit `~/.rpi/agent/models.json` (`%USERPROFILE%\.rpi\agent\models.json` on Windows):

```json
{
  "providers": {
    "gateway": {
      "api": "openai-completions",
      "baseUrl": "https://api.example.com/v1",
      "apiKey": "$RPI_GATEWAY_API_KEY",
      "models": [
        { "id": "your-model-id", "name": "My Gateway Model" }
      ]
    }
  }
}
```

Then set it in the terminal where you launch rpi:

```sh
export RPI_GATEWAY_API_KEY='your-api-key'
rpi auth check --provider gateway
rpi --model gateway/your-model-id
```

The model ID must match both the JSON file and the launch command. To use a custom configuration directory, set the absolute path `RPI_CODING_AGENT_DIR`.

### View Available Models

```sh
rpi --list-models
rpi --list-models claude
```

When `--model` is not passed, rpi prefers already authenticated models.

## Session Basics

Sessions are saved to the current project's `<cwd>/.rpi/sessions` as JSONL records:

```sh
rpi --continue                    # Continue the most recent session (-c)
rpi --resume                      # Choose a past session (-r)
rpi --session <id|path>           # Resume a specific session
rpi --fork <id|path>              # Create a new session from history
rpi --name "Fix login"            # Set the session display name
rpi --session-dir ./sessions      # Specify the session directory
rpi --no-session                  # Use a temporary session
```

If rpi crashes mid-run, it recovers from the last committed frame instead of replaying the whole turn. `--mini` uses an in-memory session and disables durable execution; the session disappears when the process exits and cannot be imported, exported, forked, or resumed.

## Next Steps

- [Terminal Usage Guide](./guide.md): slash commands, keyboard shortcuts, tools, themes, history, and skills
- [Configuration & Models](./configuration.md): full model configuration, `settings.json`, compaction, and timeouts
- [Resource Management](./resources.md): installing extensions, Packages, and skills
- [Remote session guide](/en/extensions/guides/remote) (`rpi-server` extension)
- [SDK Integration](./sdk.md): embedding the Agent in your Rust project
