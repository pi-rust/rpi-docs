<script setup>
import { computed } from 'vue'

const props = defineProps({ entry: Object, catalog: Object })
const emit = defineEmits(['jump', 'locate', 'copy'])
const { t, names, scope, groups, byId, entries, examplesFor } = props.catalog
const a = computed(() => props.entry)
const regions = computed(() => groups.filter(g => g.ops.includes(a.value.id) || g.guide.includes(a.value.id)))
const relations = computed(() => {
  const item = a.value
  if (item.type === 'examples') return [
    [names.slots, item.slots], [names.api, item.api], [names.bg, item.worker],
  ]
  const examples = item.type === 'features'
    ? entries.filter(e => e.type === 'examples' && [item.doc, ...item.refs].some(path =>
      path.startsWith(e.doc.slice(0, -'plugin.json'.length)) || path.includes('/' + e.doc.split('/')[1].replace(/^work-plugin-/, '') + '.')))
    : examplesFor(item.id)
  const links = [[names.examples, examples.map(e => e.id)]]
  if (item.g) links.push([t('相关接口，按需授权', 'Related APIs, separate grants'), groups[item.g - 1].ops])
  return links
})
const rule = computed(() => {
  const { id, cat } = a.value
  if (id.startsWith('desktop.secrets.')) return t('预先声明允许的域名。凭据保留在宿主中。', 'Declare allowed domains first. Credentials stay with the host.')
  if (id.startsWith('desktop.runtime.')) return t('需匹配的后台脚本和单独授权。项目和设备脚本分别控制。', 'Requires a matching worker and separate grants for project and device controls.')
  if (cat === 'BROWSER') return t('绑定当前标签页。选区、截图、上传与下载分别授权。', 'Bound to the current tab. Selection, capture, upload and download require separate grants.')
  if (cat === 'SCOPED_DATA') return t('至少声明一个项目或会话面板。每次读写加密文档都需要确认。', 'Declare a project or session panel. Confirm each encrypted document read or write.')
  if (['SESSION', 'PROJECT'].includes(cat) || id === 'desktop.offerEditorServices') return t('归档需包含相应的项目面板。调用时复核绑定与授权。', 'Include the corresponding project panel in the archive. Recheck binding and grants at call time.')
})
</script>

