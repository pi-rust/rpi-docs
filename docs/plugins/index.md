# WorkrPi 桌面插件

WorkrPi 桌面插件是可在桌面工作台中安装的可选功能扩展。一个插件可以组合：

- 工作台界面贡献：侧栏入口、右侧面板、斜杠命令模板、设置说明
- 原生 Agent Package、技能（SKILL.md）和预构建的 rpi 扩展
- 在用户授权下调用宿主能力的交互面板（文件、Git、草稿、存储、网络等）

[`pi-rust/rpi-plugins` 仓库](https://github.com/pi-rust/rpi-plugins) · [插件目录](./catalog.md) · [编写与发布](./authoring.md) · [如何收录](/ecosystem/submit)

## 安装插件

### 从 WorkrPi 安装

1. 打开「设置 → 集成 → 资源目录 → 发现资源 → 插件」，选择插件并点「安装」查看详情。
2. 也可以在「已安装 → 插件」点「导入插件 TAR」导入本地归档。
3. 核对插件 ID、版本、随包资源、依赖和面板权限，确认后开始安装。
4. 安装完成后，从项目树、左栏图标、右栏标签或斜杠菜单打开插件入口。

只有界面贡献、没有原生资源的插件可以直接注册；声明原生资源或依赖的 TAR 需要本机有可用的 `rpi`，并由本机节点完成安装和回读。

### 使用 CLI 安装

从 WorkrPi Release 下载对应平台的 `rpi-work-cli-*`，或从源码安装 `cargo install --locked --path apps/work-cli --bin rpi-work`。CLI 和桌面使用同一设备注册表。

```sh
rpi-work search review
rpi-work install review-workbench
rpi-work install ./review-workbench.tar
rpi-work list
rpi-work update review-workbench
rpi-work update --all
rpi-work remove review-workbench
```

带面板权限的插件可通过 `--grant-panel <权限>` 授权：

```sh
rpi-work install token-usage-1.2.2.tar \
  --grant-panel desktop.usageNodes \
  --grant-panel desktop.queryUsageEntries \
  --grant-panel desktop.storage.get \
  --grant-panel desktop.storage.set \
  --grant-panel desktop.storage.delete
```

- `install`、`update`、`remove` 也接受目录或本机注册表中唯一的短名。
- 本地 TAR 或指定源表示信任该来源及随附的原生代码。
- 如果桌面或无头节点已占用同一数据目录，先退出本机宿主再执行 CLI 安装或更新。
- `update --all` 会跳过只从 TAR 导入的插件；可用 `update ID --source …` 关联发行源。
- 已打开的桌面会在窗口重新激活时读取注册变更。
- 停用或移除桌面插件不会自动删除仍被其他项目或会话使用的全局原生资源；需要单独在资源目录核对。

### 发行源

```sh
rpi-work install review-workbench --source cdn
rpi-work update review-workbench --source github
rpi-work search --source https://mirror.example/plugins/plugin-index.json
```

| 来源 | 地址 |
| --- | --- |
| 默认（GitHub） | `https://github.com/pi-rust/rpi-plugins/releases/latest/download/plugin-index.json` |
| CDN | `https://assets.bigfisharc.cn/rpi-plugins/releases/latest/download/plugin-index.json` |
| 桌面「发现资源」 | 官网 `/api/packages?type=plugin` 汇总官方插件稳定 Release 与索引 |

环境变量 `RPI_WORK_PLUGIN_INDEX_URL` 可覆盖默认索引，`RPI_WORK_PLUGIN_CDN_INDEX_URL` 覆盖 CDN 索引。下载 TAR 时按插件各自的 Release 锁定版本，校验归档大小、SHA-256 和清单。

## 官方插件

| 分类 | 插件 |
| --- | --- |
| 项目与代码 | 项目测试、Git 变更审查、提示词管理、文件与目录对比、Markdown 预览、JSON / YAML 工具箱、项目知识库、日志诊断 |
| 外部系统 | API 调试、SQLite 查询、Docker 检查、SSH 诊断、托管平台审查、Chromium 浏览器 |
| 协作与运行 | Agent 群聊、Agent Flow、评审工作台、Token 用量、会话调用链、定时任务 |

完整说明与注意事项见[插件目录](./catalog.md)。

### 版本与预览状态

`rpi-plugins` 仓库中部分插件属于 0.2.0 候选包或增强预览，发布状态、所需 WorkrPi 版本和权限可能随版本变化。安装时以插件预览页显示的权限、依赖与版本为准；在隔离项目中试用，不要放入生产凭据。浏览器插件 `rpi-browser` 0.4.0 为预览版，定时任务 `job-scheduler` 还需要节点提供调度能力。

## 命令行定时任务 `rpi-cron`

如果只需要在前台 rpi 进程中按 Cron、固定间隔或指定时间运行本地命令和提示词，可使用仓库中的原生扩展 `rpi-cron`：

```sh
cargo build --locked -p rpi-cron
rpi --extension <动态库路径> --cron
rpi --cron-list
rpi --cron-run=git-status
```

配置文件为项目中的 `.rpi/cron.json`，支持 `cron`、`every`、`at` 三种触发方式，以及 `command` / `prompt` 两种动作。详见[插件目录的 rpi-cron 小节](./catalog.md#rpi-cron)。

## 相关阅读

- [WorkrPi 资源、扩展与插件](/workrpi/desktop/resources)
- [插件编写与发布](./authoring.md)：`plugin.json`、面板权限、TAR 打包、Release 与 CDN
- [扩展目录](/extensions/)：插件可携带的原生扩展
- [如何收录](/ecosystem/submit)
