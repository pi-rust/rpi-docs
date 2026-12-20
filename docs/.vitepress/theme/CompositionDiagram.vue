<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'

const { lang } = useData()
const zh = computed(() => !String(lang.value || '').toLowerCase().startsWith('en'))

const t = computed(() => zh.value
  ? {
      aria: '库优先组合关系图：核心库由扩展、技能与提示词组合成 Agent Package，再加上桌面 UI 成为 WorkrPi 桌面插件，全部组合为完整 Agent。',
      coreKicker: '核心库 · 库优先（LIBRARY-FIRST）',
      coreTitle: 'Rust Agent 核心库',
      blocks: [
        {
          title: '扩展 Extensions',
          mono: 'Rust cdylib',
          bullets: ['工具 · Provider', '命令 · 事件处理器', '服务入口（RPC / HTTP / ACP）'],
        },
        {
          title: '技能 Skills',
          mono: 'SKILL.md',
          bullets: ['说明步骤与适用条件', '参考资料 · 脚本', '自动发现 / /skill:名称'],
        },
        {
          title: '提示词 Prompts',
          mono: 'instructions · commands',
          bullets: ['常驻指令 SYSTEM.md', 'AGENTS.md · 项目上下文', '提示词命令模板'],
        },
      ],
      compose: '组合 Compose',
      packageKicker: '可分发内核 · DISTRIBUTABLE CORE',
      packageTitle: 'Agent Package',
      packageSub: '技能 + 扩展 + 提示词（+ 常驻指令）',
      packageMono: 'ZIP · rpi-package.json · 主包 main package',
      plusUi: '+ 桌面 UI',
      pluginKicker: '桌面产品化 · DESKTOP PRODUCT',
      pluginTitle: 'WorkrPi 桌面插件',
      pluginSub: 'Package + UI：面板 · 入口 · 命令模板 · 权限',
      pluginMono: 'TAR · plugin.json',
      combined: '所有加在一起',
      agentKicker: 'COMPLETE AGENT · 完整 Agent',
      agentTitle: '完整 Agent',
      agentFormula: '核心库 + 模型 + 工具 + 技能 + 扩展 + 提示词 + Package + 插件 + UI + 会话 / 协同',
      agentChips: [
        { label: '终端 CLI', x: 69, w: 96 },
        { label: 'WorkrPi 桌面 / 移动', x: 173, w: 174 },
        { label: '浏览器 Web', x: 355, w: 118 },
        { label: 'IDE · ACP', x: 481, w: 104 },
        { label: 'MCP · A2A · 机器人', x: 593, w: 158 },
      ],
      caption: '图：库优先的组合关系——核心库是引擎，扩展 / 技能 / 提示词组合成可分发内核（Package），加上桌面 UI 成为插件，全部组合为完整 Agent。',
    }
  : {
      aria: 'Library-first composition diagram: the core libraries combine with extensions, skills, and prompts into an Agent Package; adding desktop UI makes a WorkrPi desktop plugin; everything combined forms a complete Agent.',
      coreKicker: 'CORE LIBRARIES · LIBRARY-FIRST',
      coreTitle: 'Rust Agent Core Libraries',
      blocks: [
        {
          title: 'Extensions',
          mono: 'Rust cdylib',
          bullets: ['Tools · Providers', 'Commands · Event handlers', 'Services (RPC / HTTP / ACP)'],
        },
        {
          title: 'Skills',
          mono: 'SKILL.md',
          bullets: ['Guidance, steps & triggers', 'References · scripts', 'Auto-discovery / /skill:name'],
        },
        {
          title: 'Prompts',
          mono: 'instructions · commands',
          bullets: ['Persistent SYSTEM.md', 'AGENTS.md · project context', 'Prompt command templates'],
        },
      ],
      compose: 'Compose',
      packageKicker: 'DISTRIBUTABLE CORE',
      packageTitle: 'Agent Package',
      packageSub: 'Skills + Extensions + Prompts (+ instructions)',
      packageMono: 'ZIP · rpi-package.json · main package',
      plusUi: '+ Desktop UI',
      pluginKicker: 'DESKTOP PRODUCT',
      pluginTitle: 'WorkrPi Desktop Plugin',
      pluginSub: 'Package + UI: panels · entries · command templates · permissions',
      pluginMono: 'TAR · plugin.json',
      combined: 'Everything combined',
      agentKicker: 'COMPLETE AGENT',
      agentTitle: 'Complete Agent',
      agentFormula: 'Core libs + Model + Tools + Skills + Extensions + Prompts + Package + Plugin + UI + Sessions / Collaboration',
      agentChips: [
        { label: 'Terminal CLI', x: 69, w: 102 },
        { label: 'WorkrPi Desktop / Mobile', x: 179, w: 200 },
        { label: 'Browser Web', x: 387, w: 112 },
        { label: 'IDE · ACP', x: 507, w: 88 },
        { label: 'MCP · A2A · Bots', x: 603, w: 136 },
      ],
      caption: 'Diagram: library-first composition — the core libraries are the engine; extensions, skills, and prompts compose into a distributable Package; adding desktop UI makes a Plugin; everything combined is a complete Agent.',
    })

