# Models and Providers

In WorkrPi, each node independently stores model providers, credentials, and the global default model. When you open "Settings → Models", first check the current node at the top of the page.

## Selecting a Model and Thinking Level

- Search by provider, model ID, or display name.
- Click the model count to the right of a provider to expand its list; each provider pages independently, with up to 5 models per page.
- Filter by "Recently Used" or "Favorites".
- For models with the same name, check both the provider and the model ID.

| Action | Scope of effect |
| --- | --- |
| View or preselect a model on the welcome page | Follows the node and project's new conversation draft; does not create a session or write project defaults. After changing the model, you must select the thinking level again. |
| Send the first message from the welcome page | Only then is the session actually created, and the model and thinking level are verified in sequence. If verification fails, the draft is kept. |
| Switch model or thinking level in a session | Remembers the current session's choice and also updates the node's global default; other sessions keep their own choices. |
| Change the global default model in "Settings → Models" | Affects only new sessions. |

Click the model name below the input bar in a session to open the panel: select a notch or drag the slider to adjust the thinking level, and click outside the panel or press `Esc` to close it. Changes staged while a task is running are applied once the session is idle; before then, click the undo icon "Cancel Pending Changes".

Next to "Global Default Model", click "Change", select the provider, model, and supported thinking levels, then save.

## Adding Providers and Signing In

Go to "Settings → Models → Add Provider". The catalog merges the current node's `rpi-provider` manifest with the model catalog and can be browsed by "Subscriptions", "Model Vendors", "Aggregators & Relays", and "Local Services".

### Standard Mode

**API Key**

1. Select a preset provider and verify the provider ID.
2. Enter the key, then click "Save and Select Model" or "Save API Key" as prompted by the page.
3. When saving separate credentials for a built-in provider, the node writes `auth.json`; no separate model definition is needed.

**Subscription Login**

1. Select ChatGPT / Codex or Google Antigravity.
2. Click "Sign In to Subscription". If prompted that an extension is missing, click "Install rpi-provider"; the node verifies the prebuilt release package and installs it into the global directory.
3. Click "Open Authorization Page" to complete browser authorization.
4. Paste the callback URL or authorization code back into the workspace. If the localhost page fails to load, copy the full callback URL from the address bar.
5. Click "Complete Sign-In" and verify the credential status. Signing in again replaces the subscription's previous credentials.

The OAuth exchange is performed by rpi on the node:

| Subscription | `auth.json` record | Notes |
| --- | --- | --- |
| ChatGPT / Codex | `openai-codex` | Stored separately from the `openai` API Key |
| Google Antigravity | `antigravity` | Requires the extension build or node environment to provide `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` and `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET` |

### Advanced Mode: Custom Providers

1. Click "Add Custom Provider" and enter a unique ID, display name, HTTP(S) Base URL, and the required API Key.
2. Choose the protocol for the API: `anthropic-messages`, `openai-completions`, or `openai-responses`.
3. Model list:
   - Click "Fetch Model List", search and select models, then click "Add to Draft".
   - Or click "Add Manually".
   - Each provider supports up to 128 custom models.
4. Review and adjust model parameters:
   - Model ID and name
   - Whether reasoning and thinking levels are supported
   - Input types (text or images)
   - Context window and maximum output
   - Use "Batch Edit" for multiple models
   - For a single model, click "Check Connection and Test Model". This sends one short request and may incur charges.
5. Click "Finish Model Editing" or "Finish Batch Edit"; at this point, changes are still in the draft.
6. Return to the provider form and choose "Save Changes", "Save Only", or "Save and Switch to Current Session".

Local services (Ollama, llama.cpp, LM Studio, etc.) can leave the key blank. When configuring a local service for a remote node, save the service address first, then fetch models from "Manage" so the remote node can access that address.

## Models Not Visible After Saving

Check in order:

1. **Confirm the write**: Wait for the node to read back and verify the version and target fields. If the result needs verification, refresh the catalog first to avoid duplicate writes.
2. **Reload idle hosts**: Click "Reload Idle Hosts"; idle hosts re-read configuration the next time they are used. Active tasks continue running; you can do this after they finish.
3. **Confirm actual availability**: Check the provider and model reported by the node runtime in the session model menu. Environment variables, command-line arguments, and runtime built-ins may also provide models; remote nodes also need to be able to reach the corresponding service address.

Modifying or removing a provider does not automatically replace the model currently used by existing sessions. For existing sessions, switch manually within the session.

## Deleting and Cleaning Up

| Action | Result |
| --- | --- |
| "Delete Credentials from Provider Configuration" | Clears only the `apiKey` in `models.json`, keeping models, connection settings, and custom headers |
| "Delete Credentials from Authorization File" | Deletes only the corresponding record in `auth.json` |
| Remove model | Deletes the model and its advanced fields after saving; before confirming, you can "Undo Removal" |
| Remove provider | Deletes the entire custom definition and the credentials configured in it, while keeping standalone authorization records |

To revoke remote OAuth authorization, you also need to do so on the provider's website.

## Configuration Files and Compatibility

Provider configuration uses rpi's native `models.json` and `auth.json`, located in:

- A valid absolute `RPI_CODING_AGENT_DIR`
- Otherwise, `.rpi/agent` under the native home directory

The node data directory is not the same as the agent root. Definitions and credentials are two separate files, and each file is replaced atomically one at a time, not as a cross-file transaction. Definition updates preserve unknown fields, object order, and advanced configuration for models with the same ID; saving reformats the file and strips JSON comments. Duplicate JSON keys cause reads or writes to fail and disable writing.

## Security Recommendations

- Credentials are stored in rpi's native plaintext format in the agent root; protect the permissions of that directory.
- Use trusted HTTPS or a secure tunnel when transmitting credentials to remote nodes.
- Pages and error feedback never echo existing keys; key drafts are not restored after switching connections or canceling.
- When the result of a write operation is uncertain, refresh and verify first; do not submit repeatedly.
