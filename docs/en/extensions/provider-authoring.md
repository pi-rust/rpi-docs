# Writing model providers and OAuth extensions

A provider translates requests into a vendor protocol and converts replies into rpi messages and stream events. An OAuth extension handles authorization, refresh, and revocation. They have separate registration interfaces and can share one library. This guide targets [rpi v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0).

| Goal | Starting point | Success criterion |
| --- | --- | --- |
| Change a compatible endpoint, model name, or key source | [Configure models.json](/en/rpi/configuration) | The model is selectable and requests reach the correct endpoint |
| Distribute a model catalog, handle protocol differences, or implement inference logic | Enable the SDK's `provider` feature and register the implementation and catalog | Receive the first delta, a complete result, and exactly one terminal event |
| Add browser or device login | [Register OAuth callbacks](#oauth) | Login, refresh, and revocation work without losing existing credentials on failure |
| Use an existing vendor integration | [Official rpi-provider extension](./packages/rpi-provider.md) | Configure and verify the installed provider by ID |

## Runnable offline provider {#demo}

`rpi-demo-provider` returns scripted responses from a local `FauxProvider`. It demonstrates catalog declaration, factory registration, and tool result handling without an HTTP server. `BASE` is only model metadata. The example never connects to it or sends prompts to an external model.

### Cargo.toml

<<< @/../examples/rpi-demo-provider/Cargo.toml

### src/lib.rs

<<< @/../examples/rpi-demo-provider/src/lib.rs

### Verify three states

Use rpi `1.4.0` and Rust `1.89` or later in the [rpi-docs repository](https://github.com/pi-rust/rpi-docs) root. The first build may download dependencies. These Bash commands work on macOS and Linux.

```bash
cargo build --locked --manifest-path examples/rpi-demo-provider/Cargo.toml --target-dir examples/target
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
lib="./examples/target/debug/librpi_demo_provider.$suffix"
rpi --offline --local-only --no-session --extension "$lib" \
  --provider docs-demo --model demo --mode json -p demo
```

1. **Provider only.** The final line has `outcome` set to `completed` and `finalText` set to `Demo ready`. This verifies that the host resolved the catalog and implementation.
2. **Provider and tool.** Run `python3 examples/check_extension.py` from the repository root. It builds and loads both libraries and selects `text_stats`. When the last message is from the user and the tool is available, the demo always requests statistics for `你好 rpi` regardless of the actual prompt.
3. **Tool result received.** The second request ends in `Message::ToolResult`. The factory script reads the result and finishes with `bytes=10, scalars=6, lines=1`. On failure it returns a diagnostic instead of repeating the call. See [the tool walkthrough](./first-tool.md#load) for the events.

## Register a catalog and implementation {#register}

Use `export_provider!` for one provider. For a library with multiple providers, export `export_plugin!` once and call `rpi_plugin_sdk::provider::register` or `register_with_context` per provider in the root registration function. Each provider retains a separate ID, catalog, and authentication configuration.

| Field or interface | Contract |
| --- | --- |
| `id` | The declaration, registration argument, and `Model.provider` must agree. The model's own `id` is the name sent to the service |
| `models` | Construct complete `rpi_ai::Model` values with `Model::new` and serialize them. The shorthand entries from `models.json` cannot be pasted here |
| `apiKeyEnv` | Optional name of the credential environment variable. Keep keys and private headers out of the catalog |
| `requiresAuth` | Defaults to `true`. An anonymous endpoint requires `false` and a protocol client that permits anonymous requests |
| `declare` | The SDK places the manifest in the `providers` array. A catalog pairs with an implementation successfully registered by the same extension. The first implementation and its catalog win duplicate IDs |
| `register_streaming_provider` | The SDK prefers streaming callbacks, falling back to a one-shot response on hosts offering only `register_provider`. Registration fails when both are missing |

### Choose a factory

- The ordinary `Factory` receives `&Model` and `&SimpleStreamOptions` and returns `Arc<dyn Provider>`. The offline example uses this interface.
- For runtime or HTTP client reuse and fallible construction, use `export_provider_with_context!`. A `ContextFactory` also receives `&ProviderContext` and returns `Result<Arc<dyn Provider>, String>`. The SDK uses the compatibility registration path when an older host lacks the lifecycle slot.
- OpenAI-compatible endpoints can use `context.completions(model, options, anonymous)`. `rpi_plugin_sdk::provider::completions` also returns a `Result`. Passing a fallible function directly as an ordinary `Factory` causes a type mismatch.

### Requests, streaming, and cancellation

1. The host resolves the execution endpoint, request headers, and credentials by provider, API, and model ID. Public descriptions may display `base_url` but exclude private headers. Use the `model` and `options` supplied for this request.
2. Emit deltas during generation. Preserve content indices for text, thinking, tool calls, and argument fragments. Return the complete assistant message through `out` when finished, with a single terminal event.
3. On cancellation, stop network reads and producer work and release resources promptly. Never call `emit` after the synchronous request function returns. For registration-scoped resources, follow [two-phase shutdown](./lifecycle.md#unload) to reject new work and drain active requests.
4. Recheck model selection and actual requests after `/reload`. If the active extension provider disappears or cannot be resolved, the host reports an error and retains the old session. Editing a public model description cannot replace the private execution binding.

## Resolve credentials and diagnose access {#credentials}

For an extension provider, check the selected provider's `--api-key`, usable keys or OAuth in `auth.json`, `models.json`, the declared `apiKeyEnv`, and explicitly permitted anonymous access, in that order. Multiple providers can share a protocol. An OpenAI-compatible protocol does not authorize reading `OPENAI_API_KEY` independently.

```sh
rpi --list-models docs-demo
rpi auth check --provider docs-demo --json
```

These commands assume the demo is in a location discovered by the host. A previous `--extension` flag does not persist into future processes. Replace the ID for your provider. The demo reports `{"ready":true,"provider":"docs-demo","source":"anonymous"}`.

`--list-models` can show models before login. `auth check` inspects local authentication state without contacting the service or refreshing tokens. Exit code `0` means ready, `1` means missing credentials, and `2` indicates a configuration error. Test endpoint reachability and model permissions with a controlled request. Keep real tokens out of command history, model messages, tool results, errors, and logs.

## OAuth registration and interaction {#oauth}

The OAuth interface is experimental. Register `register_oauth_provider` when a platform needs a login flow. The following example uses the fictitious provider `example-platform` to show how the fields relate.

```json
{
  "id": "example-platform",
  "displayName": "Example Platform",
  "scopes": ["models:read"],
  "supportsPkce": true,
  "capabilities": ["authorization_code", "refresh", "revoke"]
}
```

The host routes requests only to registered callbacks with a matching ID. The extension handles browser or device flows, callback parsing, authorization code validation, PKCE, and `state`. The host renders interactions, stores standard credentials, and manages the command lifecycle. Login starts with this request.

```json
{"action":"begin","providerId":"example-platform","input":{}}
```

If user interaction is required, a callback can return display instructions like the following.

```json
{"version":1,"kind":"interaction","payload":{"display":{"title":"Example Platform","instructions":["Complete sign-in in the browser."]}}}
```

| Command | Interaction | Failure handling |
| --- | --- | --- |
| `rpi auth login --provider example-platform` | `begin` returns `credential` or `interaction`. The terminal passes nonempty user input to `exchange` in `input.value`. More interactions can follow | Empty input, `error`, invalid responses, or `success` without a credential leave login without a new credential |
| `rpi auth refresh --provider example-platform` | The host passes stored credentials in `input.credential`. `refresh` returns a new `credential` | Check the provider ID, callback, and expiry. Avoid duplicate concurrent refresh attempts |
| `rpi auth logout --provider example-platform` | For stored OAuth credentials the host calls `revoke` and deletes the local entry after `success` | An unavailable callback or failed revocation retains the record. Removing a stored API key leaves environment variables and model configuration intact |

### Response fields and cancellation

Send `version: 1` and a `kind` of `interaction`, `credential`, `success`, or `error`. Put action-specific data in `payload`. In a `credential`, `access` must be a nonempty string, `refresh` holds the refresh credential, and `expires_at` uses integer Unix seconds. Convert vendor-specific names and millisecond timestamps inside the extension. Pass credentials through the authentication channel only.

Use the SDK's `register_oauth_provider_cancellable` for long waits and check `OAuthRequestControl::poll_cancelled` on paths that support cancellation. Stop work and return a nonzero status after cancellation. Older hosts that fall back to ordinary callbacks cannot guarantee interruption. Command-line login and synchronous RPC do not provide the interactive terminal's Esc cancellation behavior.

## Acceptance tests {#acceptance}

| Scenario | Test | Pass condition |
| --- | --- | --- |
| Registration, fallback, and unload | Load the real library with streaming and one-shot registration hosts | Correct registration for each host, explicit errors for missing capabilities, no callbacks after unload |
| Streaming | Have a local endpoint wait for the client to receive the first delta before sending more. Split a UTF-8 character across chunks | Early output, consistent text, tool arguments and usage, exactly one terminal event |
| Cancellation and HTTP 401 | Cancel during streaming, then separately simulate an unauthorized request | The request exits, partial content can be retained, and errors contain no credentials |
| Credential isolation and reload | Configure two test endpoints and fictitious credentials, switch models, then reload | Each endpoint sees only its own authorization header. Public catalogs contain no private headers |
| OAuth | Simulate interaction, failed refresh, cancellation, and failed revocation | Late credentials after cancellation are discarded. Failed revocation preserves the original record |

Run the following tests in the `pi-rust` v1.4.0 source root. The initial build can download dependencies. These check SDK fallback, factories, streaming, and the local OAuth protocol. Validate live provider behavior and costs separately.

```sh
cargo test --locked -p rpi-plugin-sdk --features provider --test provider_export --test provider_context_export
cargo test --locked -p rpi-plugin-sdk --features provider --lib provider::
cargo test --locked -p rpi-extensions --lib oauth
```

[Provider registration](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/provider.rs) · [Authentication commands](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/auth.rs) · [OAuth request and response handling](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/oauth.rs) · [Official multi-provider implementation](https://github.com/pi-rust/rpi-extension/tree/rpi-provider-v0.1.17/packages/rpi-provider)