<template>
  <div class="entry" :key="a.id">
    <div class="meta">{{ names[a.type] }} · {{ a.label }}</div>
    <strong class="heading">{{ a.name }}</strong>
    <button class="copy-id" @click="emit('copy', a.id)"><span>{{ a.id }}</span> {{ t('复制', 'Copy') }}</button>
    <div v-if="a.desc">{{ a.desc }}</div>
    <template v-if="a.g">
      <button class="inline" @click="emit('locate', a.g)">↗ {{ t('在地图定位', 'Locate on map') }} · {{ groups[a.g - 1].name }}</button>
      <div class="badges">
        <span>{{ a.kind }}</span>
        <span v-if="a.flags[1]">{{ t('上下文动作', 'Context action') }}</span>
        <span v-if="a.flags[2]">{{ t('动态展示', 'Dynamic UI') }}</span>
        <span v-if="a.flags[5]">{{ t('浏览器绑定', 'Browser binding') }}</span>
      </div>
      <b>{{ t('允许的作用域', 'Allowed scopes') }}</b>
      <div v-for="key in a.scope" :key="key">{{ scope(key) }} · <span class="mono">{{ key }}</span></div>
      <b>{{ t('接入要求', 'Requirements') }}</b>
      <div v-if="a.action">{{ t('声明 action，核对该位置允许的动作类型。', 'Declare action and check which action types this slot accepts.') }}</div>
      <div v-if="a.flags[1]">{{ t('接收点击上下文需要单独授权。显示入口不会自动获得正文。', 'Reading click context requires separate permission. Displaying the entry grants no content access.') }}</div>
      <div v-if="a.id === 'settings.sections' || a.flags[3]">{{ t('设置区和面板不能直接声明 action。', 'Settings sections and panels cannot declare action directly.') }}</div>
      <div v-if="a.flags[3]">{{ t('在 panels/component.json 中匹配面板 ID 和 slot。逐项声明和授权面板动作。', 'Match the panel ID and slot in panels/component.json. Declare and authorize actions individually.') }}</div>
      <div v-if="a.flags[5]">{{ t('只能打开绑定当前浏览器的面板。读取选区、截图和文件传输另行审核。', 'Only open a panel bound to the current browser. Review selection, capture and file transfers separately.') }}</div>
      <div v-if="a.flags[0]">{{ t('可声明 component，控件受位置及表单规则限制。', 'Declare component subject to slot and form rules.') }}</div>
      <div>{{ t('读取数据或执行操作时需核对相应权限。', 'Check the corresponding grants before reading data or executing actions.') }}</div>
      <div v-if="a.alias">{{ t('兼容别名', 'Alias') }} · {{ a.alias }}</div>
      <details v-if="a.example">
        <summary>{{ t('清单片段', 'Manifest excerpt') }} · {{ a.example.plugin }}</summary>
        <div>{{ t('摘自 contributions，目标面板与依赖另行声明。', 'From contributions. Declare targets and dependencies separately.') }}</div>
        <pre>{{ JSON.stringify(a.example.item, null, 2) }}</pre>
        <button class="inline" @click="emit('copy', JSON.stringify(a.example.item, null, 2))">{{ t('复制片段', 'Copy excerpt') }}</button>
      </details>
    </template>
    <template v-else-if="a.type === 'api'">
      <div>{{ t('在 panels/component.json 的 actions 中声明此 capability。', 'Declare this capability in actions in panels/component.json.') }}</div>
      <div>{{ a.local ? t('需要 localOnly: true、本机连接和单独授权。', 'Requires localOnly: true, a local connection and separate permission.') : t('按节点、当前绑定和动作核对授权与确认要求。', 'Check node availability, binding, grants and user confirmation for each action.') }}</div>
      <div v-if="rule">{{ rule }}</div>
      <b>{{ t('SDK 类型 · 请求与响应', 'SDK request and response types') }}</b>
      <pre>{{ a.signature }}</pre>
      <template v-if="a.hostGrant">
        <b>{{ t('项目脚本权限', 'Project worker permission') }}</b>
        <button class="copy-id" @click="emit('copy', a.hostGrant)"><span>{{ a.hostGrant }}</span> {{ t('复制', 'Copy') }}</button>
        <div>{{ t('另需 background.run。面板授权不会延伸至后台。', 'Also requires background.run. Panel grants do not extend to workers.') }}</div>
      </template>
    </template>
    <div v-else-if="a.type === 'bg'">
      {{ t('在 plugin.json 的 background.permissions 中声明，独立于面板授权。', 'Declare in background.permissions in plugin.json separately from panel grants.') }}
      {{ a.id === 'background.run' ? t('用户须允许启动脚本。', 'Users must allow the worker to start.') : t('还需 background.run 及相应激活条件。', 'Requires background.run and matching activation conditions.') }}
    </div>
    <template v-else-if="a.type === 'examples'">
      <div>{{ t('版本', 'Version') }} {{ a.v }} · WorkrPi {{ a.host || t('见清单', 'See manifest') }}</div>
      <div v-if="a.activation">{{ t('后台激活', 'Activation') }} · {{ a.activation }}</div>
      <div v-if="a.resource.length">{{ t('安装前另行审核原生资源', 'Review native resources before installation') }} · {{ a.resource.join(', ') }}</div>
      <b>{{ t('清单贡献类型', 'Contributions') }}</b>
      <div>{{ a.kinds.join(', ') || t('后台脚本', 'Worker') }}</div>
      <div v-if="!a.api.length && !a.worker.length">{{ t('未声明面板动作或后台权限，仍需核对依赖、资源和静态动作。', 'No panel actions or worker grants declared. Check dependencies, resources and static actions.') }}</div>
    </template>
    <template v-if="regions.length">
      <b>{{ t('相关区域', 'Related regions') }}</b>
      <button v-for="g in regions" :key="g.id" class="row" @click="emit('locate', g.id)">{{ g.name }} ↗</button>
    </template>
    <template v-for="[title, ids] in relations" :key="title">
      <b v-if="ids.length">{{ title }} · {{ ids.length }}</b>
      <template v-for="id in ids" :key="id">
        <button v-if="byId.has(id)" class="row" @click="emit('jump', id)">{{ byId.get(id).name }}<span class="mono">{{ id }}</span></button>
        <div v-else class="mono">
          {{ id }}
          <div v-if="id.startsWith('node.')">{{ t('节点能力需要已启用且获准的组件，并受节点认证与本机限制约束。', 'Node actions require an enabled, authorized component. Node authentication and local restrictions apply.') }}</div>
        </div>
      </template>
    </template>
    <b>{{ t('仓库依据', 'Repository references') }}</b>
    <div v-for="path in [a.doc, ...(a.refs || [])]" :key="path" class="mono">{{ path }}</div>
    <div v-if="a.line" class="mono">crates/foundation/work-plugin-api/src/ui.rs#L{{ a.line }}</div>
  </div>
</template>
