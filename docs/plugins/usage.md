---
description: "在 WorkrPi 中安装并授权桌面插件，打开用量面板、提取 JSON 字段、生成 Git 审查草稿，并检查会话加载的原生工具。"
---

# 桌面插件怎么用

安装后先看插件提供了什么入口。**想看用量，点左侧柱状图。想检查项目文件，展开本机项目。想让 Agent 使用随包工具，检查当前会话加载了什么。** 这三种操作分别由桌面入口、面板授权和会话资源配置控制。

本页按 [WorkrPi v0.1.71](https://github.com/pi-rust/rpi-work/tree/v0.1.71) 的桌面操作编写。插件版本和发布状态单独标明。使用其他版本时，请以安装预览和当前工作台实际提供的操作为准。

| 目标 | 从哪里开始 | 如何确认生效 |
| --- | --- | --- |
| [查看 Token 和费用](#usage) | 最左侧图标栏 → 柱状图 | 右栏出现「Token 用量」，可选节点和模型 |
| [从 JSON 提取字段](#data) | 展开本机项目 → JSON / YAML 工具箱 | 面板显示提取结果，输入框里的原文保留 |
| [把改动交给 Agent 评审](#git) | 展开本机项目 → Git 变更审查 | 聊天输入框出现可编辑的草稿，由你发送 |
| [使用插件命令或原生工具](#session) | 在空输入框输入 `/`，或打开「当前会话能力」 | 能选择模板，或能在已加载项中找到对应扩展 |
| [让 Agent 打开面板](#agent) | 选中本机工作台里的目标会话 | Agent 列出可用面板，请求打开，右栏出现对应页签 |

## 安装、授权和找到入口 {#install}

1. 打开 **设置 → 集成 → 资源目录 → 发现资源 → 插件**，搜索插件 ID，点「安装」查看预览。已下载官方 `.tar` 时，进入 **已安装 → 插件 → 导入插件 TAR**，直接选择归档。
2. 核对来源、插件 ID、版本、兼容范围、归档摘要、原生依赖和面板权限。确认后按界面选择「信任并安装」或「信任、授权并安装」。含原生依赖的插件需要本机 rpi 节点就绪。缺少指定的全局资源时，按预览列出的名称、版本和摘要补齐。
3. 在「下载任务」看进度，再到「已安装 → 插件」核对实际版本。到 **设置 → 集成 → 插件管理**，若显示「已停用」，先点「启用」。打开「显示插件」，展开「入口设置」检查单个入口是否可见和排列顺序。
4. 回到工作台，按插件要求选择节点、项目或会话。设备级入口可以独立打开。项目级入口需先选中项目，会话级入口需选中会话。需要 `localOnly` 的操作请在本机项目中使用。

关闭右栏页签只关闭当前面板。关闭「显示插件」会隐藏本机界面，保留插件设置、入口偏好和斜杠命令。要撤销权限，在插件详情中选择「撤销全部面板权限」。需要恢复授权时重新导入可信归档。要移除插件，点「前往卸载」并核对名称。随包安装的全局资源还需在资源目录单独检查。

## 查看 Token 用量和费用 {#usage}

以 [Token 用量 1.2.2 正式版](https://github.com/pi-rust/rpi-plugins/releases/tag/token-usage-v1.2.2) 为例。插件 ID 为 `token-usage`，需要支持增量用量查询的节点和支持插件存储的桌面端。

1. 在预览中检查五项授权。`desktop.usageNodes` 列出可查询节点，`desktop.queryUsageEntries` 读取用量记录，`desktop.storage.get`、`desktop.storage.set` 和 `desktop.storage.delete` 用于读取、更新和清除插件自己的缓存。
2. 点击窗口最左侧的柱状图图标，右栏打开「Token 用量」。默认看最近 `1h`，切到 `7d` 看最近 168 小时。先保留全部节点和模型，再缩小筛选范围。
3. 等待同步，展开一条会话核对输入、输出、缓存、请求数和费用。点「刷新」更新截止时间。完整同步后没有记录时显示 `0`。覆盖不完整且没有读到记录时显示 `—`，斜纹表示统计存在缺口。

![Token 用量面板切换到七天范围后显示趋势、构成、模型与会话列表](/images/plugins/token-usage-zh.jpg)

图中使用[官方插件演示数据](https://github.com/pi-rust/rpi-plugins/tree/token-usage-v1.2.2/plugins/token-usage/screenshots)，[图片许可](/images/plugins/LICENSE.txt)。

## 从 JSON 提取字段 {#data}

[JSON / YAML 工具箱 0.2.1](https://github.com/pi-rust/rpi-plugins/releases/tag/data-toolbox-v0.2.1-preview) 是预览版。发现资源中没有时，可从该版本下载对应 TAR，通过本地导入使用。

1. 展开本机项目，打开「JSON / YAML 工具箱」。输入和输出格式都选 JSON，粘贴以下内容，点「校验并处理」。

```json
{"items":[{"name":"rpi"},{"name":"WorkrPi"}]}
```

2. 展开「结构与路径」，输入 `/items/1/name`，点「提取为 JSON」。数组从 `0` 开始，预期结果是 `"WorkrPi"`。提取不覆盖原文或完整输出。
3. 只做校验和提取时，数据由面板本地处理。需要向 Agent 提问时，点「准备提问」，检查内容后点「写入草稿」。该动作使用 `desktop.insertDraft`，默认只引用格式、节点数和字节数。需要发送样例时，自行补充脱敏内容并确认发送。

## 从 Git 变更生成评审草稿 {#git}

使用 [Git 变更审查 0.2.1 预览版](https://github.com/pi-rust/rpi-plugins/releases/tag/git-workbench-v0.2.1-preview)。先选中有可见改动的本机 Git 项目，打开希望接收草稿的会话。

1. 从项目树打开「Git 变更审查」。同一文件的已暂存和未暂存改动分开显示，先选对范围。
2. 点文件路径查看差异。大文件点「继续读取差异」，读完所有片段后可「标记已读」。需要追溯原因时点「文件历史」。
3. 点「准备评审」，核对分支、路径和范围，点「核对并写入」。回到输入框查看草稿。草稿包含差异摘要，不自动附带完整补丁。确认后手动发送。
4. 若核对时文件已变更，点「刷新变更」，重新选择并检查。刷新会清除本轮已读标记。面板不会暂存、提交或推送代码。

## 让已有会话使用插件命令和工具 {#session}

以 [评审工作台 0.1.2 的清单](https://github.com/pi-rust/rpi-plugins/blob/549e6ab6790ab93d375ec7870d65c0d35ed426e4/plugins/review-workbench/plugin.json) 为例。这个插件提供模板和随包原生资源，没有独立的右栏交互面板。

| 操作 | 步骤 | 预期结果 |
| --- | --- | --- |
| 使用桌面模板 | 在空白输入框输入 `/`，选择 `/review-plan` | 填入评审计划草稿。补充改动范围后自行发送 |
| 使用原生扩展 | 右键目标 RPI 会话 → 当前会话能力 → 管理能力，选择 `review-workbench-extension-0-1-2`，保存并等应用完成 | 在「查看已加载项」核对扩展，再运行 `/review-checklist` 查看评审清单 |
| 使用随包资源 | 在同一配置中按需选择 `review-workbench-kit` 主包或 `review-workbench-checklist` 技能 | 核对所选主包、技能和工具。更换主包前先检查原有选择 |

要让项目以后新建的会话使用相同资源，设置「项目默认资源」。已有会话需单独应用。面板获得文件读取授权不会自动给 Agent 增加文件工具。会话启用工具也不会替面板授予权限。

## 让 Agent 打开插件面板 {#agent}

在本机工作台选中目标会话，检查 **设置 → 集成 → 工具与 MCP → 桌面工具** 中的操作。可以在聊天中发送下面这段话。

> 请列出当前可用的插件面板。如果有 Token 用量，就打开它。如果没有，请检查是否已安装和授权，不要修改设置。

下面是 `desktop-tools` 的工具输入。每个 JSON 对象对应一次调用，无需粘贴到终端。先用 `capabilities` 核对操作是否可用。

```jsonl
{"action":"capabilities"}
{"action":"resources.list","arguments":{"kind":"plugin"}}
{"action":"plugins.panels"}
```

`resources.list` 用于确认安装状态。`plugins.panels` 列出当前可以绑定的右栏页签，返回 `plugin`、`panel`、`title`、`scope`、`selected` 和 `closed`。只有在列表中找到 `token-usage` 和 `usage` 这对 ID 时，才按下例打开。其他插件请用实际返回值。

```jsonl
{"action":"plugins.permissions","arguments":{"id":"token-usage"}}
{"action":"plugins.open_panel","arguments":{"plugin":"token-usage","panel":"usage"}}
```

`open_requested` 说明宿主收到了打开请求。核对右栏内容，再查 `plugins.panels` 的 `selected`。打开面板不会把面板内的按钮、表格或数据自动暴露给 Agent。开发者要从面板调用宿主，请看[面板能力调用示例](./authoring.md#panel-call)。

## 常见问题 {#troubleshooting}

| 现象 | 先检查什么 |
| --- | --- |
| 已安装，但没有入口 | 确认插件已启用，检查「显示插件」及「入口设置」。展开本机项目或选中会话。只有命令模板的插件不会出现在面板列表 |
| 面板只有说明文字，没有交互控件 | 核对宿主版本、隔离网页组件和授权。macOS 使用 WKWebView，Windows 使用 WebView2，Linux X11 使用 WebKitGTK。交互宿主不可用时可能只显示说明 |
| 有模板但没有原生命令 | 核对执行节点、扩展版本和「查看已加载项」。已安装、待应用、已加载是不同状态 |
| 提示 `Open the calling session in the local workbench first` | 在本机 WorkrPi 窗口打开并选中发起调用的会话，再让 Agent 查询能力 |
| 写入草稿后没有回复 | 检查当前项目和会话的输入框，确认草稿后手动发送。`desktop.insertDraft` 单次最多追加 4096 个 UTF-8 字节 |
| 测试面板关闭后任务仍在运行 | 回到同一项目和同一版本的插件检查任务状态，核对任务 ID 后再决定是否重试。[项目测试](./catalog.md#project-runner)中的脚本可修改文件或访问网络 |

[全部插件与各自的权限](./catalog.md) · [安装、升级和命令行](./index.md) · [管理项目与会话资源](/workrpi/desktop/resources) · [WorkrPi 插件规范](https://github.com/pi-rust/rpi-work/blob/v0.1.71/docs/guides/work-plugin-spec.zh-CN.md)
