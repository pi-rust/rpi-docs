# `rpi-voice` — Voice Input and Voice Replies

`rpi-voice` layers voice capabilities onto an existing terminal session: assistant replies can be read aloud with Microsoft Edge TTS (optionally auto-read), and users can record with `/voice` or use push-to-talk (PTT) to transcribe speech into a draft or send it directly, using embedded SenseVoice offline recognition by default.

## Basic Information

| Item | Details |
| --- | --- |
| Extension name | `rpi-voice` (voice input and voice replies) |
| Category | Models, messaging & platform integrations |
| Official catalog version | `0.3.20` |
| Latest crates.io version | `0.3.20` |
| Source | [packages/rpi-voice](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-voice/README.md) · [crates.io](https://crates.io/crates/rpi-voice) |
| Installation (recommended) | `rpi install rpi-voice` |
| Installation (official repo / specific version) | `rpi install rpi-voice --github pi-rust/rpi-extension --version 0.3.20` |
| Official build platforms | 5: `x86_64-pc-windows-msvc`, `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-apple-darwin`, `aarch64-apple-darwin` |

## Downloads and Version

| Metric | Value |
| --- | --- |
| crates.io total downloads | 398 |
| crates.io downloads (last 90 days) | 398 |
| GitHub Release platform archive downloads | 17 (`rpi-voice-v0.3.20`, 5 platform archives; manifest `rpi-extension.json` downloads 23) |
| Release published | 2026-12-13 |
| Statistics as of | 2026-12-20 |

> Download data comes from statistical snapshots of the crates.io API and GitHub Releases API and changes continuously with releases and usage. For real-time data, visit the crates.io page or GitHub Release page above.

## Features

- **Auto-TTS**: assistant replies are synthesized via Microsoft Edge TTS (free, no API key required) and played through the default output device; a single worker-thread queue reads multiple replies sequentially. Off by default.
- **Voice input**: `/voice` records audio, stops automatically on trailing silence, and transcribes with local SenseVoice or an OpenAI-compatible API; the default output is an editable draft.
- **Push-to-talk**: `/voice ptt` assigns a key (Space by default) that is claimed only when the input box is empty; holding it shows a countdown and live microphone level, and releasing it transcribes and sends (`/voice ptt on|off` toggles).
- **Markdown-aware speech**: strips code blocks, backticks, links, headings, and emphasis markers before synthesis, so it does not read `**bold**` or URLs aloud.
- **TUI status**: the footer shows `voice: 🎤 recording…`, `voice: 📝 transcribing…`, injected text preview, and errors.
- **Pet mode**: hosts supporting a general positioning panel can show a small companion with expressions, captions, and voice status, sharing the recording, STT, playback queue, and continuous conversation loop; off by default and only effective within the session.

## Commands

| Command | Effect |
| --- | --- |
| `/voice` | Record → transcribe → generate an editable draft in the input box |
| `/voice auto [on|off]` | Continuous voice conversation: keep listening after a reply |
| `/voice on` / `/voice off` | Enable / disable automatic reading of replies |
| `/voice ptt [on|off]` | Enable push-to-talk and read replies aloud; releasing the key submits the recording |
| `/voice stop` | Stop the reply currently being read aloud |
| `/voice output [draft|send]` | Put transcription results in a draft or send directly (default `draft`) |
| `/voice status` | Auto-read status, current voice, recording/playback status, and STT key status |
| `/voice set <name>` | Set the TTS voice for the current session |
| `/voice model` / `/voice model download` | View STT engine and local model status / pre-download the SenseVoice model |
| `/voice help` | Usage |
| `/pet`, `/pet auto` | Show the pet and start continuous voice conversation |
| `/pet quiet` | Show the pet and listen to the microphone with voice output disabled |
| `/pet off`, `/pet focus`, `/pet work` | Remove the pet panel / center / move to the right |
| `/pet cat`, `/pet bunny`, `/pet name <name>` | Choose a character / set the in-session display name (1–24 characters) |
| `/pet status`, `/pet help` | View voice diagnostics / available commands |

The pet's expressions follow listening, transcribing/thinking, speaking, done, paused, and failed states; typing pauses hands-free listening, and `/pet auto` resumes it; `/pet quiet` pauses audio. The panel is passive, keyboard handling remains with the host, and it is clipped in narrow terminals.

## Environment Variables and STT Backends

| Variable | Default | Purpose |
| --- | --- | --- |
| `RPI_VOICE` | `zh-CN-XiaoxiaoNeural` | TTS voice name |
| `RPI_VOICE_AUTO_TTS` | `off` | Set to `on` to automatically read replies aloud |
| `RPI_STT_ENGINE` | `local` | `local` (local SenseVoice), `auto` (fall back to API when local is unavailable), or `api` |
| `RPI_STT_MODEL_DIR` | `~/.rpi/agent/models/sense-voice` | Offline model directory |
| `RPI_STT_API_BASE` / `RPI_STT_API_KEY` / `RPI_STT_MODEL` | OpenAI-compatible endpoint / — / `whisper-1` | API backend configuration; `RPI_STT_API_KEY` takes precedence over `OPENAI_API_KEY` |
| `RPI_VOICE_STT_LANG` | Auto | STT language hint (e.g., `zh`) |
| `RPI_VOICE_RECORD_MS` | 20000 | Hard limit per recording |
| `RPI_VOICE_SILENCE_MS` | 1200 | Auto-stop on trailing silence (0 disables) |
| `RPI_VOICE_MIN_SPEECH_MS` | 500 | Minimum speech required before silence auto-stop |
| `RPI_VOICE_PTT_KEY` | `space` | Push-to-talk key |
| `RPI_VOICE_PTT_HOLD_MS` / `RPI_VOICE_PTT_MAX_MS` | 600 / 60000 | Press-and-hold duration before mic opens / safety limit per PTT |
| `RPI_VOICE_OUTPUT` | `draft` | `draft` or `send` |
| `RPI_VOICE_DRAFT_MS` | 2000 | Auto-send countdown for drafts; 0 waits for manual Enter |
| `RPI_VOICE_WARMUP_MS` | 4000 | Wait for Bluetooth microphone wake-up in continuous mode |
| `RPI_VOICE_AUTO_EMPTY_MAX` | 3 | Auto-stop after consecutive empty turns in continuous mode |
| `RPI_VOICE_INPUT_DEVICE` / `RPI_VOICE_INPUT_GAIN` | System default / 1.0 | Input device substring match / software gain (max 100) |

**STT backends**:

- The default build includes embedded SenseVoice (sherpa-onnx + SenseVoice), runs entirely on-device, supports Chinese/English/Japanese/Korean/Cantonese, automatic language detection, and punctuation, and requires no key, server, network, or runtime DLL (native libraries are statically linked).
- Models live in `~/.rpi/agent/models/sense-voice/` (`model.int8.onnx` + `tokens.txt`); the first voice input downloads about 240 MB automatically, or pre-download with `/voice model download`.
- The API backend uploads WAV recordings to the configured endpoint; even with local transcription, voice playback sends the condensed reply text to Microsoft.
- API-only build: `cargo build -p rpi-voice --release` (without local features); with local STT: `--features local-stt`. musl Linux requires a matching musl host and dynamic musl/`libgcc_s` runtime.

## Limitations and Notes

- Audio playback and recording depend on system audio devices; see the package README for shared Unix Host behavior.
- `rpi-voice` depends on ALSA, native-tls/OpenSSL, and sherpa-onnx native dependencies, so official prebuilt binaries remain GNU-only with no musl artifacts.
- Voice transcription and TTS may send recordings or reply text to external services (unless using fully local STT with TTS disabled); do not mistake it for fully offline in sensitive environments.
- See the package README for verification and build instructions.

## Related Links

- [Models, Messaging & Platform Integrations guide](/en/extensions/guides/integrations#rpi-voice)
- [rpi-tts (internal TTS client crate)](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tts)
- [rpi-voice README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-voice/README.md)
- [rpi-voice source directory](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice)
- [crates.io: rpi-voice](https://crates.io/crates/rpi-voice)
- [GitHub Release: rpi-voice-v0.3.20](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-voice-v0.3.20)
- [Extension catalog](/en/extensions/catalog)

