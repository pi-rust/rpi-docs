---
title: "Install WorkrPi and Start a Conversation"
description: "Choose a WorkrPi download for your computer, use local rpi or connect to a node, add a project, select a model and send your first message."
---

# Install and Start Your First Conversation

This page guides you through installing WorkrPi, adding a project, and sending your first message. All you need is an accessible model and a folder to hand to an agent.

## 1. Download and Open WorkrPi

Under **Assets** on the [GitHub Release](https://github.com/pi-rust/rpi-work/releases/latest) page, download the `WorkrPi-<platform>-<architecture>` desktop package matching your system and processor architecture.

| Platform | Choice |
| --- | --- |
| macOS (Apple Silicon) | `arm64` |
| macOS (Intel) | `x64` |
| Windows | Usually `x64` |
| Linux | Choose according to your distribution and architecture |

After extracting:

- macOS: Open `WorkrPi.app`
- Windows: Run `WorkrPi.exe`
- Linux: Run `WorkrPi`; the Chinese interface requires Chinese fonts installed on the system (such as `fonts-noto-cjk` on Debian/Ubuntu)

Android users should download the separate `WorkrPi-android-arm64.apk`; after installation, see the [Mobile Guide](./mobile.md).

## 2. Choose How to Run

On first launch, WorkrPi checks whether `rpi` is already available locally.

1. **Use this computer**: Follow the on-screen prompts to download or select an existing `rpi` executable. WorkrPi first verifies its version and RPC capabilities, then opens the local workspace.
2. **Connect to another computer**: If the agent runs on another machine, you can add an existing node directly without installing `rpi` locally. See [Collaboration and Remote Nodes](./desktop/collaboration.md).

::: tip You can cancel the initial `rpi` download
While downloading or probing, you can click "Cancel Download" or press `Esc`. Afterwards, retry in the configuration window, or manually select the `rpi` executable and installation directory.
:::

## 3. Add a Project

1. Click "＋" next to the "Projects" heading on the left → "Add Project".
2. Select the folder you want to hand to the agent. If you are connected to a remote node, select a directory on that computer.
3. After adding it, click "＋" next to the project row to start a new conversation.

Registering the same directory twice reuses the existing project. The project name is only a display name and can be renamed from the project menu.

## 4. Select a Model

Click the model name or agent icon in the input bar to open the model picker panel:

- Search by provider, model ID, or display name.
- Choose the model to use. To adjust the thinking level, click a notch or drag the slider.
- Preselecting does not create a session; the session is created only when you send the first message, at which point the model and thinking level are verified.

If the required model is not listed, click "Settings → Models → Add Provider", sign in to a subscription, or enter an API key. For complete steps, see [Models and Providers](./desktop/models.md).

## 5. Send Your First Message

1. Enter a task in the input box and press `Enter` to send; use `Shift+Enter` for a new line.
2. Enter `@` to reference a project file; click "＋" or drag in files to add attachments.
3. While a task is running, newly typed text goes into the "Follow-ups" queue, waiting to be queued by the node or waiting locally to be sent.
4. When an approval card or question card appears, choose an answer above the input box and submit it.

Replies, tool calls, and thinking are shown in the conversation area in real time. You can keep opening panels such as "Files", "Changes", and "Browser" on the right.

## 6. What to Do Next

| What you want to do | Where to go |
| --- | --- |
| Organize projects, sessions, and shortcuts | [Desktop Workspace](./desktop/workspace.md) |
| Edit code and commit | [Files, Git, and Review](./desktop/files-git.md) |
| Install extensions or plugins (MCP, Goal mode, token usage…) | [Resources, Extensions, and Plugins](./desktop/resources.md) |
| Continue this session from your phone | [Collaboration and Remote Nodes](./desktop/collaboration.md) · [Mobile](./mobile.md) |
| Run unattended on a server | [Headless Node and CLI](./headless.md) |
