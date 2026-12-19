# 从源码构建 WorkrPi

这一页面向想参与 WorkrPi 开发、打包或本地验证的读者。日常使用请从[安装与开始](./getting-started.md)开始。

## 仓库结构

| 模块 | 说明 |
| --- | --- |
| `apps/work-desktop` | 原生桌面工作台，使用独立 Cargo workspace |
| `apps/work-mobile` | Flutter 移动端（Android / iOS） |
| `apps/work-cli` | `rpi-work` 命令行与无头节点入口 |
| `crates/client/work-client`、`work-viewmodel` | 共享客户端、会话投影、转写与主题契约 |
| `crates/node/work-node-runtime`、`work-node-service`、`work-node-host` | 节点数据、Agent 执行与认证传输 |
| `crates/transport/work-pair-bridge` | 跨网配对转发服务 |
| `crates/foundation/work-plugin-api` | 桌面插件 API |
| `docs/` | 设计、架构、指南与验收记录 |

## 启动桌面端

在仓库根目录：

```sh
# 检测 rpi 并打开本机工作区
task desktop

# 打开布局样例
task desktop -- --sample

# 连接已有节点
task desktop -- --connect http://127.0.0.1:13031

# 未安装 Task 时
cargo run --locked --manifest-path apps/work-desktop/Cargo.toml
```

认证密码通过 `RPI_WORK_PASSWORD` 环境变量或 `.env.local` 提供。

### 平台要求

- **macOS**：使用 `runtime_shaders`，支持 Command Line Tools。打包会读取最低系统版本并生成带 Finder 图标和 ad hoc 签名的 `dist/WorkrPi.app`。
- **Ubuntu 24.04**：运行时需要 Vulkan 驱动。
- **Windows 发布构建**：需要 Windows SDK `fxc.exe`。
- **Linux 运行时**：中文界面需要系统 CJK 字体（如 `fonts-noto-cjk`）。

macOS 打包示例：

```sh
cargo build --manifest-path apps/work-desktop/Cargo.toml --release --locked
bash apps/work-desktop/bundle-macos.sh apps/work-desktop/target/release/work-desktop
open 'dist/WorkrPi.app'
```

设置 `WORKRPI_MACOS_SIGN_IDENTITY` 可以使用指定的钥匙串证书；无效身份会使打包失败。

## 开发检查

```sh
cargo fmt --manifest-path apps/work-desktop/Cargo.toml -- --check
cargo test --manifest-path apps/work-desktop/Cargo.toml
cargo clippy --manifest-path apps/work-desktop/Cargo.toml --all-targets -- -D warnings
```

工作区根目录的 Rust 测试与 CLI：

```sh
cargo run --locked -p work-cli --bin rpi-work -- --help
cargo run --locked -p work-cli --bin rpi-work -- projects
cargo run --locked -p work-cli --bin rpi-work -- sessions
cargo run --locked -p work-cli --bin rpi-work -- watch SESSION_ID
```

## 构建移动端

在 `apps/work-mobile` 中：

```sh
cd apps/work-mobile
flutter pub get
flutter analyze
flutter test
flutter run -d DEVICE_ID
```

推荐工具链：

- Flutter 3.50.1
- Dart 3.14
- JDK 21
- Android SDK 36
- NDK 28.2.13676358
- iOS 需要完整 Xcode、iOS SDK 和设备签名

跨网漫游还需要先构建 EasyTier Android 原生库：

```sh
bash scripts/ci/build-easytier-android.sh
```

不启用漫游的调试构建仍然可以直连。同步上游 `rpi-node` 连接模块与 Dart 绑定时，运行：

```sh
python3 scripts/ci/sync-rpi-node.py --source ../rpi-extension --update
```

## 本地数据与存储

开发构建和正式安装都使用用户主目录下的 WorkrPi 目录：

- `config/`：设置、连接、草稿、阅读位置、插件
- `data/node/`：项目、会话、资源副本、共享
- `runtime/`：受管 rpi 宿主版本
- `cache/updates/`：更新文件

测试时可用 `RPI_WORK_HOME` 指向临时目录，隔离配置与数据。无头回归脚本使用临时目录、随机回环端口和协议 fixture，不会触碰正式数据。

## 扩展与插件开发

- **WorkrPi 桌面插件**：TAR 归档 + `plugin.json`，可组合界面面板、Package、技能和预构建扩展。见[桌面插件开发](/plugins/authoring)。
- **rpi 原生扩展**：使用 Rust 和 `rpi-plugin-sdk` ABI 编写。见[扩展编写](/extensions/authoring)。
- **Agent Package**：组合常驻指令、技能、扩展和提示词命令。见 [Agent Packages](/packages/)。

## 架构与更多文档

仓库内保留了完整的设计与验收记录，适合深入了解实现：

- [架构总览](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/overview.md)
- [传输架构](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/transport.md)
- [实时通道、回执与断线恢复](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/realtime.md)
- [原生资源与源码服务](https://github.com/pi-rust/rpi-work/blob/main/docs/architecture/resources.md)
- [插件归档规范](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md)
- [开发规范](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/development-standards.zh-CN.md)
- [构建与平台产物](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/ci-builds.zh-CN.md)
- [文档导航](https://github.com/pi-rust/rpi-work/blob/main/docs/README.zh-CN.md)

## 贡献提示

- 提交代码前运行格式检查、相关测试和 Clippy。
- 涉及 Web、Android 或 UI 的改动应说明验证平台和未覆盖的边界。
- 不要把节点密码、模型密钥、签名材料或私钥提交到仓库。
- 历史设计、审查与归档文档只反映当时状态，使用方式以 `docs/guides/` 为准。
