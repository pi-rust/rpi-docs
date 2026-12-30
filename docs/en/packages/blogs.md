---
description: "Set up the blogs package to draft and review Markdown posts. Inspect its default and optional skills, native extensions and review command."
---

# blogs Blog Writing Package

`blogs` is an Agent collection package for blog writing, content planning, and review. Its resources come from a fixed commit in the neighboring `blogs` project (`36ac7055fd7489db2aae17d1e1fc41ddec51fd54`), reusing the same writing and acceptance workflow; the `review` entry point connects the review instructions to the existing writing router and review methods.

## Installation and Usage

The release supports Apple Silicon macOS and Windows x64. Open a terminal in your writing project.

```sh
rpi package install blogs --version 0.1.0
```

If the GitHub download times out, use the official mirror for this release.

```sh
rpi package install blogs --manifest https://assets.bigfisharc.cn/rpi-package/releases/blogs-v0.1.0/release.json
```

On a slow connection, download `release.json` and the ZIP for your platform from [blogs-v0.1.0](https://github.com/pi-rust/rpi-package/releases/tag/blogs-v0.1.0). Put both files in an empty directory under their original names and run `python3 -m http.server 8000 --bind 127.0.0.1` there. In your project terminal, run `rpi package install blogs --manifest http://127.0.0.1:8000/release.json`, then stop the server.

After installation, inspect the package and start a JSONL RPC session.

```sh
rpi package inspect blogs --scope global
rpi run package blogs
```

Or select the primary package `blogs` and the required skills in WorkrPi Resource Configuration.

Review command:

```sh
python3 /path/to/rpi-package/scripts/package_command.py \
  --rpi /path/to/demo/rpi blogs review \
  --args '{"path":"content/blog/ddd-architecture.md"}'
```

The articles, Zola site, project scripts, and the user's own MCP configuration required for writing and acceptance are provided by the workspace and runtime environment.

## Package Contents

| Path | Contents |
| --- | --- |
| `instructions/SYSTEM.md` | The original project's `.rpi/SYSTEM.md`, preserved byte for byte |
| `skills/` | 11 default Skills, including `write-router`'s 6 on-demand topic modes and supporting files |
| `optional-skills/` | 13 on-demand Skills and supporting files |
| `extensions.lock.json` | Release versions, archive, and library checksums for 4 extensions |
| `extensions/` | Native libraries installed per target platform at build time |
| `commands/review.md` | Connects the `review` instruction to the existing blog review workflow |

The prebuilt extensions include `rpi-mcp-adapter`, `rpi-voice`, `rpi-webfetch`, and `rpi-websearch`. The new MCP adapter tools are named `mcp_list`, `mcp_call`, `mcp_resource`, and `mcp_request`. `skills/.ignore` keeps `skills/README.md` for indexing purposes so that precise discovery registers only actual Skills.

| Setting | Contents |
| --- | --- |
| Tools | `read`, `bash`, `edit`, `write`, `docs`, `websearch`, `webfetch`, `mcp_list`, `mcp_call`, `mcp_resource`, `mcp_request` |
| Command | `review` (`path` string argument) |
| Release | Pushing the `blogs-v0.1.0` tag triggers a GitHub Release; produces the release manifest and two ZIPs for Apple Silicon macOS and Windows x64 |

## Local Verification

```sh
python3 scripts/build_package.py blogs --out dist
python3 scripts/smoke_blogs.py \
  --rpi /path/to/rpi \
  --blogs /path/to/blogs
```

`smoke_blogs.py` verifies the Skills and system prompt in the archive byte for byte, validates the SHA-256 of the 4 platform extensions, installs over local HTTP and uses a test model to drive the host to read the installed writing router and review rules, and also verifies session recovery.

## Related Reading

- [Skill Catalog: blogs domain](/en/skills/catalog#blogs)
- [rpi-package Packaging and Publishing](./authoring.md)
