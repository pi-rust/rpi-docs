# 编写模型 Provider 与 OAuth 扩展

Provider 负责把模型请求转换为供应商协议，并将回复转换为 rpi 的消息和流式事件。OAuth 扩展处理授权、刷新与撤销。两者使用不同注册接口，可以在同一个动态库中提供。本页以 [rpi v1.4.0](https://github.com/bigfish1913/pi-rust/tree/v1.4.0) 为准。

| 需求 | 建议入口 | 成功标志 |
| --- | --- | --- |
| 只改兼容服务的地址、模型名、密钥来源 | [配置 models.json](/rpi/configuration) | 能选中模型，实际请求到达正确的端点 |
| 分发一组模型、实现协议差异或特殊推理逻辑 | 开启 SDK 的 `provider` 功能，注册推理实现与模型目录 | 能收到首段增量、完整结果和唯一终态 |
| 新增浏览器或设备登录 | [注册 OAuth 回调](#oauth) | 能登录、刷新、撤销，失败时不破坏已有凭据 |
| 直接使用现有供应商 | [官方 rpi-provider 扩展](./packages/rpi-provider.md) | 安装后按供应商 ID 配置和验证 |

## 可运行的离线 Provider {#demo}

`rpi-demo-provider` 用本地 `FauxProvider` 返回预设消息。它展示目录声明、工厂和工具结果回传，无需启动 HTTP 服务。`BASE` 仅用来构造模型描述，示例不会连接此地址。演示代码不会把提示词发给外部模型。

### Cargo.toml

<<< @/../examples/rpi-demo-provider/Cargo.toml

### src/lib.rs

<<< @/../examples/rpi-demo-provider/src/lib.rs

### 验证三种状态

在 [rpi-docs 仓库](https://github.com/pi-rust/rpi-docs) 根目录，用 rpi `1.4.0` 和 Rust `1.89` 或更新版本执行。首次构建可能需要联网。下面的 Bash 命令适用于 macOS 和 Linux。

```bash
cargo build --locked --manifest-path examples/rpi-demo-provider/Cargo.toml --target-dir examples/target
suffix=so
if [ "$(uname -s)" = Darwin ]; then suffix=dylib; fi
lib="./examples/target/debug/librpi_demo_provider.$suffix"
rpi --offline --local-only --no-session --extension "$lib" \
  --provider docs-demo --model demo --mode json -p demo
```

1. **只加载 Provider**。最后一行的 `outcome` 为 `completed`，`finalText` 是 `Demo ready`。这一步验证实现与目录能被宿主解析。
2. **同时加载工具**。在仓库根目录运行 `python3 examples/check_extension.py`。脚本构建并加载两个库，选择 `text_stats`。当最后一条消息来自用户且工具可用时，演示模型请求统计固定文本 `你好 rpi`，与用户实际输入无关。
3. **收到工具结果**。第二次请求的末尾是 `Message::ToolResult`，工厂返回的脚本读取结果并结束，预期输出 `bytes=10, scalars=6, lines=1`。失败时返回提示，不反复调用同一个失败工具。完整事件见[第一个工具扩展](./first-tool.md#load)。

## 注册模型目录和执行实现 {#register}

单个 Provider 可以用 `export_provider!`。多供应商动态库只导出一次 `export_plugin!`，再在根注册函数中为每个供应商调用 `rpi_plugin_sdk::provider::register` 或 `register_with_context`。每个供应商保留独立的 ID、目录与认证配置。

| 字段或接口 | 约束 |
| --- | --- |
| `id` | 声明、注册参数和 `Model.provider` 三者一致。模型本身的 `id` 是向服务端发送的模型名 |
| `models` | 用 `Model::new` 构造完整 `rpi_ai::Model` 并序列化。这里不能直接粘贴 `models.json` 的简写条目 |
| `apiKeyEnv` | 可选的凭据环境变量名。目录中不放密钥或私密请求头 |
| `requiresAuth` | 默认 `true`。匿名服务必须显式设为 `false`，协议客户端也必须支持匿名请求 |
| `declare` | SDK 将清单放入 `providers` 数组。目录和同一扩展成功注册的实现配对。重复 ID 保留先注册的实现及其目录 |
| `register_streaming_provider` | SDK 优先注册流式回调。旧宿主若仅有 `register_provider`，退回一次性响应。两者均不可用时注册失败 |

### 工厂如何选

- 普通 `Factory` 接收 `&Model` 和 `&SimpleStreamOptions`，返回 `Arc<dyn Provider>`。上面的离线实现使用这个接口。
- 需要复用运行时、HTTP 客户端或返回构建错误时，使用 `export_provider_with_context!`。`ContextFactory` 额外接收 `&ProviderContext`，返回 `Result<Arc<dyn Provider>, String>`。旧宿主缺少生命周期槽位时，SDK 走兼容注册路径。
- OpenAI 兼容服务可用 `context.completions(model, options, anonymous)`。`rpi_plugin_sdk::provider::completions` 也返回 `Result`。直接把返回 `Result` 的函数当作普通 `Factory` 会发生类型不匹配。

### 请求、流式输出与取消

1. 宿主根据供应商、API 和模型 ID 恢复实际执行所需的端点、请求头和凭据。公开模型说明可以显示 `base_url`，不包含私密请求头。扩展使用本次传入的 `model` 和 `options`。
2. 在生成期间发送增量。流式文本、思考、工具调用和参数分片都要保留各自的内容索引。生成结束时通过 `out` 返回完整助手消息，保证终态只出现一次。
3. 取消时停止网络读取和生产工作，及时释放资源。同步请求函数返回后禁止继续调用 `emit`。使用注册级资源时按[两阶段卸载](./lifecycle.md#unload)停止新请求并等待在途工作退出。
4. `/reload` 后重新检查当前模型和实际请求。若当前扩展供应商消失或无法重新解析，宿主会报告错误并保留旧会话。不要通过修改公开模型描述来替换私有执行绑定。

## 凭据解析与排查 {#credentials}

对于扩展声明的供应商，依次检查当前选定供应商的 `--api-key`、`auth.json` 中的可用密钥或 OAuth、`models.json`、声明的 `apiKeyEnv` 和显式允许的匿名访问。同一种协议可对应多个供应商。使用 OpenAI 兼容协议不代表可以自行读取 `OPENAI_API_KEY`。

```sh
rpi --list-models docs-demo
rpi auth check --provider docs-demo --json
```

这两条命令假设示例已经位于宿主会发现的扩展路径中。只在上一条命令使用过 `--extension` 时，后续进程不会自动保留那次加载。检查自己的供应商时请替换 ID。演示供应商的预期结果为 `{"ready":true,"provider":"docs-demo","source":"anonymous"}`。

`--list-models` 能列出未登录的模型。`auth check` 只核对本地认证状态，不请求远端、不刷新令牌。退出码 `0` 表示就绪、`1` 表示缺少凭据、`2` 表示配置错误。实际端点是否可达、模型是否有权限，需用受控请求验证。不要把真实令牌写入命令历史、模型消息、工具结果、错误文本或日志。

## OAuth 注册与交互 {#oauth}

OAuth 接口仍处于实验阶段。只有确实需要平台登录流程时才注册 `register_oauth_provider`。以下是虚构供应商的声明示例，`example-platform` 用于演示字段关系。

```json
{
  "id": "example-platform",
  "displayName": "Example Platform",
  "scopes": ["models:read"],
  "supportsPkce": true,
  "capabilities": ["authorization_code", "refresh", "revoke"]
}
```

宿主只将请求交给已经注册且 ID 匹配的回调。扩展负责平台特有的浏览器或设备流程、回调解析、授权码校验、PKCE 和 `state`。宿主负责展示交互、保存标准凭据和命令生命周期。登录开始时收到的请求如下。

```json
{"action":"begin","providerId":"example-platform","input":{}}
```

如果还需要用户操作，回调可返回以下交互说明。这里用纯说明文字演示结构。

```json
{"version":1,"kind":"interaction","payload":{"display":{"title":"Example Platform","instructions":["Complete sign-in in the browser."]}}}
```

| 命令 | 宿主与扩展的交互 | 失败处理 |
| --- | --- | --- |
| `rpi auth login --provider example-platform` | `begin` 可直接返回 `credential` 或先返回 `interaction`。命令行读取非空输入后以 `input.value` 调用 `exchange`，可以继续交互 | 空输入、`error`、无效响应或只有 `success` 而没有凭据时，登录不会保存新凭据 |
| `rpi auth refresh --provider example-platform` | 以 `input.credential` 传递已保存的凭据，`refresh` 返回更新后的 `credential` | 先检查供应商 ID、刷新回调与到期时间，避免并发重复刷新 |
| `rpi auth logout --provider example-platform` | 已存 OAuth 凭据时先调用 `revoke`，收到 `success` 后删除本地记录 | 回调不可用或撤销失败时保留记录。移除保存在本机的 API Key 不会清除环境变量或模型配置 |

### 响应字段与取消

响应显式填写 `version: 1`，`kind` 取 `interaction`、`credential`、`success` 或 `error`，业务字段放在 `payload`。`credential` 的 `access` 必须是非空字符串，`refresh` 是刷新凭据，`expires_at` 是整数 Unix 秒。平台返回的字段名或毫秒时间戳应在扩展内转换。凭据仅走认证通道。

需要中断长时间等待时，使用 SDK 的 `register_oauth_provider_cancellable`，在支持取消的调用中检查 `OAuthRequestControl::poll_cancelled`。取消后停止工作并返回非零状态。旧宿主回退到普通回调时无法保证中断。在命令行登录和同步 RPC 路径中，不要依赖交互终端的 Esc 取消行为。

## 接入验收 {#acceptance}

| 场景 | 测试方法 | 通过条件 |
| --- | --- | --- |
| 注册、回退和卸载 | 用真实动态库分别在支持流式和只支持普通注册的宿主测试 | 能按能力注册，缺少必要接口时返回错误，卸载后无迟到回调 |
| 分段流式响应 | 让本地测试服务等待客户端收到首段再发下一段，并把 UTF-8 字符拆在两个块中 | 首段及时可见，最终文本、工具参数和用量一致，只有一个终态 |
| 取消和 HTTP 401 | 在响应未结束时取消，再单独模拟未授权 | 请求能退出，允许保留部分输出，错误不包含凭据 |
| 凭据隔离与重载 | 为两个供应商配置不同测试端点和虚构凭据，切换模型再重载 | 每个端点只收到属于自己的认证头，公开目录不泄露请求头 |
| OAuth | 模拟交互、刷新失败、取消和撤销失败 | 不保存取消后返回的凭据，撤销失败时仍能恢复原认证 |

在 `pi-rust` 的 `v1.4.0` 源码根目录运行以下离线逻辑测试。首次构建可能下载依赖。它们验证 SDK 回退、工厂、流式传输和本地 OAuth 协议。接入真实服务时还应单独核对供应商行为与使用费用。

```sh
cargo test --locked -p rpi-plugin-sdk --features provider --test provider_export --test provider_context_export
cargo test --locked -p rpi-plugin-sdk --features provider --lib provider::
cargo test --locked -p rpi-extensions --lib oauth
```

[Provider 注册源码](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-plugin-sdk/src/provider.rs) · [认证命令](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-cli/src/auth.rs) · [OAuth 请求与响应](https://github.com/bigfish1913/pi-rust/blob/v1.4.0/crates/rpi-extensions/src/oauth.rs) · [官方多供应商实现](https://github.com/pi-rust/rpi-extension/tree/rpi-provider-v0.1.17/packages/rpi-provider)
