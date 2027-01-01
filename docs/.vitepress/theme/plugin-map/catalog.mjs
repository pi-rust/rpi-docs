import data from './snapshot.json' with { type: 'json' }

// Pairs in the snapshot are [Simplified Chinese, English]. Keep IDs language-independent.
export function createCatalog(en) {
  const t = (zh, english) => en ? english : zh
  const text = value => Array.isArray(value) ? value[Number(en)] : value
  const names = {
    map: t('桌面地图', 'Map'), slots: t('挂载位置', 'Slots'), api: t('面板接口', 'Panel APIs'),
    bg: t('后台权限', 'Background'), features: t('能力清单', 'Capabilities'), examples: t('示例插件', 'Examples'),
  }
  const categories = {
    INSPECTOR: t('面板与工作台', 'Panels and workspace'), SESSION: t('会话与任务', 'Sessions and jobs'),
    PROJECT: t('项目操作', 'Project actions'), BROWSER: t('浏览器', 'Browser'), SCOPED_DATA: t('分区数据', 'Scoped data'),
  }
  const views = data.views.map(text)
  const groups = data.groups.map(g => ({ ...g, name: text(g.name), desc: text(g.desc), idea: text(g.idea) }))
  const scope = key => text(data.scope[key])
  const examplesFor = id => data.examples.filter(a => [...a.api, ...a.worker, ...a.slots].includes(id))
  function category(a, type) {
    if (type === 'slots') return groups[a.g - 1].name
    if (type === 'api') return categories[a.cat]
    if (type === 'examples') return t('清单', 'Schema') + ` v${a.schema}`
    if (type === 'features') return text(a.cat)
    if (a.id.startsWith('background.host.')) return t('项目脚本', 'Project worker')
    return a.id.includes('.connect.') ? t('跨插件连接', 'Plugin connections') : t('脚本权限', 'Worker permissions')
  }
  const entries = Object.keys(names).slice(1).flatMap(type => data[type].map(a => {
    const label = category(a, type)
    const host = a.worker === true ? a.id.replace(/^desktop\./, 'background.host.') : ''
    const search = [a.id, a.alias, a.name, a.desc, a.cat, label, names[type], a.kind, a.scope, a.scope?.map(scope),
      a.activation, a.slots, a.api, a.worker, host, a.local && 'localOnly 本机', a.doc, a.example?.plugin,
      a.g && groups[a.g - 1].idea, a.g && views[groups[a.g - 1].v]].filter(Boolean).join(' ').toLowerCase()
    return {
      ...a, type, label, search, hostGrant: host, action: a.kind?.[1] === 'Action',
      name: text(a.name), desc: text(a.desc), kind: text(a.kind), doc: text(a.doc),
    }
  }))
  const byId = new Map(entries.map(a => [a.id, a]))
  const flags = {
    slots: [t('原生组件', 'Native component'), t('上下文动作', 'Context action'), t('动态展示', 'Dynamic UI'),
      t('组件面板', 'Panel'), t('有示例', 'With example'), t('仅设备', 'Device only'), t('仅项目', 'Project only'), t('仅会话', 'Session only')],
    api: [t('本机声明', 'Local only'), t('项目脚本可用', 'Worker support'), t('有示例', 'With example')],
    examples: [t('有面板动作', 'Panel actions'), t('有后台脚本', 'Worker'), t('有原生资源', 'Native resources')],
  }
  function matches(a, flag) {
    if (flag === '') return true
    if (a.type === 'slots') {
      if (flag < 4) return a.flags[flag]
      if (flag === 4) return !!a.example
      return a.scope.length === 1 && a.scope[0] === ['device', 'project', 'session'][flag - 5]
    }
    if (a.type === 'api') return [a.local, a.worker, examplesFor(a.id).length][flag]
    if (a.type === 'examples') return [a.api, a.worker, a.resource][flag].length
  }
  return { t, names, views, groups, scope, examplesFor, entries, byId, flags, matches }
}
