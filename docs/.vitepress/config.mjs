import { defineConfig } from 'vitepress'
import { createSeo } from './seo.mjs'

const umamiScriptUrl = process.env.UMAMI_SCRIPT_URL || 'https://stat.laofu.online/script.js'
const umamiWebsiteId = process.env.UMAMI_WEBSITE_ID || '5e4dbde3-8599-4aa2-92d8-efde90a24077'
const umamiDomains = process.env.UMAMI_DOMAINS || 'rpi-docs.bigfisharc.cn'
const head = [
  ['link', { rel: 'icon', type: 'image/png', sizes: '32x32', href: '/favicon.png' }],
  ['link', { rel: 'manifest', href: '/manifest.webmanifest' }],
  ['link', { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' }],
  ['meta', { name: 'theme-color', content: '#0f766e' }],
  ['meta', { name: 'mobile-web-app-capable', content: 'yes' }],
  ['meta', { name: 'apple-mobile-web-app-capable', content: 'yes' }],
  ['meta', { name: 'apple-mobile-web-app-title', content: 'rpi Docs' }],
  ...(umamiScriptUrl && umamiWebsiteId
    ? [['script', {
        src: umamiScriptUrl,
        defer: true,
        'data-website-id': umamiWebsiteId,
        'data-domains': umamiDomains,
        'data-performance': 'true',
        'data-recorder-url': process.env.UMAMI_RECORDER_URL || 'recorder.js',
      }]]
    : []),
]

const join = (prefix, path) => `${prefix}${path}`

function makeNav(prefix, en) {
  const item = (text, path, key) => ({
    text,
    link: join(prefix, path),
    activeMatch: `^${prefix}${key}(?:/|$)`,
  })
  return [
    item('rpi', '/rpi/', '/rpi'),
    item(en ? 'Extensions' : '扩展', '/extensions/', '/extensions'),
    item('Packages', '/packages/', '/packages'),
    item(en ? 'Skills' : '技能', '/skills/', '/skills'),
    item('WorkrPi', '/workrpi/', '/workrpi'),
    item(en ? 'Plugins' : '插件', '/plugins/', '/plugins'),
    item(en ? 'Ecosystem' : '生态与收录', '/ecosystem/', '/ecosystem'),
    item(en ? 'Updates' : '最近更新', '/updates/', '/updates'),
    item(en ? 'Blog' : '博客', '/blog/', '/blog'),
    item(en ? 'Donate' : '捐赠', '/donations/', '/donations'),
  ]
}

function makeSidebar(prefix, en) {
  const link = (path) => join(prefix, path)
  const side = {}
  side[join(prefix, '/workrpi/')] = [
    {
      text: en ? 'Get Started' : '开始',
      items: [
        { text: en ? 'WorkrPi Docs' : 'WorkrPi 文档', link: link('/workrpi/') },
        { text: en ? 'Install & First Conversation' : '安装与第一条对话', link: link('/workrpi/getting-started') },
      ],
    },
    {
      text: en ? 'Desktop Workbench' : '桌面工作台',
      items: [
        { text: en ? 'Projects, Sessions & Workbench' : '项目、会话与工作台', link: link('/workrpi/desktop/workspace') },
        { text: en ? 'Files, Git & Review' : '文件、Git 与审阅', link: link('/workrpi/desktop/files-git') },
        { text: en ? 'Embedded Browser & Web Automation' : '内嵌浏览器与网页自动化', link: link('/workrpi/desktop/browser') },
        { text: en ? 'Models & Providers' : '模型与供应商', link: link('/workrpi/desktop/models') },
        { text: en ? 'Agents & ACP Backends' : '智能体与 ACP 后端', link: link('/workrpi/desktop/agents') },
        { text: en ? 'Resources, Extensions & Plugins' : '资源、扩展与插件', link: link('/workrpi/desktop/resources') },
        { text: en ? 'Collaboration & Remote Nodes' : '工作协同与远程节点', link: link('/workrpi/desktop/collaboration') },
      ],
    },
    {
      text: en ? 'Mobile & Node' : '移动端与节点',
      items: [
        { text: en ? 'Mobile Guide' : '移动端指南', link: link('/workrpi/mobile') },
        { text: en ? 'Headless Node & CLI' : '无头节点与 CLI', link: link('/workrpi/headless') },
        { text: en ? 'Updates, Downloads & FAQ' : '更新、下载源与常见问题', link: link('/workrpi/updates') },
        { text: en ? 'Build from Source' : '从源码构建', link: link('/workrpi/development') },
      ],
    },
  ]

  side[join(prefix, '/ecosystem/')] = [
    {
      text: en ? 'Ecosystem & Publishing' : '生态与发布',
      items: [
        { text: en ? 'Ecosystem Map' : '生态地图', link: link('/ecosystem/') },
        { text: en ? 'How to Get Listed' : '如何收录', link: link('/ecosystem/submit') },
        { text: en ? 'Official Site & Marketplace' : '官网与扩展市场', link: link('/ecosystem/portal') },
        { text: en ? 'Docs Site Maintenance' : '文档站维护', link: link('/ecosystem/docs-site') },
        { text: en ? 'Glossary & Conventions' : '术语与标记说明', link: link('/ecosystem/glossary') },
      ],
    },
  ]

  side[join(prefix, '/plugins/')] = [
    {
      text: en ? 'Desktop Plugins' : '桌面插件',
      items: [
        { text: en ? 'Plugin Overview & Installation' : '插件概览与安装', link: link('/plugins/') },
        { text: en ? 'Using Desktop Plugins' : '桌面插件怎么用', link: link('/plugins/usage') },
        { text: en ? 'Plugin Extension Map' : '插件扩展地图', link: link('/plugins/map') },
        { text: en ? 'Plugin Catalog' : '插件目录', link: link('/plugins/catalog') },
        { text: en ? 'Authoring & Publishing' : '编写与发布', link: link('/plugins/authoring') },
      ],
    },
  ]

  side[join(prefix, '/packages/')] = [
    {
      text: 'Agent Packages',
      items: [
        { text: en ? 'Package Overview & Installation' : 'Package 概览与安装', link: link('/packages/') },
        { text: en ? 'rpi-help Assistant' : 'rpi-help 帮助助手', link: link('/packages/rpi-help') },
        { text: en ? 'rpi-devflow Development Workflow' : 'rpi-devflow 开发工作流', link: link('/packages/rpi-devflow') },
        { text: en ? 'blogs Writing Package' : 'blogs 博客写作包', link: link('/packages/blogs') },
        { text: en ? 'blog-writer Writing Assistant' : 'blog-writer 写作助手', link: link('/packages/blog-writer') },
        { text: en ? 'Packaging & Publishing' : '打包与发布', link: link('/packages/authoring') },
      ],
    },
  ]

  side[join(prefix, '/skills/')] = [
    {
      text: en ? 'Skills' : '技能',
      items: [
        { text: en ? 'Skills Overview & Installation' : '技能概览与安装', link: link('/skills/') },
        { text: en ? 'Skill Catalog' : '技能目录', link: link('/skills/catalog') },
        { text: en ? 'Authoring & Publishing' : '编写与发布', link: link('/skills/authoring') },
      ],
    },
  ]

  const extItem = (name, labelEn, labelZh) => ({ text: en ? `${name} ${labelEn}` : `${name} ${labelZh}`, link: link(`/extensions/packages/${name}`) })
  side[join(prefix, '/extensions/')] = [
    {
      text: en ? 'Extensions' : '扩展',
      items: [
        { text: en ? 'Extension Overview & Installation' : '扩展概览与安装', link: link('/extensions/') },
        { text: en ? 'Extension Catalog' : '扩展目录', link: link('/extensions/catalog') },
      ],
    },
    {
      text: en ? 'Usage Guides' : '使用指南',
      items: [
        { text: en ? 'UIs, Services & Remote Endpoints' : '界面、服务与远程入口', link: link('/extensions/guides/frontends') },
        { text: en ? 'Remote Sessions with rpi-server' : '远程会话与终端连接（rpi-server）', link: link('/extensions/guides/remote') },
        { text: en ? 'Tasks, Planning & Collaboration' : '任务、规划与协作', link: link('/extensions/guides/agent-workflow') },
        { text: en ? 'Code Tools & Web' : '代码工具与联网', link: link('/extensions/guides/code-and-web') },
        { text: en ? 'Models, Messaging & Integrations' : '模型、消息与平台集成', link: link('/extensions/guides/integrations') },
      ],
    },
    {
      text: en ? 'Extension Details' : '扩展详解',
      items: [
        {
          text: en ? 'Terminal, UI & Service Endpoints' : '终端、界面与服务入口',
          collapsed: true,
          items: [
            extItem('rpi-tui', 'Terminal Frontend', '终端前端'),
            extItem('rpi-run-stats', 'Runtime Stats', '运行时统计'),
            extItem('rpi-web', 'Browser Workspace', '浏览器工作区'),
            extItem('rpi-server', 'RPC Server', 'RPC 服务'),
            extItem('rpi-http', 'HTTP/SSE API', 'HTTP/SSE API'),
            extItem('rpi-acp', 'ACP Integration', 'ACP 接入'),
            extItem('rpi-ui-adapter', 'Open WebUI', 'Open WebUI'),
          ],
        },
        {
          text: en ? 'Tasks, Planning & Collaboration' : '任务、规划与协作',
          collapsed: true,
          items: [
            extItem('rpi-plan-mode', 'Read-only Planning', '只读规划'),
            extItem('rpi-goal', 'Session Goals', '会话目标'),
            extItem('rpi-todo', 'Task List', '待办清单'),
            extItem('rpi-optchat', 'Conversation Memory', '会话记忆'),
            extItem('rpi-btw', 'Read-only Side Chat', '只读旁问'),
            extItem('rpi-ask-user', 'Interactive Questions', '交互提问'),
            extItem('rpi-permissions', 'Permission Policies', '权限策略'),
            extItem('rpi-permission-gate', 'Approval Gate', '确认门'),
            extItem('rpi-subagents', 'Subagents', '子 Agent'),
            extItem('rpi-orchestrator', 'Task Graph', '任务图'),
            extItem('rpi-workflow', 'Project Workflows', '项目工作流'),
            extItem('rpi-background-tasks', 'Background Tasks', '后台任务'),
          ],
        },
        {
          text: en ? 'Code, Search & Web' : '代码、搜索与联网',
          collapsed: true,
          items: [
            extItem('rpi-codemode', 'Code Mode', '代码编排'),
            extItem('rpi-codegraph', 'Code Index', '代码索引'),
            extItem('rpi-lens', 'Diagnostics', '诊断检查'),
            extItem('rpi-edit-diagnostics', 'Edit Diagnostics', '编辑诊断'),
            extItem('rpi-websearch', 'Web Search', '网页搜索'),
            extItem('rpi-webfetch', 'Web Fetch', '网页抓取'),
          ],
        },
        {
          text: en ? 'Models, Messaging & Platform' : '模型、消息与平台集成',
          collapsed: true,
          items: [
            extItem('rpi-mcp-adapter', 'MCP Client', 'MCP 客户端'),
            extItem('rpi-mcp-server', 'MCP Server', 'MCP 服务端'),
            extItem('rpi-im-message', 'Feishu/WeCom Bot', '飞书/企微机器人'),
            extItem('rpi-provider', 'Model Providers', '模型供应商'),
            extItem('rpi-voice', 'Voice', '语音'),
            extItem('rpi-office', 'Office Documents', 'Office 文档'),
            extItem('rpi-langfuse', 'Langfuse Tracing', 'Langfuse 追踪'),
            extItem('rpi-node', 'Node Services', '节点服务'),
            extItem('rpi-mess', 'Self-hosted Chat', '自托管群聊'),
            extItem('rpi-a2a', 'A2A Tasks', 'A2A 任务服务'),
          ],
        },
      ],
    },
    {
      text: en ? 'Authoring & Release' : '开发与发布',
      items: [
        { text: en ? 'Extension Authoring Guide' : '扩展编写指南', link: link('/extensions/authoring') },
        { text: en ? 'Your First Rust Tool' : '第一个 Rust 工具扩展', link: link('/extensions/first-tool') },
        { text: en ? 'Extension Lifecycle & Hooks' : '扩展生命周期与事件钩子', link: link('/extensions/lifecycle') },
        { text: en ? 'Providers & OAuth' : 'Provider 与 OAuth 开发', link: link('/extensions/provider-authoring') },
        { text: en ? 'Packaging & Publishing' : '打包与发布', link: link('/extensions/publishing') },
      ],
    },
  ]

  side[join(prefix, '/rpi/')] = [
    {
      text: en ? 'Get Started' : '开始',
      items: [
        { text: en ? 'rpi Docs' : 'rpi 文档', link: link('/rpi/') },
        { text: en ? 'Install & First Run' : '安装与第一次运行', link: link('/rpi/getting-started') },
        { text: en ? 'Terminal User Guide' : '终端使用指南', link: link('/rpi/guide') },
        { text: en ? 'Runtime Lifecycle' : '运行生命周期', link: link('/rpi/lifecycle') },
      ],
    },
    {
      text: en ? 'Configuration & Extensions' : '配置与扩展',
      items: [
        { text: en ? 'Configuration & Models' : '配置与模型', link: link('/rpi/configuration') },
        { text: en ? 'Resource Management' : '资源管理', link: link('/rpi/resources') },
        { text: en ? 'SDK Integration' : 'SDK 集成', link: link('/rpi/sdk') },
        { text: en ? 'Entry Memory Benchmark' : '入口内存与并发基准方法', link: link('/rpi/entry-memory-benchmark') },
        { text: en ? 'Troubleshooting' : '故障排查', link: link('/rpi/troubleshooting') },
      ],
    },
  ]
  return side
}

const zhTheme = {
  nav: makeNav('', false),
  sidebar: makeSidebar('', false),
  search: { provider: 'local' },
  outline: { label: '本页目录', level: [2, 3] },
  docFooter: { prev: '上一页', next: '下一页' },
  returnToTopLabel: '回到顶部',
  sidebarMenuLabel: '菜单',
  darkModeSwitchLabel: '外观',
  lightModeSwitchTitle: '切换到浅色模式',
  darkModeSwitchTitle: '切换到深色模式',
  langMenuLabel: '切换语言',
  socialLinks: [
    { icon: 'github', link: 'https://github.com/pi-rust/rpi-docs', ariaLabel: 'rpi-docs GitHub 仓库' },
  ],
}

const enTheme = {
  nav: makeNav('/en', true),
  sidebar: makeSidebar('/en', true),
  search: { provider: 'local' },
  outline: { label: 'On this page', level: [2, 3] },
  docFooter: { prev: 'Previous page', next: 'Next page' },
  returnToTopLabel: 'Return to top',
  sidebarMenuLabel: 'Menu',
  darkModeSwitchLabel: 'Appearance',
  lightModeSwitchTitle: 'Switch to light theme',
  darkModeSwitchTitle: 'Switch to dark theme',
  langMenuLabel: 'Change language',
  socialLinks: [
    { icon: 'github', link: 'https://github.com/pi-rust/rpi-docs', ariaLabel: 'rpi-docs GitHub repository' },
  ],
}

export default defineConfig({
  ...createSeo(),
  title: 'rpi 文档',
  description: 'rpi、扩展、Agent Packages、技能、WorkrPi、桌面插件与生态发布文档',
  head,
  srcExclude: process.env.NODE_ENV === 'production' ? ['**/blog/posts/*.draft.md'] : [],
  // Keep the router from handling logo clicks before the image viewer.
  themeConfig: { logo: '/logo.png', logoLink: { target: '_self' } },
  locales: {
    root: {
      label: '简体中文',
      lang: 'zh-CN',
      title: 'rpi 文档',
      description: 'rpi、扩展、Agent Packages、技能、WorkrPi、桌面插件与生态发布文档',
      themeConfig: zhTheme,
    },
    en: {
      label: 'English',
      lang: 'en-US',
      link: '/en/',
      title: 'rpi Docs',
      description: 'Documentation for rpi, extensions, Agent Packages, skills, WorkrPi, desktop plugins and ecosystem publishing',
      themeConfig: enTheme,
    },
  },
})
