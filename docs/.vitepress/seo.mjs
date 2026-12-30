import { writeFile } from 'node:fs/promises'
import { join } from 'node:path'

const origin = 'https://rpi-docs.bigfisharc.cn'
const locales = ['zh-CN', 'en-US']
const pagePath = file => '/' + file.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '.html')

// Prefer the editor's description. Otherwise use prose, never a code block or a table.
function descriptions(md) {
  md.core.ruler.push('page-description', ({ env, tokens }) => {
    if (!env.relativePath || !env.frontmatter || env.frontmatter.description) return
    for (const [i, token] of tokens.entries()) {
      if (token.type !== 'paragraph_open' || token.level !== 0) continue
      const text = tokens[i + 1].children
        .map(t => t.type === 'text' || t.type === 'code_inline' ? t.content : t.type === 'softbreak' ? ' ' : '')
        .join('').replace(/\s+/g, ' ').trim()
      if (text.length < 20) continue
      const limit = env.relativePath.startsWith('en/') ? 165 : 100
      const part = text.slice(0, limit)
      const end = Math.max(part.lastIndexOf('。'), part.lastIndexOf('. '))
      if (text.length <= limit) env.frontmatter.description = text
      else if (end >= 32) env.frontmatter.description = part.slice(0, end + 1)
      else env.frontmatter.description = part.replace(/\s+\S{1,20}$/, '').replace(/[,，、;；:]$/, '') + '…'
      break
    }
  })
}

function structuredData({ url, lang, title, description, siteName, home, section, blog, image, author, date }) {
  const site = { '@type': 'WebSite', '@id': origin + '/#website', name: 'rpi Docs', url: origin + '/', inLanguage: locales }
  const page = {
    '@type': blog ? 'BlogPosting' : home ? 'WebPage' : url.endsWith('/') ? 'CollectionPage' : 'TechArticle',
    url, name: title, description, inLanguage: lang, isPartOf: { '@id': site['@id'] },
  }
  if (blog || page['@type'] === 'TechArticle') page.headline = title
  if (blog) {
    page.datePublished = date instanceof Date ? date.toISOString().slice(0, 10) : date
    page.image = image
    if (author) page.author = { '@type': 'Person', name: author }
  }
  const graph = [site, page]
  if (!home) {
    const root = origin + (lang === 'en-US' ? '/en/' : '/')
    const crumbs = [[siteName, root]]
    if (section && section.url !== url) crumbs.push([section.text, section.url])
    crumbs.push([title, url])
    graph.push({
      '@type': 'BreadcrumbList',
      itemListElement: crumbs.map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })),
    })
  }
  return JSON.stringify({ '@context': 'https://schema.org', '@graph': graph }).replaceAll('<', '\\u003c')
}

