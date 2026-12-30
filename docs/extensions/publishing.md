---
description: "为 rpi 扩展构建各平台归档，编写 rpi-extension.json，核对 SHA-256、标签及 GitHub Release 发布顺序。"
---

# 扩展打包与发布

这一页说明扩展如何构建跨平台预编译归档、编写 `rpi-extension.json` 清单、发布 GitHub Release，以及官方仓库的自动化发布流程。第三方扩展如何被官网目录收录，见 [如何收录](/ecosystem/submit)。

## 预编译分发协议 v1

`rpi install <包名>` 不依赖仓库的全局 latest Release，而是把 **Cargo 包名 + 版本** 映射到对应平台的动态库。

### 发现步骤

1. 通过 crates.io 解析包和版本；未指定版本时选择最新未撤回稳定版。包的 `repository` 元数据决定 GitHub 仓库。
2. 请求清单：

```text
https://github.com/<owner>/<repo>/releases/download/<package>-v<version>/rpi-extension.json
```

3. 要求 `schema_version == 1`，并核对 `name`、`version`、`repository`、`tag` 与解析结果一致。
4. 从 `targets` 中匹配**精确的目标三元组**（包括 libc/ABI 变体）。GNU 归档不能替代 musl，Windows MSVC 不能替代 GNU，x86_64 不能替代 aarch64。
5. 核对 `sdk.version`（实际编译进库的 SDK 版本）与 `sdk.plugin_abi` 是否与宿主兼容。
6. 下载对应归档，校验字节长度与 SHA-256，只解压声明的库文件，再校验库文件 SHA-256，最后交给原生事务安装器。

### 清单示例

```json
{
  "schema_version": 1,
  "name": "rpi-goal",
  "version": "0.1.7",
  "repository": "https://github.com/pi-rust/rpi-extension",
  "tag": "rpi-goal-v0.1.7",
  "source_commit": "0123456789abcdef0123456789abcdef01234567",
  "sdk": { "version": "0.31.0", "plugin_abi": 4 },
  "targets": {
    "x86_64-pc-windows-msvc": {
      "url": "https://github.com/pi-rust/rpi-extension/releases/download/rpi-goal-v0.1.7/rpi-goal-0.1.7-x86_64-pc-windows-msvc.zip",
      "format": "zip",
      "size": 123456,
      "sha256": "<64 lowercase hex>",
      "library": {
        "path": "rpi_goal.dll",
        "sha256": "<64 lowercase hex>"
      }
    }
  }
}
```

