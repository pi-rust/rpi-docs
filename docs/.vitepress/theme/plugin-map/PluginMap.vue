<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import { useData, withBase } from 'vitepress'
import { createCatalog } from './catalog.mjs'
import EntryDetails from './EntryDetails.vue'

const { lang, isDark } = useData()
const en = lang.value.startsWith('en')
const catalog = createCatalog(en)
const { t, names, views, groups, entries, byId, flags, matches } = catalog
const mode = ref('map')
const groupId = ref(7)
const group = computed(() => groups[groupId.value - 1])
const areas = computed(() => groups.filter(g => g.v === group.value.v))
const scene = computed(() => {
  const file = ['workspace', 'dev', 'browser', 'settings'][group.value.v]
  return withBase(`/images/plugin-map/${file}${en ? '-en' : ''}.svg`) + (isDark.value ? '#dark' : '')
})
const showPins = ref(true)
const query = ref('')
const filter = ref('')
const flag = ref('')
const selected = ref('')
const map = computed(() => mode.value === 'map')
const pool = computed(() => entries.filter(a => mode.value === 'all' || a.type === mode.value))
const category = a => mode.value === 'all' ? names[a.type] : a.label
const options = computed(() => [...new Set(pool.value.map(category))])
const results = computed(() => {
  const q = query.value.trim().toLowerCase()
  const terms = q.split(/\s+/)
  const rows = pool.value.filter(a => (filter.value ? category(a) === filter.value : mode.value !== 'features' || !a.id.startsWith('D'))
    && matches(a, flag.value) && terms.every(part => a.search.includes(part)))
  const exact = rows.findIndex(a => a.id.toLowerCase() === q)
  if (exact > 0) rows.unshift(...rows.splice(exact, 1))
  return rows
})
const current = computed(() => map.value ? byId.get(selected.value) : results.value.find(a => a.id === selected.value) || results.value[0])
const related = computed(() => [
  [names.slots, entries.filter(a => a.g === groupId.value).map(a => a.id)],
  [t('相关面板接口', 'Related panel APIs'), group.value.ops],
  [t('能力与案例', 'Capabilities and cases'), group.value.guide],
])
const root = ref(null)
const canvas = ref(null)
const detail = ref(null)
const list = ref(null)
const search = ref(null)
const feedback = ref('')
let timer
let resizeObserver
const pad = n => String(n).padStart(2, '0')
function zone([x, y, width, height]) {
  return { left: x / 10 + '%', top: y / 6.84 + '%', width: width / 10 + '%', height: height / 6.84 + '%' }
}
function pinStyle({ zone: [x, y, width, height], pin }) {
  return { left: (pin[0] - x) / width * 100 + '%', top: (pin[1] - y) / height * 100 + '%' }
}
function centerPin() {
  if (canvas.value) canvas.value.scrollLeft = group.value.pin[0] / 1000 * canvas.value.scrollWidth - canvas.value.clientWidth / 2
}
function align() {
  centerPin()
  if (detail.value) detail.value.scrollTop = 0
  if (list.value) {
    const item = list.value.querySelector('[aria-pressed=true]')
    if (!item) list.value.scrollTop = 0
    else if (item.offsetTop < list.value.scrollTop || item.offsetTop + item.offsetHeight > list.value.scrollTop + list.value.clientHeight) list.value.scrollTop = item.offsetTop
  }
}
function reset(next) {
  mode.value = next
  selected.value = filter.value = flag.value = query.value = ''
}
function hash() {
  const params = new URLSearchParams({ mode: mode.value })
  if (map.value) {
    params.set('g', groupId.value)
    if (!showPins.value) params.set('hide', '1')
  }
  if (selected.value) params.set('id', selected.value)
  if (query.value) params.set('query', query.value)
  if (filter.value) params.set('filter', filter.value)
  if (flag.value !== '') params.set('flag', flag.value)
  return '#' + params
}
function restore() {
  const params = new URLSearchParams(location.hash.slice(1))
  const next = params.get('mode')
  reset(Object.hasOwn(names, next) || next === 'all' ? next : 'map')
  const a = byId.get(params.get('id'))
  if (map.value) {
    groupId.value = a?.g || groups.find(g => g.id === Number(params.get('g')))?.id || 7
    showPins.value = params.get('hide') !== '1'
    if (a?.g) selected.value = a.id
  } else {
    if (next === 'all') query.value = (params.get('query') || '').slice(0, 160)
    if (options.value.includes(params.get('filter'))) filter.value = params.get('filter')
    const key = params.get('flag')
    if (key && /^\d$/.test(key) && flags[next]?.[Number(key)]) flag.value = Number(key)
    if (results.value.includes(a)) selected.value = a.id
  }
  nextTick(align)
}
function update(focus = false, replace = false) {
  const url = hash()
  if (url !== location.hash) history[replace ? 'replaceState' : 'pushState'](history.state, '', url)
  nextTick(() => {
    align()
    if (focus && detail.value) {
      detail.value.focus({ preventScroll: true })
      detail.value.scrollIntoView({ block: 'nearest' })
    }
  })
}
function switchMode(next, label = '') {
  reset(next)
  filter.value = label
  update()
}
function locate(id, focus = false) {
  reset('map')
  groupId.value = id
  showPins.value = true
  update(focus)
  if (!focus) nextTick(() => canvas.value?.scrollIntoView({ block: 'nearest' }))
}
function jump(id) {
  const a = byId.get(id)
  if (map.value ? a.g !== groupId.value : !results.value.includes(a)) {
    reset(a.type)
    if (a.type === 'features' && id.startsWith('D')) filter.value = a.label
  }
  selected.value = id
  update(true)
}
function find(value) {
  const replace = mode.value === 'all'
  reset(value.trim() ? 'all' : 'map')
  query.value = value
  update(false, replace)
}
function focusSection(id) {
  const row = [...detail.value.querySelectorAll('[data-id]')].find(el => el.dataset.id === id)
  row?.focus({ preventScroll: true })
  row?.scrollIntoView({ block: 'start' })
}
function back() {
  const previous = selected.value
  if (map.value && selected.value) selected.value = ''
  else if (map.value) return search.value.blur()
  else reset('map')
  update()
  nextTick(() => {
    if (byId.get(previous)?.g === groupId.value) focusSection(previous)
    else root.value.querySelector('.modes button').focus()
  })
}
async function copy(value) {
  try {
    await navigator.clipboard.writeText(value)
    feedback.value = t('已复制', 'Copied')
  } catch {
    feedback.value = t('请手动复制', 'Copy manually')
    window.prompt(feedback.value, value)
  }
  clearTimeout(timer)
  timer = setTimeout(() => { feedback.value = '' }, 2000)
}
function copyLink() { copy(location.href.split('#')[0] + hash()) }
function shortcut(event) {
  if (event.isComposing || event.altKey || event.ctrlKey || event.metaKey || document.querySelector('dialog[open]')) return
  if (event.key === '/' && !event.target.closest('input, textarea, select, [contenteditable]')) {
    event.preventDefault()
    event.stopPropagation()
    search.value.focus()
    search.value.select()
  }
}
onMounted(() => {
  restore()
  resizeObserver = new ResizeObserver(centerPin)
  resizeObserver.observe(root.value)
  window.addEventListener('hashchange', restore)
  window.addEventListener('keydown', shortcut, true)
})
onUnmounted(() => {
  clearTimeout(timer)
  resizeObserver.disconnect()
  window.removeEventListener('hashchange', restore)
  window.removeEventListener('keydown', shortcut, true)
})
</script>