// Both the HTML and SPA navigation use page.frontmatter.head. Build discovery
// files from the same records so drafts and archive copies never leak into them.
export function createSeo() {
  const pages = new Map()
  return {
    markdown: { config: descriptions },
    transformPageData(page, { siteConfig }) {
      const { relativePath: file, frontmatter: fm } = page
      const en = file.startsWith('en/')
      const local = file.replace(/^en\//, '')
      const hasTranslation = siteConfig.pages.includes(en ? local : 'en/' + local)
      if (!hasTranslation) fm.untranslated = true
      // Page data is also embedded in VitePress's generated Vue script block.
      if (typeof page.description !== 'string' || /<\/?script\b/i.test(page.description)) {
        throw new Error(`${file}: use a plain-text description without script tags`)
      }
      const head = (fm.head ??= [])
      const robots = head.find(([tag, attrs]) => tag === 'meta' && attrs.name === 'robots')
      if (local.startsWith('blog/materials/') || local.endsWith('.draft.md') || local === '404.md') {
        if (!robots) head.push(['meta', { name: 'robots', content: 'noindex, follow' }])
        return
      }
      if (/\bnoindex\b/i.test(robots?.[1].content)) return

      const site = siteConfig.site.locales[en ? 'en' : 'root']
      const path = pagePath(file)
      const url = origin + path
      const home = local === 'index.md'
      const blog = local.startsWith('blog/posts/')
      const title = page.title || site.title
      const description = page.description || title
      const nav = site.themeConfig.nav.find(item => path.startsWith(item.link))
      const section = nav && { text: nav.text, url: origin + nav.link }
      const cover = typeof fm.cover === 'string' && /^\/images\/[\w/-]+\.(?:png|jpe?g|webp)$/i.test(fm.cover) ? fm.cover : null
      const image = origin + (cover || `/images/share/${en ? 'en' : 'zh'}.jpg`)
      const links = hasTranslation ? [
        { lang: locales[0], url: origin + pagePath(local) },
        { lang: locales[1], url: origin + pagePath('en/' + local) },
        { lang: 'x-default', url: origin + pagePath(local) },
      ] : []
      head.push(['link', { rel: 'canonical', href: url }])
      for (const link of links) head.push(['link', { rel: 'alternate', hreflang: link.lang, href: link.url }])
      const og = {
        type: blog ? 'article' : 'website', site_name: site.title, title, description, url, image,
        'image:alt': cover ? title : (en ? 'rpi Docs – Rust coding agents with rpi and WorkrPi' : 'rpi 文档 · 用 Rust 构建编程智能体'),
        locale: site.lang.replace('-', '_'),
      }
      for (const [name, content] of Object.entries(og)) head.push(['meta', { property: `og:${name}`, content }])
      if (links.length) head.push(['meta', { property: 'og:locale:alternate', content: en ? 'zh_CN' : 'en_US' }])
      head.push(['meta', { name: 'twitter:card', content: 'summary_large_image' }])
      head.push(['script', { type: 'application/ld+json' }, structuredData({
        url, lang: site.lang, title, description, siteName: site.title, home, section, blog, image,
        author: fm.author, date: fm.date,
      })])
      pages.set(path, { title, description, links })
      return { description }
    },
    transformHead({ page, description }) {
      // VitePress 1.6 embeds the default description verbatim. Use its escaped
      // head attribute renderer for quotes and other special characters.
      return [
        ['meta', { name: 'description', content: description }],
        ...(page === '404.md' ? [['meta', { name: 'robots', content: 'noindex' }]] : []),
      ]
    },
    sitemap: {
      hostname: origin,
      transformItems(items) {
        return items.flatMap(({ url }) => {
          const path = '/' + url
          const data = pages.get(path)
          return data ? [{ url: origin + path, links: data.links }] : []
        })
      },
    },
    async buildEnd({ outDir }) {
      const lines = [
        '# rpi & WorkrPi', '',
        '> rpi 是用 Rust 编写的编程智能体运行时和终端工具。WorkrPi 是连接本机或远程节点的桌面工作台和移动客户端。',
        '> rpi is a Rust coding agent runtime and terminal tool. WorkrPi provides desktop and mobile clients for local and remote nodes.', '',
        '以下指南按语言分组，安装示例的版本以各页标注为准。', '',
        'Guides are grouped by language. Check the version in each installation example.', '',
      ]
      for (const [prefix, heading] of [['', '简体中文'], ['/en', 'English']]) {
        lines.push(`## ${heading}`, '')
        for (const route of guideRoutes) {
          const path = prefix + route
          const entry = pages.get(path)
          if (!entry) throw new Error(`Missing public guide for llms.txt: ${path}`)
          lines.push(`- [${entry.title}](${origin}${path}): ${entry.description}`)
        }
        lines.push('')
      }
      await writeFile(join(outDir, 'llms.txt'), lines.join('\n'))
      await writeFile(join(outDir, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${origin}/sitemap.xml\n`)
    },
  }
}

const guideRoutes = [
  '/', '/rpi/', '/rpi/getting-started.html', '/rpi/configuration.html', '/rpi/guide.html',
  '/rpi/sdk.html', '/rpi/lifecycle.html', '/rpi/resources.html', '/rpi/troubleshooting.html',
  '/rpi/entry-memory-benchmark.html',
  '/extensions/', '/extensions/catalog.html', '/extensions/authoring.html', '/extensions/first-tool.html',
  '/extensions/guides/remote.html', '/extensions/guides/integrations.html',
  '/packages/', '/skills/', '/workrpi/', '/workrpi/getting-started.html', '/workrpi/desktop/collaboration.html',
  '/plugins/', '/plugins/usage.html', '/ecosystem/', '/ecosystem/submit.html', '/updates/', '/blog/',
]