const coreChips = [
  { label: 'rpi-ai', x: 56, w: 126 },
  { label: 'rpi-agent', x: 190, w: 130 },
  { label: 'rpi-tools', x: 328, w: 126 },
  { label: 'rpi-harness', x: 462, w: 134 },
  { label: 'rpi-plugin-sdk', x: 604, w: 160 },
]

const cards = [
  { x: 40, titleX: 58, accent: '#0f766e' },
  { x: 292, titleX: 310, accent: '#2563eb' },
  { x: 544, titleX: 562, accent: '#b45309' },
]
</script>

<template>
  <figure class="composition-figure">
    <div class="composition-scroll">
      <svg class="composition-svg" viewBox="0 0 820 832" role="img" :aria-label="t.aria">
        <title>{{ t.aria }}</title>
        <defs>
          <marker id="cd-arrowhead" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" class="arrow-head" />
          </marker>
        </defs>

        <!-- Core libraries -->
        <rect x="40" y="16" width="740" height="120" rx="18" class="box-core" />
        <text x="410" y="44" text-anchor="middle" class="kicker">{{ t.coreKicker }}</text>
        <text x="410" y="72" text-anchor="middle" class="title">{{ t.coreTitle }}</text>
        <g v-for="c in coreChips" :key="c.label">
          <rect :x="c.x" y="88" :width="c.w" height="30" rx="15" class="chip" />
          <text :x="c.x + c.w / 2" y="108" text-anchor="middle" class="chip-text mono">{{ c.label }}</text>
        </g>

        <!-- Core -> blocks bus -->
        <path d="M410 136 V154 M158 154 H662" class="arrow" />
        <line x1="158" y1="154" x2="158" y2="169" class="arrow" marker-end="url(#cd-arrowhead)" />
        <line x1="410" y1="154" x2="410" y2="169" class="arrow" marker-end="url(#cd-arrowhead)" />
        <line x1="662" y1="154" x2="662" y2="169" class="arrow" marker-end="url(#cd-arrowhead)" />

        <!-- Building blocks -->
        <g v-for="(b, i) in t.blocks" :key="b.title">
          <rect :x="cards[i].x" y="174" width="236" height="154" rx="16" class="box-card" />
          <rect :x="cards[i].x" y="174" width="236" height="6" rx="3" :fill="cards[i].accent" />
          <text :x="cards[i].titleX" y="210" class="card-title">{{ b.title }}</text>
          <text :x="cards[i].titleX" y="232" class="mono">{{ b.mono }}</text>
          <text v-for="(line, j) in b.bullets" :key="line" :x="cards[i].titleX" :y="260 + j * 22" class="bullet">{{ line }}</text>
        </g>

        <!-- Blocks -> package bus -->
        <path d="M158 328 V352 M662 328 V352 M158 352 H662 M410 328 V352" class="arrow" />
        <line x1="410" y1="352" x2="410" y2="370" class="arrow" marker-end="url(#cd-arrowhead)" />
        <g>
          <rect x="352" y="340" width="116" height="22" rx="11" class="pill" />
          <text x="410" y="355" text-anchor="middle" class="pill-text">{{ t.compose }}</text>
        </g>

        <!-- Agent Package -->
        <rect x="160" y="376" width="500" height="112" rx="18" class="box-package" />
        <text x="410" y="402" text-anchor="middle" class="kicker">{{ t.packageKicker }}</text>
        <text x="410" y="430" text-anchor="middle" class="title">{{ t.packageTitle }}</text>
        <text x="410" y="454" text-anchor="middle" class="subtitle strong">{{ t.packageSub }}</text>
        <text x="410" y="474" text-anchor="middle" class="mono">{{ t.packageMono }}</text>

        <!-- Package + UI -> plugin -->
        <line x1="410" y1="488" x2="410" y2="518" class="arrow" marker-end="url(#cd-arrowhead)" />
        <rect x="330" y="493" width="160" height="24" rx="12" class="pill pill-accent" />
        <text x="410" y="509" text-anchor="middle" class="pill-text">{{ t.plusUi }}</text>

        <!-- WorkrPi desktop plugin -->
        <rect x="160" y="528" width="500" height="108" rx="18" class="box-plugin" />
        <text x="410" y="552" text-anchor="middle" class="kicker">{{ t.pluginKicker }}</text>
        <text x="410" y="578" text-anchor="middle" class="title">{{ t.pluginTitle }}</text>
        <text x="410" y="600" text-anchor="middle" class="subtitle">{{ t.pluginSub }}</text>
        <text x="410" y="620" text-anchor="middle" class="mono">{{ t.pluginMono }}</text>

        <!-- Plugin -> agent -->
        <line x1="410" y1="636" x2="410" y2="658" class="arrow" marker-end="url(#cd-arrowhead)" />
        <rect x="330" y="638" width="160" height="24" rx="12" class="pill" />
        <text x="410" y="654" text-anchor="middle" class="pill-text">{{ t.combined }}</text>

        <!-- Complete Agent -->
        <rect x="40" y="668" width="740" height="148" rx="20" class="box-agent" />
        <text x="410" y="692" text-anchor="middle" class="kicker">{{ t.agentKicker }}</text>
        <text x="410" y="718" text-anchor="middle" class="title title-lg">{{ t.agentTitle }}</text>
        <text x="410" y="740" text-anchor="middle" class="subtitle">{{ t.agentFormula }}</text>
        <g v-for="c in t.agentChips" :key="c.label">
          <rect :x="c.x" y="756" :width="c.w" height="30" rx="15" class="chip chip-strong" />
          <text :x="c.x + c.w / 2" y="776" text-anchor="middle" class="chip-text">{{ c.label }}</text>
        </g>
      </svg>
    </div>
    <figcaption>{{ t.caption }}</figcaption>
  </figure>
