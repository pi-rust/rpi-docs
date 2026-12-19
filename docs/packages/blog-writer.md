# 博客写作助手 blog-writer

博客写作助手是 `rpi-agents` 仓库中的商业 Agent 产品（当前版本 1.0.1）。面向有想法或素材、希望直接得到一篇文章的作者：给一句选题即可起稿；提供读者、目标、篇幅和事实材料时，会据此组织文章。输出 Markdown 正文，由作者审定和发布。

[GitHub 仓库](https://github.com/pi-rust/rpi-agents) · [WorkrPi 写作工作台](#workrpi-写作工作台) · [独立客户端](#独立客户端)

## 三种交付形态

| 形态 | 适合场景 | 获取方式 |
| --- | --- | --- |
| WorkrPi 写作面板 | 在桌面工作台中写作，插入草稿后人工编辑发送 | 从 Home 产品详情页下载的 ZIP 中导入 `blog-writer-studio-1.0.1.tar` 插件 |
| 独立客户端 `blog-writer-1.0.1.pyz` | 命令行写作、调研、图文导出 | 同上 ZIP 或运行 `python3 scripts/build_agent.py blog-writer` 构建 |
| 原生 Agent Package | 接入支持 Package 的 JSONL RPC 客户端 | 插件 TAR 或 ZIP 中的 `package/` 目录 |

从 Home 产品详情页获取交付 ZIP 时，先核对页面展示的 SHA-256，再解压到新目录。模型可能由远端提供并产生费用，请先确认素材可交给当前模型处理。

## WorkrPi 写作工作台

1. 在 WorkrPi 打开「设置 → 集成 → 资源目录 → 已安装 → 插件」，导入 `blog-writer-studio-1.0.1.tar`。
2. 核对权限 `desktop.insertDraft` 以及随附主包，确认安装。
3. 选择本机项目，在会话「资源配置」中选择主包 `blog-writer-desktop-v1-0-1`，常驻指令选 `prompts/system.md`，无需额外工具。
4. 新建会话，从输入区「写博客」或右侧「博客写作」打开面板。
5. 填写选题或已有文章，核对预览，再插入草稿。面板不会自动发送。

- 面板只申请 `desktop.insertDraft` 权限，只使用你粘贴的文字，不读取本机档案或会话历史。
- 草稿最多 4096 个 UTF-8 字节。
- 等待 8 秒仍无回执时按钮会恢复；此时可能已经插入，先检查输入区再手动重试。
- 联网调研和图文导出由独立客户端完成，不在面板中。

## 独立客户端

在解压目录打开终端，需要 Python 3.10+ 和已配置模型、版本 1.1.1 的 rpi，并确保 `rpi` 在 `PATH` 中。运行时在临时项目导入内置包，关闭项目上下文和所有模型工具，不改写全局配置。

```sh
python3 blog-writer-1.0.1.pyz --check
python3 blog-writer-1.0.1.pyz --brief '给新手解释 Git 暂存区'
python3 blog-writer-1.0.1.pyz --mode outline --file notes.md
python3 blog-writer-1.0.1.pyz --mode revise --file draft.md --guidance '保留我的开场白'
```

- 输入文件须为 UTF-8；每次执行使用独立会话；文章输出到标准输出。
- 客户端对 rpi 会话设置 150 秒等待上限，超时会结束本次子进程，不会自动重发。模型服务可能已经收到请求，请先核对调用记录。
- 直接接入 RPC 时，每个命令参数最多 4096 UTF-8 字节；本地客户端会在超出时改用 `prompt` 请求，展开后超过 32768 字节则报错不发送。

### 四种写作方式

| 模式 | 输入 | 交付物 |
| --- | --- | --- |
| `blog`（默认） | `brief` | 从选题、笔记或确认后的提纲写成完整博客 |
| `outline` | `brief` | 工作标题、读者问题、逐节材料和待补证项 |
| `research` | `brief`、`sources` | 依据编号原文核查说法，客户端校验并生成带引用的 Markdown |
| `revise` | `draft`、可选 `guidance` | 按意见重组、复核数据后交付改稿 |

```sh
python3 blog-writer-1.0.1.pyz --mode outline --file notes.md
python3 blog-writer-1.0.1.pyz --mode revise --file draft.md --guidance "压缩第二节"
python3 blog-writer-1.0.1.pyz --brief "$(cat brief.md outline.md)"
```

### 本地作者档案

客户端用本地统计规则分析两篇以上中文稿件的人称、句长、小标题、标题句式、示例用法和格式，识别常用连接词。不会保存样稿原文、文件名或完整词表。统计只是写作偏好建议，不能保证复现个人风格。每篇样稿限 1 MiB，去掉代码块等材料后至少 60 个字符。

```sh
python3 blog-writer-1.0.1.pyz profile create myvoice a.md b.md
python3 blog-writer-1.0.1.pyz profile list
python3 blog-writer-1.0.1.pyz profile show myvoice
python3 blog-writer-1.0.1.pyz profile edit myvoice --title '用问题做标题' --avoid '赋能'
python3 blog-writer-1.0.1.pyz profile prompt myvoice
python3 blog-writer-1.0.1.pyz --profile myvoice --brief '解释为什么要做版本管理'
python3 blog-writer-1.0.1.pyz profile delete myvoice
```

- 默认保存在 `~/.blog-writer/profiles`，可用 `BLOG_WRITER_PROFILES` 改到专用目录。
- 仅保存推断出的偏好和手动修改的字段；手填偏好是明文，不要包含秘密。
- 指定 `--profile` 时偏好会随委托发给模型。
- 兼容 1.0.0 的严格八字段格式，首次编辑升级为新版标识。

### 资料调研与引用

```sh
python3 blog-writer-1.0.1.pyz --mode research --engine mdn --query Cache-Control
python3 blog-writer-1.0.1.pyz --mode research \
  --source https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control \
  --brief '给网站维护者讲清 no-cache 和 no-store 的区别。'
```

- 只有 `--query` 内容会发给所选搜索服务（默认 Bing RSS，可选 MDN 英文索引）；写作委托、最终网址和摘取的正文会发给当前模型。不要提交内部链接、签名链接、客户隐私或密钥。
- 每次最多 3 个来源；仅限公开 IPv4 上的 HTTPS 标准端口，单页最多 1 MiB，最多 3 次跳转，仅支持 HTML 和纯文本，不执行脚本、不处理 PDF 或登录页。
- 正文中的 `[S1]` 等编号必须对应已抓取来源，每个编号需 1–3 段 10–160 字符的原语言短摘录。客户端逐字核对摘录是否出自对应片段，再生成独立 Markdown 链接。
- 数据不足、格式无效或摘录不匹配时，客户端会报错并非零退出；可换用更直接的 `--source`。
- 逐字匹配只验证摘录出处；来源权威性、上下文和推论仍需作者人工确认。

### 图文交付

安装可选依赖后，可把稿件离线排版为图文页面（不需要模型或 rpi）：

```sh
python3 -m pip install -r requirements-layout.txt
python3 blog-writer-1.0.1.pyz --mode layout --file article.md --output-dir my-post
```

正在写稿时也可以在 `blog`、`research` 或整篇 `revise` 后加 `--output-dir <新目录>`。生成文件：

| 文件 | 内容 |
| --- | --- |
| `article.md` | 原正文，插入自动配图的相对路径 |
| `cover.png` | 1200×630 标题封面 |
| `images/sections.svg` | 2–8 个顶层二级标题时的阅读路线 |
| `images/comparison.png` | 第一张符合条件的数值表格生成的横条图 |
| `references.md` | 从参考资料章节复制到文末 |
| `preview.html` | 单文件预览页，内嵌图片，禁用原始 HTML |

- 中文渲染优先使用系统中文字体，找不到时用 `--font` 指定 TTF/TTC。
- `layout` 是本地客户端操作，不调用 rpi 或模型；只安装 Package ZIP 时无法渲染。
- 写作时指定 `--output-dir`，模型回复会先保存到输出目录旁的 `blog-recovery-*.md`，排版成功后删除，失败时按提示找到恢复稿。
- 用户自行引入的图片不会复制进输出目录，发布前请检查路径。

## 原生 Agent Package 接入

包内 `package/` 目录的 `rpi-package.json` 把结构设计、深度改稿、来源核查三个技能显式映射为常驻指令。支持 Package 的 JSONL RPC 客户端加载该包后，可以发送：

```json
{"id":4,"type":"invoke_package_command","command":"blog","args":{"brief":"写一篇给设计师看的博客，介绍如何用截图说明一次交互改进。"}}
```

等待相同 `requestId` 的 `agent_settled` 并读取 `finalText`。只安装 ZIP 时，`research` 需要调用方提供 `brief` 和 `sources` 字符串（每篇以 `[S1] https://…` 开头，下一行是正文），并负责复核证据。

## 开发与检查

在 `rpi-agents` 仓库根目录：

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build_agent.py blog-writer
python3 scripts/build_agent.py blog-writer
python3 scripts/write_blog.py --check
```

- 第一条只做离线检查；缺少图文依赖或默认中文字体时跳过排版测试。
- 第二条构建本地产物到 `dist/blog-writer/1.0.1/`。
- 第三条检查临时安装、启动、命令、指令摘要和权限，不发送写作请求。

模型实测与示例见仓库的 `agents/blog-writer/evaluations/`、`agents/blog-writer/examples/`。完整发行说明见 [BLOG_WRITER_RELEASE.md](https://github.com/pi-rust/rpi-agents/blob/main/docs/BLOG_WRITER_RELEASE.md)。
