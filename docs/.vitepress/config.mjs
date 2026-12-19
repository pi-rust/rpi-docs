import { defineConfig } from 'vitepress'

const umamiScriptUrl = process.env.UMAMI_SCRIPT_URL || 'https://stat.laofu.online/script.js'
const umamiWebsiteId = process.env.UMAMI_WEBSITE_ID || '5e4dbde3-8599-4aa2-92d8-efde90a24077'
const umamiDomains = process.env.UMAMI_DOMAINS || 'rpi-docs.bigfisharc.cn'
const head = [
  ['link', { rel: 'manifest', href: '/manifest.webmanifest' }],
  ['link', { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' }],
  ['meta', { name: 'theme-color', content: '#0f766e' }],
  ['meta', { name: 'mobile-web-app-capable', content: 'yes' }],
  ['meta', { name: 'apple-mobile-web-app-capable', content: 'yes' }],
  ['meta', { name: 'apple-mobile-web-app-title', content: 'rpi 文档' }],
  ...(umamiScriptUrl && umamiWebsiteId
    ? [['script', {
        src: umamiScriptUrl,
        defer: true,
        'data-website-id': umamiWebsiteId,
        ...(umamiDomains ? { 'data-domains': umamiDomains } : {}),
      }]]
    : []),
]

export default defineConfig({
  lang: 'zh-CN',
  title: 'rpi 文档',
  description: 'rpi、扩展、Agent Packages、技能、WorkrPi、桌面插件与生态发布文档',
  head,
  themeConfig: {
    nav: [
      { text: 'rpi', link: '/rpi/', activeMatch: '^/rpi(?:/|$)' },
      { text: '扩展', link: '/extensions/', activeMatch: '^/extensions(?:/|$)' },
      { text: 'Packages', link: '/packages/', activeMatch: '^/packages(?:/|$)' },
      { text: '技能', link: '/skills/', activeMatch: '^/skills(?:/|$)' },
      { text: 'WorkrPi', link: '/workrpi/', activeMatch: '^/workrpi(?:/|$)' },
      { text: '插件', link: '/plugins/', activeMatch: '^/plugins(?:/|$)' },
      { text: '生态与收录', link: '/ecosystem/', activeMatch: '^/ecosystem(?:/|$)' },
    ],
    sidebar: {
      '/workrpi/': [
        {
          text: '开始',
          items: [
            { text: 'WorkrPi 文档', link: '/workrpi/' },
            { text: '安装与第一条对话', link: '/workrpi/getting-started' },
          ],
        },
        {
          text: '桌面工作台',
          items: [
            { text: '项目、会话与工作台', link: '/workrpi/desktop/workspace' },
            { text: '文件、Git 与审阅', link: '/workrpi/desktop/files-git' },
            { text: '内嵌浏览器与网页自动化', link: '/workrpi/desktop/browser' },
            { text: '模型与供应商', link: '/workrpi/desktop/models' },
            { text: '智能体与 ACP 后端', link: '/workrpi/desktop/agents' },
            { text: '资源、扩展与插件', link: '/workrpi/desktop/resources' },
            { text: '工作协同与远程节点', link: '/workrpi/desktop/collaboration' },
          ],
        },
        {
          text: '移动端与节点',
          items: [
            { text: '移动端指南', link: '/workrpi/mobile' },
            { text: '无头节点与 CLI', link: '/workrpi/headless' },
            { text: '更新、下载源与常见问题', link: '/workrpi/updates' },
            { text: '从源码构建', link: '/workrpi/development' },
          ],
        },
      ],
      '/ecosystem/': [
        {
          text: '生态与发布',
          items: [
            { text: '生态地图', link: '/ecosystem/' },
            { text: '如何收录', link: '/ecosystem/submit' },
            { text: '官网与扩展市场', link: '/ecosystem/portal' },
            { text: '文档站维护', link: '/ecosystem/docs-site' },
            { text: '术语与标记说明', link: '/ecosystem/glossary' },
          ],
        },
      ],
      '/plugins/': [
        {
          text: '桌面插件',
          items: [
            { text: '插件概览与安装', link: '/plugins/' },
            { text: '插件目录', link: '/plugins/catalog' },
            { text: '编写与发布', link: '/plugins/authoring' },
          ],
        },
      ],
      '/packages/': [
        {
          text: 'Agent Packages',
          items: [
            { text: 'Package 概览与安装', link: '/packages/' },
            { text: 'rpi-help 帮助助手', link: '/packages/rpi-help' },
            { text: 'rpi-devflow 开发工作流', link: '/packages/rpi-devflow' },
            { text: 'blogs 博客写作包', link: '/packages/blogs' },
            { text: 'blog-writer 写作助手', link: '/packages/blog-writer' },
            { text: '打包与发布', link: '/packages/authoring' },
          ],
        },
      ],
      '/skills/': [
        {
          text: '技能',
          items: [
            { text: '技能概览与安装', link: '/skills/' },
            { text: '技能目录', link: '/skills/catalog' },
            { text: '编写与发布', link: '/skills/authoring' },
          ],
        },
      ],
      '/extensions/': [
        {
          text: '扩展',
          items: [
            { text: '扩展概览与安装', link: '/extensions/' },
            { text: '扩展目录', link: '/extensions/catalog' },
          ],
        },
        {
          text: '使用指南',
          items: [
            { text: '界面、服务与远程入口', link: '/extensions/guides/frontends' },
            { text: '任务、规划与协作', link: '/extensions/guides/agent-workflow' },
            { text: '代码工具与联网', link: '/extensions/guides/code-and-web' },
            { text: '模型、消息与平台集成', link: '/extensions/guides/integrations' },
          ],
        },
        {
          text: '扩展详解',
          items: [
            { text: '终端、界面与服务入口', collapsed: true, items: [
              { text: 'rpi-tui 终端前端', link: '/extensions/packages/rpi-tui' },
              { text: 'rpi-run-stats 运行时统计', link: '/extensions/packages/rpi-run-stats' },
              { text: 'rpi-web 浏览器工作区', link: '/extensions/packages/rpi-web' },
              { text: 'rpi-server RPC 服务', link: '/extensions/packages/rpi-server' },
              { text: 'rpi-http HTTP/SSE API', link: '/extensions/packages/rpi-http' },
              { text: 'rpi-acp ACP 接入', link: '/extensions/packages/rpi-acp' },
              { text: 'rpi-ui-adapter Open WebUI', link: '/extensions/packages/rpi-ui-adapter' },
            ]},
            { text: '任务、规划与协作', collapsed: true, items: [
              { text: 'rpi-plan-mode 只读规划', link: '/extensions/packages/rpi-plan-mode' },
              { text: 'rpi-goal 会话目标', link: '/extensions/packages/rpi-goal' },
              { text: 'rpi-todo 待办清单', link: '/extensions/packages/rpi-todo' },
              { text: 'rpi-optchat 会话记忆', link: '/extensions/packages/rpi-optchat' },
              { text: 'rpi-btw 只读旁问', link: '/extensions/packages/rpi-btw' },
              { text: 'rpi-ask-user 交互提问', link: '/extensions/packages/rpi-ask-user' },
              { text: 'rpi-permissions 权限策略', link: '/extensions/packages/rpi-permissions' },
              { text: 'rpi-permission-gate 确认门', link: '/extensions/packages/rpi-permission-gate' },
              { text: 'rpi-subagents 子 Agent', link: '/extensions/packages/rpi-subagents' },
              { text: 'rpi-orchestrator 任务图', link: '/extensions/packages/rpi-orchestrator' },
              { text: 'rpi-workflow 项目工作流', link: '/extensions/packages/rpi-workflow' },
              { text: 'rpi-background-tasks 后台任务', link: '/extensions/packages/rpi-background-tasks' },
            ]},
            { text: '代码、搜索与联网', collapsed: true, items: [
              { text: 'rpi-codemode 代码编排', link: '/extensions/packages/rpi-codemode' },
              { text: 'rpi-codegraph 代码索引', link: '/extensions/packages/rpi-codegraph' },
              { text: 'rpi-lens 诊断检查', link: '/extensions/packages/rpi-lens' },
              { text: 'rpi-edit-diagnostics 编辑诊断', link: '/extensions/packages/rpi-edit-diagnostics' },
              { text: 'rpi-websearch 网页搜索', link: '/extensions/packages/rpi-websearch' },
              { text: 'rpi-webfetch 网页抓取', link: '/extensions/packages/rpi-webfetch' },
            ]},
            { text: '模型、消息与平台集成', collapsed: true, items: [
              { text: 'rpi-mcp-adapter MCP 客户端', link: '/extensions/packages/rpi-mcp-adapter' },
              { text: 'rpi-mcp-server MCP 服务端', link: '/extensions/packages/rpi-mcp-server' },
              { text: 'rpi-im-message 飞书/企微机器人', link: '/extensions/packages/rpi-im-message' },
              { text: 'rpi-provider 模型供应商', link: '/extensions/packages/rpi-provider' },
              { text: 'rpi-voice 语音', link: '/extensions/packages/rpi-voice' },
              { text: 'rpi-office Office 文档', link: '/extensions/packages/rpi-office' },
              { text: 'rpi-langfuse Langfuse 追踪', link: '/extensions/packages/rpi-langfuse' },
              { text: 'rpi-node 节点服务', link: '/extensions/packages/rpi-node' },
              { text: 'rpi-mess 自托管群聊', link: '/extensions/packages/rpi-mess' },
              { text: 'rpi-a2a A2A 任务服务', link: '/extensions/packages/rpi-a2a' },
            ]},
          ],
        },
        {
          text: '开发与发布',
          items: [
            { text: '扩展编写指南', link: '/extensions/authoring' },
            { text: '打包与发布', link: '/extensions/publishing' },
          ],
        },
      ],
      '/rpi/': [
        {
          text: '开始',
          items: [
            { text: 'rpi 文档', link: '/rpi/' },
            { text: '安装与第一次运行', link: '/rpi/getting-started' },
            { text: '终端使用指南', link: '/rpi/guide' },
          ],
        },
        {
          text: '配置与扩展',
          items: [
            { text: '配置与模型', link: '/rpi/configuration' },
            { text: '资源管理', link: '/rpi/resources' },
            { text: '远程模式', link: '/rpi/remote' },
            { text: 'SDK 集成', link: '/rpi/sdk' },
            { text: '故障排查', link: '/rpi/troubleshooting' },
          ],
        },
      ],
    },
    search: { provider: 'local' },
  },
})