<template>
  <section ref="root" class="plugin-map" tabindex="-1" :aria-label="t('插件扩展地图', 'Plugin extension map')" @keydown.esc.prevent="back">
    <div class="tools">
      <input ref="search" type="search" maxlength="160" :value="query" :aria-label="t('搜索所有目录', 'Search all catalogs')"
        :placeholder="t('搜索位置、接口、示例或编号  /', 'Search slots, APIs, examples or IDs  /')"
        @input="find($event.target.value)" @keydown.enter.prevent="current && jump(current.id)">
      <button @click="copyLink">{{ t('复制当前链接', 'Copy link') }}</button>
      <button @click="groupId = 7; showPins = true; switchMode('map')">{{ t('重置', 'Reset') }}</button>
      <span class="feedback" role="status">{{ feedback }}</span>
    </div>
    <div class="modes">
      <button v-for="(name, key) in names" :key="key" :aria-pressed="mode === key" @click="switchMode(key)">
        {{ name }} <small v-if="key !== 'map'">{{ entries.filter(a => a.type === key && !(key === 'features' && a.id.startsWith('D'))).length }}</small>
      </button>
    </div>
    <div class="panes">
      <div v-if="map" class="panel">
        <div class="bar scenes">
          <button v-for="(view, i) in views" :key="view" :aria-pressed="group.v === i" @click="locate([7, 12, 17, 19][i])">{{ view }}</button>
          <button class="inline" @click="showPins = !showPins; update()">{{ showPins ? t('隐藏标记', 'Hide pins') : t('显示标记', 'Show pins') }}</button>
        </div>
        <div ref="canvas" class="canvas">
          <div class="scene">
            <img :src="scene" :alt="t('WorkrPi 桌面示意图', 'WorkrPi desktop illustration') + ' · ' + views[group.v]" width="1000" height="684" role="button" tabindex="0" aria-haspopup="dialog" :aria-label="t('放大示意图', 'Enlarge diagram') + ' · ' + views[group.v]" @load="centerPin">
            <template v-if="showPins">
              <button v-for="g in areas" :key="g.id" class="region" :aria-pressed="group.id === g.id"
                :aria-label="pad(g.id) + ' ' + g.name" :title="g.name" :style="zone(g.zone)" @click="locate(g.id, true)">
                <span class="pin" :style="pinStyle(g)">{{ pad(g.id) }}</span>
              </button>
            </template>
          </div>
        </div>
        <div class="hint">
          {{ t('点击编号或所在区域查看挂载位置。', 'Select a pin or region to see its slots.') }}
          <button class="inline" @click="canvas.querySelector('img').click()">{{ t('放大示意图', 'Enlarge diagram') }}</button>
        </div>
        <div class="chips">
          <button v-for="g in areas" :key="g.id" :aria-pressed="group.id === g.id" @click="locate(g.id, true)">{{ pad(g.id) }} {{ g.name }}</button>
        </div>
      </div>
      <div v-else class="panel">
        <div class="bar">
          <strong aria-live="polite">{{ results.length }} {{ t('项', 'results') }}</strong>
          <select v-model="filter" :aria-label="t('按分类筛选', 'Filter by category')" @change="selected = ''; update()">
            <option value="">{{ mode === 'features' ? t('八组能力', 'Eight capability groups') : t('全部分类', 'All categories') }}</option>
            <option v-for="label in options" :key="label">{{ label }}</option>
          </select>
          <select v-if="flags[mode]" v-model="flag" :aria-label="t('按特性筛选', 'Filter by attribute')" @change="selected = ''; update()">
            <option value="">{{ t('全部特性', 'All attributes') }}</option>
            <option v-for="(label, i) in flags[mode]" :key="label" :value="i">{{ label }}</option>
          </select>
          <button v-if="mode === 'features'" @click="switchMode('features', t('界面候选', 'UI candidates'))">{{ t('界面候选', 'UI candidates') }} 45</button>
          <button v-if="query || filter || flag !== ''" class="inline" @click="switchMode(query ? 'map' : mode)">{{ t('清除筛选', 'Clear filters') }}</button>
        </div>
        <div ref="list" class="results">
          <button v-for="a in results" :key="a.id" class="row" :aria-pressed="current?.id === a.id" @click="jump(a.id)">
            {{ a.name }}<span class="mono">{{ a.id }}</span><small>{{ mode === 'all' ? names[a.type] : a.label }}</small>
          </button>
          <div v-if="!results.length" class="hint">{{ t('没有匹配项。试试 composer.actions 或 E03。', 'No matches. Try composer.actions or E03.') }}</div>
        </div>
      </div>
      <div v-if="map || current" ref="detail" class="panel detail" tabindex="-1" role="region" :aria-label="t('扩展详情', 'Extension details')">
        <template v-if="current">
          <button class="inline" @click="map ? back() : list.querySelector('[aria-pressed=true]')?.focus()">← {{ map ? group.name : t('返回列表', 'Back to list') }}</button>
          <EntryDetails :entry="current" :catalog="catalog" @jump="jump" @locate="locate" @copy="copy" />
        </template>
        <template v-else>
          <strong class="heading">{{ pad(group.id) }} · {{ group.name }} <small>{{ group.count }} {{ t('个位置', 'slots') }}</small></strong>
          <div>{{ group.desc }}</div>
          <div class="idea">{{ group.idea }}</div>
          <div class="chips">
            <button @click="switchMode('slots', group.name)">{{ t('筛选此区域', 'Filter slots') }} →</button>
            <button v-for="[label, ids] in related.slice(1)" :key="label" @click="focusSection(ids[0])">{{ label }}</button>
          </div>
          <template v-for="[label, ids] in related" :key="label">
            <b>{{ label }}</b>
            <button v-for="id in ids" :key="id" class="row" :data-id="id" @click="jump(id)">{{ byId.get(id).name }}<span class="mono">{{ id }}</span></button>
          </template>
        </template>
      </div>
    </div>
  </section>
</template>

<style src="./map.css"></style>
