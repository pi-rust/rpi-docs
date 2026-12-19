# `rpi-voice` — 语音输入与语音回复

`rpi-voice` 为现有终端会话叠加语音能力：助手回复可以用 Microsoft Edge TTS 朗读（可选自动朗读），用户可以用 `/voice` 录音或按键说话（PTT）把语音转写为草稿或直接发送，默认使用嵌入式 SenseVoice 离线识别。

## 基本信息

| 项目 | 内容 |
| --- | --- |
| 扩展名称 | `rpi-voice`（语音输入与语音回复） |
| 分类 | 模型、消息与平台集成 |
| 官方目录版本 | `0.3.20` |
| crates.io 最新版本 | `0.3.20` |
| 源码 | [packages/rpi-voice](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice) · [README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-voice/README.md) · [crates.io](https://crates.io/crates/rpi-voice) |
| 安装（推荐） | `rpi install rpi-voice` |
| 安装（官方仓库 / 指定版本） | `rpi install rpi-voice --github pi-rust/rpi-extension --version 0.3.20` |
| 官方构建平台 | 5 个：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-unknown-linux-gnu`、`x86_64-apple-darwin`、`aarch64-apple-darwin` |

## 下载量与版本

| 指标 | 数值 |
| --- | --- |
| crates.io 累计下载 | 398 |
| crates.io 近 90 天下载 | 398 |
| GitHub Release 平台归档下载 | 17（`rpi-voice-v0.3.20`，5 个平台归档；清单 `rpi-extension.json` 下载 23） |
| Release 发布时间 | 2026-12-13 |
| 统计时间 | 2026-12-20 |

> 下载量数据来自 crates.io API 与 GitHub Releases API 的统计快照，会随发布和使用持续变化。实时数据可访问上述 crates.io 页面或 GitHub Release 页查看。

## 特性

- **Auto-TTS**：助手回复通过 Microsoft Edge TTS 合成（免费、无需 API key），由默认输出设备播放；同一工作线程队列按顺序朗读多条回复。默认关闭。
- **语音输入**：`/voice` 录音，尾部静音自动停止，使用本地 SenseVoice 或 OpenAI 兼容 API 转写；默认输出为可编辑草稿。
- **按键说话**：`/voice ptt` 分配按键（默认空格），仅在输入框为空时占用；按住倒计时并显示实时麦克风电平，松开后转写并发送（`/voice ptt on|off` 切换）。
- **Markdown 感知朗读**：合成分前剥离代码块、反引号、链接、标题和强调标记，不朗读 `**bold**` 或 URL。
- **TUI 状态**：页脚显示 `voice: 🎤 recording…`、`voice: 📝 transcribing…`、注入文本预览与错误。
- **宠物模式**：支持通用定位面板的宿主可显示带表情、字幕与语音状态的小伴侣，共享录音、STT、播放队列和连续对话循环；默认关闭且仅会话内生效。

## 命令

| 命令 | 效果 |
| --- | --- |
| `/voice` | 录音 → 转写 → 在输入框生成可编辑草稿 |
| `/voice auto [on|off]` | 连续语音对话：回复后继续监听 |
| `/voice on` / `/voice off` | 开启 / 关闭自动朗读回复 |
| `/voice ptt [on|off]` | 启用按键说话并朗读回复；松开按键投递录音 |
| `/voice stop` | 停止正在朗读的回复 |
| `/voice output [draft|send]` | 转写结果放入草稿或直接发送（默认 `draft`） |
| `/voice status` | 自动朗读状态、当前声音、录音/播放状态与 STT 密钥状态 |
| `/voice set <name>` | 为当前会话设置 TTS 声音 |
| `/voice model` / `/voice model download` | 查看 STT 引擎与本地模型状态 / 预下载 SenseVoice 模型 |
| `/voice help` | 用法 |
| `/pet`、`/pet auto` | 显示宠物并开始连续语音对话 |
| `/pet quiet` | 显示宠物并监听麦克风，禁用语音输出 |
| `/pet off`、`/pet focus`、`/pet work` | 移除宠物面板 / 居中 / 移到右侧 |
| `/pet cat`、`/pet bunny`、`/pet name <name>` | 选择角色 / 设置会话内显示名（1–24 字符） |
| `/pet status`、`/pet help` | 查看语音诊断 / 可用命令 |

宠物表情跟随监听、转写/思考、说话、完成、暂停与失败状态；打字会暂停免提监听，`/pet auto` 恢复；`/pet quiet` 暂停音频。面板是被动的，键盘处理仍归宿主，窄终端会被裁剪。

## 环境变量与 STT 后端

| 变量 | 默认 | 用途 |
| --- | --- | --- |
| `RPI_VOICE` | `zh-CN-XiaoxiaoNeural` | TTS 声音名称 |
| `RPI_VOICE_AUTO_TTS` | `off` | 设为 `on` 自动朗读回复 |
| `RPI_STT_ENGINE` | `local` | `local`（本地 SenseVoice）、`auto`（本地不可用时回退 API）或 `api` |
| `RPI_STT_MODEL_DIR` | `~/.rpi/agent/models/sense-voice` | 离线模型目录 |
| `RPI_STT_API_BASE` / `RPI_STT_API_KEY` / `RPI_STT_MODEL` | OpenAI 兼容端点 / — / `whisper-1` | API 后端配置；`RPI_STT_API_KEY` 优先于 `OPENAI_API_KEY` |
| `RPI_VOICE_STT_LANG` | 自动 | STT 语言提示（如 `zh`） |
| `RPI_VOICE_RECORD_MS` | 20000 | 单次录音硬上限 |
| `RPI_VOICE_SILENCE_MS` | 1200 | 尾部静音自动停止（0 禁用） |
| `RPI_VOICE_MIN_SPEECH_MS` | 500 | 静音自动停止前需要的最短语音 |
| `RPI_VOICE_PTT_KEY` | `space` | 按键说话的按键 |
| `RPI_VOICE_PTT_HOLD_MS` / `RPI_VOICE_PTT_MAX_MS` | 600 / 60000 | 开麦按住时间 / 单次 PTT 安全上限 |
| `RPI_VOICE_OUTPUT` | `draft` | `draft` 或 `send` |
| `RPI_VOICE_DRAFT_MS` | 2000 | 草稿自动发送倒计时；0 等待手动 Enter |
| `RPI_VOICE_WARMUP_MS` | 4000 | 连续模式等待蓝牙麦克风唤醒 |
| `RPI_VOICE_AUTO_EMPTY_MAX` | 3 | 连续模式连续空回合后自动停止 |
| `RPI_VOICE_INPUT_DEVICE` / `RPI_VOICE_INPUT_GAIN` | 系统默认 / 1.0 | 输入设备子串匹配 / 软件增益（上限 100） |

**STT 后端**：

- 默认构建包含嵌入式 SenseVoice（sherpa-onnx + SenseVoice），完全在设备端运行，支持中文/英文/日文/韩文/粤语、自动语言检测与标点，不需要密钥、服务器、网络或运行时 DLL（原生库静态链接）。
- 模型位于 `~/.rpi/agent/models/sense-voice/`（`model.int8.onnx` + `tokens.txt`），首次语音输入自动下载约 240 MB，或提前用 `/voice model download`。
- API 后端会把 WAV 录音上传到配置的端点；即使转写在本地，语音播放也会把整理后的回复文本发送给 Microsoft。
- 仅 API 构建：`cargo build -p rpi-voice --release`（不带本地特性）；带本地 STT：`--features local-stt`。musl Linux 需匹配的 musl 宿主与动态 musl/`libgcc_s` 运行时。

## 限制与注意

- 音频播放、录音依赖系统音频设备；共享 Unix Host 的行为见包内 README。
- `rpi-voice` 依赖 ALSA、native-tls/OpenSSL 与 sherpa-onnx 原生依赖，因此官方预编译保持 GNU-only，不提供 musl 产物。
- 语音转写和 TTS 可能把录音或回复正文发送到外部服务（除非完全使用本地 STT 且关闭 TTS）；不要在敏感环境中误认为完全离线。
- 验证与构建说明见包内 README。

## 相关链接

- [模型、消息与平台集成指南](/extensions/guides/integrations#rpi-voice)
- [rpi-tts（内部 TTS 客户端 crate）](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-tts)
- [rpi-voice README](https://github.com/pi-rust/rpi-extension/blob/main/packages/rpi-voice/README.md)
- [rpi-voice 源码目录](https://github.com/pi-rust/rpi-extension/tree/main/packages/rpi-voice)
- [crates.io: rpi-voice](https://crates.io/crates/rpi-voice)
- [GitHub Release: rpi-voice-v0.3.20](https://github.com/pi-rust/rpi-extension/releases/tag/rpi-voice-v0.3.20)
- [扩展目录](/extensions/catalog)