机器可读的 Schema：[rpi-extension.schema.json](https://github.com/pi-rust/rpi-extension/blob/main/docs/rpi-extension.schema.json)。

### Release 目录布局

```text
Release tag: rpi-goal-v0.1.7
  rpi-extension.json
  rpi-goal-0.1.7-x86_64-pc-windows-msvc.zip
  rpi-goal-0.1.7-x86_64-unknown-linux-gnu.tar.gz
  rpi-goal-0.1.7-aarch64-unknown-linux-gnu.tar.gz
  rpi-goal-0.1.7-x86_64-unknown-linux-musl.tar.gz
  rpi-goal-0.1.7-x86_64-apple-darwin.tar.gz
  rpi-goal-0.1.7-aarch64-apple-darwin.tar.gz
```

- 归档是扁平的，只包含该扩展的库文件；文件名由 Cargo library target 决定（Unix 带 `lib` 前缀），消费者应读取 `library.path` 而不是猜测。
- **必须先上传全部平台归档，最后上传 `rpi-extension.json`**。清单缺失表示该版本尚无完整预编译发布。
- 版本标签不可变。同一版本的归档必须保持相同字节。

### 声明支持平台

每个 crate 在 `Cargo.toml` 中声明：

```toml
[package.metadata.rpi.prebuilt]
supported-targets = [
  "x86_64-pc-windows-msvc",
  "x86_64-unknown-linux-gnu",
  "aarch64-unknown-linux-gnu",
  "x86_64-unknown-linux-musl",
  "x86_64-apple-darwin",
  "aarch64-apple-darwin",
]
```

- 当前官方构建覆盖：Windows x64、Linux GNU x64 / ARM64、Linux x64 musl、macOS Intel / Apple Silicon。
- 默认不包含 musl；需要 musl 的 crate 必须显式声明，并且不能混用 GNU 与 musl。
- 带原生依赖的 crate（例如 `rpi-voice` 依赖 ALSA、OpenSSL、sherpa-onnx）可能只支持 GNU。
- 附属运行时文件（如 Node 工作进程）由压缩包根目录的 `runtime-assets.json` 列出路径、大小和 SHA-256；单文件 ≤128 MiB，总量 ≤256 MiB，条目 ≤128。

## 官方仓库发布流程

`pi-rust/rpi-extension` 是这些扩展的 crates.io 发布者与 GitHub Release 发布者。主要入口：

### Version and publish crates（`release-cargo.yml`）

手动在 `main` 分派，`mode` 默认 `dry-run`：

- `dry-run`：生成候选版本、更新 changelog、运行 workspace 测试、检查 crate 打包，不做外部写入。
- `prepare`：执行同样检查并通过 PR 提交版本元数据，等待审阅和合并。
- `publish`：上传 crates，创建每个包的 `<package>-v<version>` 标签与 GitHub Release，并启动跨平台资产构建。

需要 `CARGO_REGISTRY_TOKEN` secret。若需要无人值守的版本 PR，可配置 `RELEASE_GITHUB_TOKEN`（细粒度 token：Pull requests write + Contents write）。部分发布失败时，可用 `mode=publish` 与 `source_ref=<原发布提交完整 SHA>` 在 `main` 重试剩余 crate。

### Publish GitHub extensions（`release-github.yml`）

不需要 crates.io token 的 GitHub-only 补发入口：

- 在 `main` 分派，`packages` 填 `all` 或逗号分隔的包名。
- 检查所有选中版本的标签；已有标签必须指向完全相同的源码提交，标签永不移动。
- 构建所有支持平台，校验后先上传归档再上传清单；任一平台失败都不会发布 draft Release。
- 不要与 `release-cargo.yml` 同批发布同一版本：`release-plz` 拥有那批标签。

```sh
gh workflow run release-github.yml --repo pi-rust/rpi-extension --ref main \
  -f packages=all
```

### 发布前要同步 catalog

更新扩展代码后：

1. 提升 Cargo 版本（或工作区继承版本）。
2. 运行 `python3 .github/scripts/sync-release-catalog.py`。
3. 提交同步后的 catalog 并推送。

### 可选 CDN / RustFS 镜像

GitHub Release 始终是权威来源。可以通过 Actions secrets 启用 S3 兼容镜像：

```text
RPI_RUSTFS_ENDPOINT
RPI_RUSTFS_BUCKET
RPI_RUSTFS_ACCESS_KEY
RPI_RUSTFS_SECRET_KEY
RPI_CDN_BASE_URL=https://assets.bigfisharc.cn
```

对象布局：

```text
rpi-package/releases/<package-tag>/rpi-extension.json
rpi-package/releases/<package-tag>/<archive>
rpi-package/releases/<bundle-tag>/rpi-packages.json
rpi-package/releases/<bundle-tag>/<archive>
rpi-package/releases/<web-tag>/rpi-web-release.json
rpi-package/releases/<web-tag>/<archive>
```

- 四组 RustFS 配置缺一不可，否则镜像步骤失败。
- 重跑 release 可补齐缺失的 CDN 对象；文件大小和 SHA-256 必须与已发布清单一致。
- 修复镜像可手动分派 `release-cdn.yml`，传入 `source_ref` 以及 `package_releases`、`bundle_tag` 或 `web_tag`。
- 客户端信任 GitHub 清单，把 CDN 当作可选的归档加速源。

### 其他可选发布输入

| 输入 | 用途 |
| --- | --- |
| `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` / `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET` | `rpi-provider` 的 Antigravity OAuth 登录 |
| `RPI_WEB_ANDROID_*` 七个 secret | 签名 Android APK 构建（keystore、密码、别名、证书指纹、默认与开发 origin） |

## 发布检查

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test --workspace
```

仓库级验证：

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py' -v
python3 .github/scripts/github-release.py plan --repository pi-rust/rpi-extension
```

`plan` 只打印选择结果和源码元数据，不会创建发布或标签。

## 安装验证

用已发布的 `rpi-todo` 验证预编译安装。

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

验证自己的扩展时，在扩展 crate 根目录用 `rpi install --path . --force` 构建本地版本。发布到 crates.io 后可用 `rpi install my-extension --build --force` 检查源码安装，将 `my-extension` 替换为实际包名。

## 第三方扩展

第三方扩展可以使用相同协议：把 `rpi-extension.json` 和平台归档上传到 `<name>-v<version>` GitHub Release，并让 Cargo 包的 `repository` 指向你的仓库，用户即可：

```sh
rpi install my-extension --github owner/repo --version 1.0.0
```

要让扩展出现在官网扩展目录中，还需要满足收录要求并添加 `rpi-extension` topic。完整步骤见 [如何收录](/ecosystem/submit)。
