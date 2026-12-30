---
description: "Build platform archives for rpi extensions, write rpi-extension.json and verify checksums, version tags and GitHub release order."
---

# Packaging and Publishing Extensions

This page explains how extensions build cross-platform prebuilt archives, write the `rpi-extension.json` manifest, publish GitHub Releases, and how the official repository's automated release pipeline works. For how third-party extensions get listed in the official catalog, see [How to get listed](/en/ecosystem/submit).

## Prebuilt distribution protocol v1

`rpi install <package>` does not rely on a repository-wide latest Release; instead it maps a **Cargo package name + version** to the dynamic library for the matching platform.

### Discovery steps

1. Resolve the package and version through crates.io; when no version is specified, pick the newest non-yanked stable version. The package's `repository` metadata determines the GitHub repository.
2. Request the manifest:

```text
https://github.com/<owner>/<repo>/releases/download/<package>-v<version>/rpi-extension.json
```

3. Require `schema_version == 1` and verify that `name`, `version`, `repository`, and `tag` match the resolved result.
4. Match an **exact target triple** from `targets` (including libc/ABI variants). A GNU archive cannot stand in for musl, Windows MSVC cannot stand in for GNU, and x86_64 cannot stand in for aarch64.
5. Check whether `sdk.version` (the SDK version actually compiled into the library) and `sdk.plugin_abi` are compatible with the host.
6. Download the matching archive, verify byte length and SHA-256, extract only the declared library file, verify that library file's SHA-256, and finally hand off to the native transactional installer.

### Manifest example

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

Machine-readable schema: [rpi-extension.schema.json](https://github.com/pi-rust/rpi-extension/blob/main/docs/rpi-extension.schema.json).

### Release directory layout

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

- Archives are flat and contain only that extension's library file; file names are determined by the Cargo library target (with a `lib` prefix on Unix), and consumers should read `library.path` rather than guessing.
- **All platform archives must be uploaded first, and `rpi-extension.json` last.** A missing manifest means that version has no complete prebuilt release yet.
- Version tags are immutable. Archives for the same version must keep identical bytes.

### Declaring supported platforms

Each crate declares this in `Cargo.toml`:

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

- Current official builds cover: Windows x64, Linux GNU x64 / ARM64, Linux x64 musl, and macOS Intel / Apple Silicon.
- musl is not included by default; crates that need musl must declare it explicitly, and GNU and musl must not be mixed up.
- Crates with native dependencies (for example `rpi-voice`, which depends on ALSA, OpenSSL, and sherpa-onnx) may support GNU only.
- Auxiliary runtime files (such as a Node worker process) are listed in `runtime-assets.json` at the archive root with path, size, and SHA-256; ≤128 MiB per file, ≤256 MiB total, ≤128 entries.

## Official repository release process

`pi-rust/rpi-extension` is the crates.io publisher and GitHub Release publisher for these extensions. Main entry points:

### Version and publish crates (`release-cargo.yml`)

Manually dispatched on `main`; `mode` defaults to `dry-run`:

- `dry-run`: generate candidate versions, update the changelog, run workspace tests, and check crate packaging without any external writes.
- `prepare`: run the same checks and submit version metadata via a PR, then wait for review and merge.
- `publish`: upload crates, create a `<package>-v<version>` tag and GitHub Release for each package, and start cross-platform asset builds.

Requires the `CARGO_REGISTRY_TOKEN` secret. For unattended version PRs, configure `RELEASE_GITHUB_TOKEN` (fine-grained token: Pull requests write + Contents write). If part of a publish fails, you can retry the remaining crates on `main` with `mode=publish` and `source_ref=<full SHA of the original release commit>`.

### Publish GitHub extensions (`release-github.yml`)

A GitHub-only re-publish entry point that needs no crates.io token:

- Dispatch on `main` with `packages` set to `all` or a comma-separated list of package names.
- Check tags for all selected versions; an existing tag must point to exactly the same source commit, and tags never move.
- Build all supported platforms, verify, then upload archives before the manifest; if any platform fails, no draft Release is published.
- Do not publish the same version with both `release-cargo.yml` and this workflow in the same batch: `release-plz` owns those tags.

```sh
gh workflow run release-github.yml --repo pi-rust/rpi-extension --ref main \
  -f packages=all
```

### Sync the catalog before releasing

After updating extension code:

1. Bump the Cargo version (or the workspace-inherited version).
2. Run `python3 .github/scripts/sync-release-catalog.py`.
3. Commit the synced catalog and push.

### Optional CDN / RustFS mirror

GitHub Releases are always the authoritative source. An S3-compatible mirror can be enabled through Actions secrets:

```text
RPI_RUSTFS_ENDPOINT
RPI_RUSTFS_BUCKET
RPI_RUSTFS_ACCESS_KEY
RPI_RUSTFS_SECRET_KEY
RPI_CDN_BASE_URL=https://assets.bigfisharc.cn
```

Object layout:

```text
rpi-package/releases/<package-tag>/rpi-extension.json
rpi-package/releases/<package-tag>/<archive>
rpi-package/releases/<bundle-tag>/rpi-packages.json
rpi-package/releases/<bundle-tag>/<archive>
rpi-package/releases/<web-tag>/rpi-web-release.json
rpi-package/releases/<web-tag>/<archive>
```

- All four RustFS settings are required; otherwise the mirror step fails.
- Re-running a release backfills missing CDN objects; file sizes and SHA-256 must match the published manifest.
- To repair the mirror, manually dispatch `release-cdn.yml` with `source_ref` plus `package_releases`, `bundle_tag`, or `web_tag`.
- Clients trust the GitHub manifest and treat the CDN as an optional archive accelerator.

### Other optional release inputs

| Input | Purpose |
| --- | --- |
| `RPI_ANTIGRAVITY_OAUTH_CLIENT_ID` / `RPI_ANTIGRAVITY_OAUTH_CLIENT_SECRET` | Antigravity OAuth login for `rpi-provider` |
| Seven `RPI_WEB_ANDROID_*` secrets | Sign Android APK builds (keystore, passwords, alias, certificate fingerprint, default and dev origins) |

## Release checks

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test --workspace
```

Repository-level verification:

```sh
python3 -m unittest discover -s .github/scripts -p 'test_*.py' -v
python3 .github/scripts/github-release.py plan --repository pi-rust/rpi-extension
```

`plan` only prints the selection results and source metadata; it does not create releases or tags.

## Install verification

Verify prebuilt installation with the published `rpi-todo` extension.

```sh
rpi install rpi-todo --github pi-rust/rpi-extension --version 0.3.7
```

To test your own extension, run `rpi install --path . --force` at the root of its crate. After publishing to crates.io, check the source install with `rpi install my-extension --build --force`, substituting your actual crate name.

## Third-party extensions

Third-party extensions can use the same protocol: upload `rpi-extension.json` and the platform archives to a `<name>-v<version>` GitHub Release, and point your Cargo package's `repository` at your own repository, then users can run:

```sh
rpi install my-extension --github owner/repo --version 1.0.0
```

To have an extension appear in the official extension catalog, you also need to meet the listing requirements and add the `rpi-extension` topic. See [How to get listed](/en/ecosystem/submit) for the full steps.
