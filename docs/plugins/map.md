---
description: 在 WorkrPi 桌面示意图中查找插件挂载位置、面板接口、后台权限和示例清单，核对作用域与授权要求。
aside: false
pageClass: plugin-map-page
---

<script setup>
import PluginMap from '../.vitepress/theme/plugin-map/PluginMap.vue'
</script>

# WorkrPi 插件扩展地图

选择桌面上的编号，或搜索接口名，查看插件能放在哪里、需要哪些权限。数据来自 WorkrPi 开发快照 `198acb84`，与已安装版本可能不同。

<PluginMap />

## 从输入框找到插件入口 {#walkthrough}

1. 选择「会话工作台」的 **07 输入与发送**，打开 `composer.actions`。展开 `example.completions` 的清单片段，查看操作如何通过 `openPanel` 打开 `choices` 面板。
2. 如果还要向草稿追加文本，搜索 `desktop.insertDraft`，核对请求类型和授权要求。显示按钮不会自动获得写入权限，发送仍由用户决定。
3. 按[面板调用示例](./authoring.md#panel-call)声明动作，再按[桌面插件怎么用](./usage.md)检查安装和授权。

## 数据范围 {#scope}

地图依据 WorkrPi 的 `workrpi-plugin-map.html` 整理，四幅桌面示意图使用模拟项目和会话。源文件标注本地 `main` 提交 `198acb84`，仓库路径和行号供对照该开发快照。地图在浏览器内查询，不连接本机工作台。

- 277 个挂载位置按 `UiSlot` 正式名称去重，包含 82 个原生组件位和 6 个交互面板位。兼容别名不重复计数。
- 152 个标准面板接口和 21 项后台权限条目分开列出。项目脚本的 `background.host.*` 映射可在相应接口下查看。面板和后台分别授权。
- 能力清单包含 8 组 144 项核验记录，另列 45 个界面候选。部分记录需要独立示例、手动操作或移动端授权。候选可能复用现有入口。
- 38 个示例来自 WorkrPi 仓库的 `examples` 目录。正式分发的插件见[插件目录](./catalog.md)。
