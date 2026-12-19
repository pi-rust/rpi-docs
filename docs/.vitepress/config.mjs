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
  description: 'WorkrPi 和 rpi CLI 的使用文档',
  head,
  themeConfig: {
    nav: [
      { text: 'WorkrPi', link: '/workrpi/', activeMatch: '^/workrpi(?:/|$)' },
      { text: 'rpi CLI', link: '/rpi/', activeMatch: '^/rpi(?:/|$)' },
    ],
    sidebar: {
      '/workrpi/': [
        {
          text: 'WorkrPi',
          items: [
            { text: '概览', link: '/workrpi/' },
            { text: '开始工作', link: '/workrpi/getting-started' },
          ],
        },
      ],
      '/rpi/': [
        {
          text: 'rpi CLI',
          items: [
            { text: '概览', link: '/rpi/' },
            { text: '启动会话', link: '/rpi/getting-started' },
          ],
        },
      ],
    },
    search: { provider: 'local' },
  },
})