</template>

<style scoped>
.composition-figure {
  margin: 28px 0;
  padding: 18px 18px 12px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 16px;
  background: var(--vp-c-bg);
}

.composition-scroll {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.composition-svg {
  display: block;
  width: 100%;
  min-width: 660px;
  height: auto;
}

.composition-figure figcaption {
  margin-top: 10px;
  color: var(--vp-c-text-2);
  font-size: 13px;
  line-height: 1.6;
  text-align: center;
}

.box-core,
.box-agent {
  fill: var(--vp-c-brand-soft);
  stroke: var(--vp-c-brand-1);
  stroke-width: 2;
}

.box-card {
  fill: var(--vp-c-bg-soft);
  stroke: var(--vp-c-divider);
  stroke-width: 1.5;
}

.box-package {
  fill: var(--vp-c-brand-soft);
  stroke: var(--vp-c-brand-1);
  stroke-width: 2;
}

.box-plugin {
  fill: var(--vp-c-bg-soft);
  stroke: var(--vp-c-brand-2, var(--vp-c-brand-1));
  stroke-width: 2;
}

.chip {
  fill: var(--vp-c-bg);
  stroke: var(--vp-c-divider);
  stroke-width: 1;
}

.chip-strong {
  fill: var(--vp-c-bg);
  stroke: var(--vp-c-brand-1);
  stroke-width: 1.2;
}

.chip-text {
  fill: var(--vp-c-text-1);
  font-size: 12.5px;
  font-weight: 600;
}

.kicker {
  fill: var(--vp-c-brand-1);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.title {
  fill: var(--vp-c-text-1);
  font-size: 20px;
  font-weight: 700;
}

.title-lg {
  font-size: 22px;
}

.card-title {
  fill: var(--vp-c-text-1);
  font-size: 16px;
  font-weight: 700;
}

.subtitle {
  fill: var(--vp-c-text-2);
  font-size: 12.5px;
}

.subtitle.strong {
  fill: var(--vp-c-text-1);
  font-size: 13.5px;
  font-weight: 600;
}

.bullet {
  fill: var(--vp-c-text-2);
  font-size: 12.5px;
}

.mono {
  fill: var(--vp-c-text-2);
  font-family: var(--vp-font-family-mono);
  font-size: 11.5px;
}

.arrow {
  fill: none;
  stroke: var(--vp-c-text-3);
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.arrow-head {
  fill: var(--vp-c-text-3);
}

.pill {
  fill: var(--vp-c-bg);
  stroke: var(--vp-c-divider);
  stroke-width: 1;
}

.pill-accent {
  stroke: var(--vp-c-brand-1);
}

.pill-text {
  fill: var(--vp-c-text-1);
  font-size: 11.5px;
  font-weight: 600;
}
</style>
