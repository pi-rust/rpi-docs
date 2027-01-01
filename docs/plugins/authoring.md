---
description: "编写 WorkrPi 插件清单 plugin.json，声明桌面入口、面板权限与原生依赖，打包 TAR 并在本机验证。"
---

# WorkrPi 插件编写与发布

打开[插件扩展地图](./map.md)，从桌面界面定位挂载位置，查看面板接口、权限要求和清单示例。

WorkrPi 插件是一份未压缩的 POSIX ustar TAR 归档。归档根目录必须有 JSON 清单 `plugin.json`，可以包含：

- 桌面界面贡献（斜杠命令模板、设置面板、侧栏入口、交互面板）
- 原生 Agent Package、独立 Skill
- 预构建的 rpi 扩展（按平台/架构）
- 对已安装全局资源的精确引用

完整规范见仓库的 [PLUGIN_SPEC.md](https://github.com/pi-rust/rpi-plugins/blob/main/docs/PLUGIN_SPEC.md)，WorkrPi 侧归档规范见 [work-plugin-spec](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md)。

## 仓库布局

```text
Cargo.toml                         # workspace 与共享依赖
Cargo.lock                         # CI 使用 --locked
crates/
  review-core/                     # 与宿主无关的逻辑
  review-extension/                # rpi cdylib 扩展
plugins/<id>/
  plugin.json
  screenshots/                     # 3–10 张发布 PNG
  resources/                       # Package / Skill / 原生库
  panels/                          # 可选：交互面板 component.json 与 HTML
scripts/pack.py                    # 组装 TAR 与 SHA-256
```

需要原生代码时，在 `crates/` 添加 `cdylib`，通过锁定的 `rpi-plugin-sdk` 注册工具、命令或钩子；纯界面和文本资源不需要新 crate。使用 Rust 1.88+ 和 Python 3.10+。

## `plugin.json` 清单

| 字段 | 规则 |
| --- | --- |
| `schemaVersion` | `1` 或 `2`；v2 支持桌面挂载点和原生资源依赖 |
| `id` | 稳定插件 ID；单段或点分多段，最长 64 字节；每段小写字母开头，只含小写字母、数字、连字符，段末为字母或数字 |
| `version`、`name` | SemVer 发行版本与非空单行中文展示名；同 ID 同版本的 TAR 字节必须一致 |
| `engines.work` | 兼容的 WorkrPi 版本范围，Cargo SemVer 语法 |
| `resources` | 可选，最多 16 项；每种资源名唯一 |
| `contributions` | 可选；v1 最多 8 项，v2 最多 32 项；每项有唯一稳定的 `id` 与 `type` |
| `screenshotCapture` | 源码清单的截图采集配方；稳定发行必填，打包时移除 |
| `nameEn`、`descriptionZh`、`descriptionEn` | 官网双语文案；打包时移除 |

清单至少要有一项资源、界面贡献或 v2 原生资源依赖。

### 资源来源

| `kind` | `source` 约定 |
| --- | --- |
| `package` | `{"type":"bundled","path":"resources/review-kit"}`，目录内包含原生 `prompts/`、`skills/`、`themes/` 等 Package 内容 |
| `skill` | `{"type":"bundled","path":"resources/review-checklist"}`，目录根包含 `SKILL.md`，YAML `name` 与资源名一致，`description` 非空 |
| `extension` | `{"type":"prebuilt","targets":{"macos-aarch64":"resources/native/macos-aarch64/libexample.dylib"}}`，每个平台架构指定独立构件路径 |
| 任意种类 | `{"type":"global","sha256":"<64 位十六进制>"}`，复用本机已安装的精确资源；摘要来自 `rpi package list --scope global` 等命令 |

### 界面贡献

- `promptTemplate`：`command`（不含 `/`）、`label`、`text`，在斜杠菜单中把模板填入草稿。
- `settingsPanel`：`title` 与 `fields` 数组（1–8 个只读字段，每项为 `{ "label": "字段名", "text": "说明内容" }`），在插件卡片中显示使用说明。例如 `{"title":"使用示例","fields":[{"label":"入口","text":"在项目树中打开插件面板。"}]}`。
- `ui`：v2 可通过 `sidebar.entries` 在左侧项目导航添加入口；支持 `sidebar.rail.actions` 的宿主还能显示左栏图标（如 `icon: "clock"`），通过 `openPanel` 打开同插件的 `inspector.tabs` 页签。

### 清单示例

以下示例基于官方 `review-workbench` 插件（节选字段）：

```json
{
  "schemaVersion": 1,
  "id": "review-workbench",
  "version": "0.1.2",
  "name": "评审工作台",
  "engines": { "work": ">=0.1.38, <0.2.0" },
  "resources": [
    {
      "kind": "package",
      "name": "review-workbench-kit",
      "version": "0.1.0",
      "source": { "type": "bundled", "path": "resources/review-kit" }
    },
    {
      "kind": "skill",
      "name": "review-workbench-checklist",
      "version": "0.1.0",
      "source": { "type": "bundled", "path": "resources/review-checklist" }
    }
  ],
  "contributions": [
    {
      "id": "review-plan",
      "type": "promptTemplate",
      "command": "review-plan",
      "label": "拟定评审计划",
      "text": "请根据当前改动列出评审计划，包含预期行为、边界条件和回归测试。"
    },
    {
      "id": "usage",
      "type": "settingsPanel",
      "title": "使用评审工作台",
      "fields": [
        { "label": "桌面模板", "text": "在输入框选择 /review-plan 把评审计划填入草稿。" }
      ]
    }
  ]
}
```

- `schemaVersion` 1 与 2 的主要差异是 v2 支持桌面挂载点（如 `sidebar.entries`、`sidebar.rail.actions`）与原生资源依赖；两者都可以携带 `resources` 与 `contributions`。
- 清单至少声明一项资源、界面贡献或 v2 原生资源依赖。
- `screenshotCapture`（本地截图配方）与 `nameEn` / `descriptionZh` / `descriptionEn`（官网上架文案）在打包时会从 TAR 的安装清单中移除。

### 交互面板

在插件目录添加 `panels/component.json`，其 ID/版本与插件清单一致，`panels[].entry` 指向 `panels/` 下的 HTML（单入口 ≤64 KiB）。面板通过宿主能力桥调用：

- 文件：读取、搜索、保存
- 任务：运行、查询状态、观察工作区
- 存储：插件本地存储读写删
- 草稿：`desktop.insertDraft`
- 网络：受限 GET
- 调度：`node.scheduler.*` 等
- 浏览器：`desktop.browser.*` 分类权限（见[内嵌浏览器与网页自动化](/workrpi/desktop/browser)）
- 用量：`desktop.usageNodes`、`desktop.queryUsageEntries`
- Chromium：`desktop.chromium`

面板必须在导入预览中声明并让用户授权；之后可在插件详情页撤销面板授权。能力不可用或权限不足时，宿主拒绝调用。

### 从项目面板调用宿主能力 {#panel-call}

如果只是想让 Agent 打开已安装的面板，使用[桌面工具](./usage.md#agent)。下面演示相反的方向。用户在插件面板里点一次按钮，插件向当前会话的输入框追加一句话，等待用户检查并发送。

示例针对 [WorkrPi v0.1.71 的 SDK](https://github.com/pi-rust/rpi-work/tree/v0.1.71/crates/foundation/work-plugin-api/sdk)。在已有 `scope: "project"` 的 `inspector.tabs` 面板中，让 `plugin.json` 的贡献 ID 与 `panels/component.json` 中的面板 ID 对应，面板入口设为 `main.html`。以下片段是组件清单中的 `actions` 字段，已有动作时合并到同一对象里。

```json
{
  "actions": {
    "draft": {"capability":"desktop.insertDraft","localOnly":true}
  }
}
```

将 SDK 的 `work.mjs` 复制为 `panels/client/work.mjs`，在 `panels/client.json` 中将它绑定到 HTML 入口。

```json
{"main.html":{"module":"client/work.mjs"}}
```

在 `panels/main.html` 中先注册 `work-ready` 监听器。握手完成后启用按钮，只有用户点击时才调用 `draft`。

```html
<button id="append" disabled>写入草稿</button>
<output id="status" aria-live="polite"></output>
<script>
  window.addEventListener('work-ready', ({ detail: work }) => {
    work.onEvent(event => {
      if (event.type !== 'theme') return
      document.documentElement.dataset.theme = event.mode
      document.documentElement.style.colorScheme = event.mode
    })
    const button = document.querySelector('#append')
    const status = document.querySelector('#status')
    button.disabled = false
    button.onclick = async () => {
      button.disabled = true
      try {
        const result = await work.call('draft', { text: '请检查当前项目的测试覆盖范围。' })
        status.textContent = result.inserted ? '已写入，请检查后发送' : '请检查输入框'
      } catch {
        status.textContent = '请检查草稿、当前项目和面板授权，再决定是否重试'
      } finally {
        button.disabled = false
      }
    }
  }, { once: true })
</script>
```

`work.call` 的第一个参数是动作 ID `draft`，授权对象是 `desktop.insertDraft`。打包并导入后，在本机项目中打开面板，核对点击一次只追加一条草稿，消息没有自动发送。若返回超时，先检查输入框，避免重复追加。

| 需求 | v0.1.71 的能力与限制 |
| --- | --- |
| 读项目文件 | `desktop.files.read` 使用项目相对路径和 UTF-8 字节偏移 `offset`。按 `nextOffset` 翻页直到 `null`，每页核对 `sha256`，文件改变时重新读取 |
| 写已有文件 | `desktop.files.save` 传 `path`、`expectedSha256` 和完整 `content`。需要原生确认，最多 8192 字节，不能把第一页内容当作全文覆盖 |
| 运行检查 | `desktop.tasks.run` 传 `suite`，可选 `git`、`cargo`、`npm`、`python`。核对原生确认框，保存返回的 `id`，再用 `desktop.tasks.status` 查询并比对 ID |
| 观察工具活动 | `desktop.observeTools` 传 `subscribe: true`，读取最近最多 12 项工具的 ID、名称与状态。结束时传 `subscribe: false`。它不提供工具参数、结果或执行权限 |
| 发起独立模型请求 | `desktop.agent.run` 需要用户确认，使用独立无工具会话并产生模型用量。`desktop.openProjectSession` 用于打开或复用项目会话并按需填草稿 |

表中每种能力都要按插件实际需要单独声明和授权。文件、任务和独立模型调用要求绑定本机项目。SDK 最多同时等待 8 个请求，默认等待 240 秒。超时仅结束客户端等待。详见[版本对应的面板协议与能力表](https://github.com/pi-rust/rpi-work/blob/v0.1.71/crates/foundation/work-plugin-api/sdk/README.md)。

## 打包

TAR 限制：≤32 MiB、≤512 条记录、`plugin.json` ≤64 KiB。路径使用可移植 ASCII 文件名，最多 12 层 / 160 字节；每段允许字母、数字、点、下划线和连字符，禁止前导点、尾随点、Windows 保留名、大小写冲突、`..`、链接、特殊条目、PAX/GNU 扩展头和拼接归档。

本地构建（以 Apple Silicon macOS 为例）：

```sh
cargo build --release --locked --workspace --target aarch64-apple-darwin
mkdir -p build/native/macos-aarch64
cp target/aarch64-apple-darwin/release/*.dylib build/native/macos-aarch64/
python3 scripts/pack.py --target macos-aarch64
```

- 单平台包文件名以 `-local.tar` 结尾，仅用于测试；完整包省略 `--target`，读取 `build/native/<平台>-<架构>/` 下的构件。
- macOS 库为 `.dylib`，Linux 为 `.so`，Windows 为 `.dll`，需输出到 Cargo `release/` 根目录。
- 也可以直接使用未压缩 ustar 手动打包，确保 `plugin.json` 在根目录。

## 截图与官网文案

每个插件准备 3–10 张真实桌面截图（16:9 横图，推荐 1920×1080，单张 ≤5 MiB），放在 `plugins/<id>/screenshots/`。清单中的 `screenshotCapture` 记录：

- `setup`：安装后需要的准备工作（测试项目、演示数据、启用的原生资源）
- `screenshots[]`：`file`（小写字母、数字、连字符 PNG）、`alt`（≤200 字符）、`steps`、`expect`

稳定发行要求截图齐全，预览版可先发布安装包。画面必须来自真实运行的插件和可公开的示例数据。

## 本地安装与验证

在 WorkrPi「设置 → 集成 → 资源目录 → 已安装 → 插件」导入 TAR，或：

使用前面清单的 ID、版本和 `--target` 举例。请按 `dist/` 中的实际文件名调整。

```sh
rpi-work install ./dist/review-workbench-0.1.2-macos-aarch64-local.tar
rpi-work list
```

安装时核对 ID、版本、范围、归档 SHA-256、随包资源和权限。升级时递增清单版本；若更改了同名原生资源，需先通过 rpi 原生资源管理器处理已有版本与引用，或改用新资源名。

## 发布与 CDN

- 推送 `<插件 ID>-v<清单版本>` 标签发布稳定版（如 `agent-group-chat-v0.3.2`），`-preview` 后缀发布预览版。标签中的 ID 与版本必须与同一提交中的一个 `plugin.json` 一致。
- GitHub Actions 在 macOS、Linux、Windows 的 ARM64 与 x86_64 六个平台测试并构建 workspace；全部通过后生成多平台 TAR、`.sha256`、安装索引、截图索引和 PNG。
- 独立发行下载路径：`/releases/download/<tag>/<id>-<version>.tar`。
- 稳定版资产在配置 RustFS 后自动镜像到对应版本路径：`https://assets.bigfisharc.cn/rpi-plugins/releases/download/<releaseTag>/`，并通过 HTTPS 回读校验。
- 需要 Secrets：`RPI_RUSTFS_ENDPOINT`、`RPI_RUSTFS_BUCKET`、`RPI_RUSTFS_ACCESS_KEY`、`RPI_RUSTFS_SECRET_KEY`；`RPI_CDN_BASE_URL` 可覆盖公开 CDN 入口。补传已发布稳定版可手动触发工作流并填写 `cdn_release_tag`。

## 相关阅读

- [插件概览与安装](./index.md)
- [插件目录](./catalog.md)
- [如何提交收录](/ecosystem/submit)
- [WorkrPi 插件归档规范](https://github.com/pi-rust/rpi-work/blob/main/docs/guides/work-plugin-spec.zh-CN.md)
