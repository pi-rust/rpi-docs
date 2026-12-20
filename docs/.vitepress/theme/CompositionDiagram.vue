<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'

const { lang } = useData()
const zh = computed(() => !String(lang.value || '').toLowerCase().startsWith('en'))

const coreChips = ['rpi-ai', 'rpi-agent', 'rpi-tools', 'rpi-harness', 'rpi-plugin-sdk']

const t = computed(() => zh.value
  ? {
      aria: '库优先组合流程图：技能、扩展与提示词组合成 Agent Package；Agent Package 加入桌面 UI 成为 WorkrPi 桌面插件；核心运行时、模型、会话、工具与 Package、插件、UI 全部组合为完整 Agent。所有形态共用底部的核心库。',
      steps: [
        {
          num: '01',
          title: '积木组合',
          items: [
            { title: '技能', en: 'Skills', sub: 'SKILL.md · 方法论与参考资料' },
            { title: '扩展', en: 'Extensions', sub: '工具 · Provider · 命令 · 服务' },
            { title: '提示词', en: 'Prompts', sub: '常驻指令 · 命令模板' },
          ],
          result: { tag: '可分发内核', title: 'Agent Package', sub: 'ZIP + rpi-package.json' },
        },
        {
          num: '02',
          title: '加入桌面 UI',
          items: [
            { title: 'Agent Package', sub: '技能 + 扩展 + 提示词' },
            { title: '桌面 UI', en: 'Desktop UI', sub: '面板 · 入口 · 命令模板 · 权限' },
          ],
          result: { tag: '桌面产品化', title: 'WorkrPi 桌面插件', sub: 'TAR + plugin.json' },
        },
        {
          num: '03',
          title: '全部加在一起',
          items: [
            { title: '核心运行时 + 模型 + 会话 + 工具', sub: 'Agent 执行引擎' },
            { title: 'Package · 插件 · UI', sub: '以及技能 · 扩展 · 提示词' },
          ],
          result: { tag: '最终交付形态', title: '完整 Agent', sub: '终端 · 桌面/移动 · Web · IDE · 服务' },
        },
      ],
      coreLabel: '底座 · 核心库（Library-first）',
      coreNote: '可嵌入 · 多宿主共用 · 可离线测试',
      caption: '图：依次把技能 + 扩展 + 提示词组合为 Agent Package，加上桌面 UI 成为 WorkrPi 桌面插件，再与其他运行组件一起组合成完整 Agent；所有形态共用底层核心库。',
    }
  : {
      aria: 'Library-first composition flow: Skills, Extensions, and Prompts combine into an Agent Package; Agent Package plus Desktop UI becomes a WorkrPi Desktop Plugin; the core runtime, model, sessions, tools, Package, plugin, and UI combine into a Complete Agent. All forms share the core libraries at the bottom.',
      steps: [
        {
          num: '01',
          title: 'Combine blocks',
          items: [
            { title: 'Skills', sub: 'SKILL.md · methodology & references' },
            { title: 'Extensions', sub: 'Tools · Providers · commands · services' },
            { title: 'Prompts', sub: 'Persistent instructions · command templates' },
          ],
          result: { tag: 'DISTRIBUTABLE CORE', title: 'Agent Package', sub: 'ZIP + rpi-package.json' },
        },
        {
          num: '02',
          title: 'Add desktop UI',
          items: [
            { title: 'Agent Package', sub: 'Skills + Extensions + Prompts' },
            { title: 'Desktop UI', sub: 'Panels · entries · command templates · permissions' },
          ],
          result: { tag: 'DESKTOP PRODUCT', title: 'WorkrPi Desktop Plugin', sub: 'TAR + plugin.json' },
        },
        {
          num: '03',
          title: 'Everything combined',
          items: [
            { title: 'Core runtime + Model + Sessions + Tools', sub: 'Agent execution engine' },
            { title: 'Package · Plugin · UI', sub: 'Plus skills · extensions · prompts' },
          ],
          result: { tag: 'DELIVERED FORM', title: 'Complete Agent', sub: 'Terminal · Desktop/mobile · Web · IDE · Services' },
        },
      ],
      coreLabel: 'Foundation · Core libraries (Library-first)',
      coreNote: 'Embeddable · Shared by hosts · Offline testable',
      caption: 'Diagram: compose Skills + Extensions + Prompts into an Agent Package, add Desktop UI to make a WorkrPi Desktop Plugin, then combine with runtime components into a Complete Agent. Every form shares the same core libraries.',
    })
</script>

<template>
  <figure class="composition-figure">
    <div class="cd-board" role="img" :aria-label="t.aria">
      <div class="cd-pipeline">
        <template v-for="(step, i) in t.steps" :key="step.num">
          <section class="cd-stage">
            <div class="cd-stage-head">
              <span class="cd-num">{{ step.num }}</span>
              <span>{{ step.title }}</span>
            </div>
            <div class="cd-inputs">
              <div v-for="item in step.items" :key="item.title" class="cd-item">
                <strong>
                  {{ item.title }}<span v-if="item.en" class="cd-en">{{ item.en }}</span>
                </strong>
                <small>{{ item.sub }}</small>
              </div>
            </div>
            <div class="cd-down" aria-hidden="true">↓</div>
            <div class="cd-result">
              <span class="cd-tag">{{ step.result.tag }}</span>
              <strong>{{ step.result.title }}</strong>
              <small>{{ step.result.sub }}</small>
            </div>
          </section>
          <div v-if="i < t.steps.length - 1" class="cd-arrow" aria-hidden="true">→</div>
        </template>
      </div>

      <div class="cd-foundation">
        <div class="cd-foundation-head">
          <strong>{{ t.coreLabel }}</strong>
          <span>{{ t.coreNote }}</span>
        </div>
        <div class="cd-core-chips">
          <code v-for="chip in coreChips" :key="chip">{{ chip }}</code>
        </div>
      </div>
    </div>
    <figcaption>{{ t.caption }}</figcaption>
  </figure>
</template>

<style scoped>
.composition-figure {
  max-width: 940px;
  margin: 22px auto 26px;
  padding: 16px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 16px;
  background: var(--vp-c-bg);
}

.cd-board {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.cd-pipeline {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr) auto minmax(0, 1fr);
  align-items: stretch;
  gap: 6px;
}

.cd-stage {
  display: flex;
  flex-direction: column;
  padding: 10px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
}

.cd-stage-head {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-bottom: 8px;
  color: var(--vp-c-text-1);
  font-size: 13.5px;
  font-weight: 700;
  line-height: 1.3;
}

.cd-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 24px;
  height: 20px;
  padding: 0 5px;
  border-radius: 6px;
  background: var(--vp-c-brand-soft);
  color: var(--vp-c-brand-1);
  font-size: 11.5px;
  font-weight: 800;
  letter-spacing: 0.02em;
}

.cd-inputs {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.cd-item {
  padding: 7px 9px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 9px;
  background: var(--vp-c-bg);
}

.cd-item strong {
  display: block;
  color: var(--vp-c-text-1);
  font-size: 13.5px;
  font-weight: 650;
  line-height: 1.35;
}

.cd-en {
  margin-left: 4px;
  color: var(--vp-c-text-2);
  font-size: 11.5px;
  font-weight: 500;
}

.cd-item small {
  display: block;
  margin-top: 2px;
  color: var(--vp-c-text-2);
  font-size: 11.5px;
  line-height: 1.4;
}

.cd-down {
  display: flex;
  flex: 1;
  align-items: center;
  justify-content: center;
  min-height: 22px;
  color: var(--vp-c-brand-1);
  font-size: 18px;
  font-weight: 700;
}

.cd-result {
  padding: 8px 10px;
  border: 1.5px solid var(--vp-c-brand-1);
  border-radius: 10px;
  background: var(--vp-c-brand-soft);
  text-align: center;
}

.cd-tag {
  display: block;
  color: var(--vp-c-brand-1);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.04em;
  line-height: 1.3;
}

.cd-result strong {
  display: block;
  margin-top: 2px;
  color: var(--vp-c-text-1);
  font-size: 17px;
  font-weight: 800;
  line-height: 1.35;
}

.cd-result small {
  display: block;
  margin-top: 2px;
  color: var(--vp-c-text-2);
  font-size: 11.5px;
  line-height: 1.35;
}

.cd-arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  color: var(--vp-c-brand-1);
  font-size: 25px;
  font-weight: 700;
}

.cd-foundation {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 6px 12px;
  padding: 9px 12px;
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 12px;
  background: var(--vp-c-bg-soft);
}

.cd-foundation-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: center;
  gap: 4px 8px;
}

.cd-foundation-head strong {
  color: var(--vp-c-text-1);
  font-size: 13.5px;
  font-weight: 700;
}

.cd-foundation-head span {
  color: var(--vp-c-text-2);
  font-size: 11.5px;
}

.cd-core-chips {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 5px;
}

.cd-core-chips code {
  padding: 3px 8px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 999px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 11.5px;
  line-height: 1.3;
}

.composition-figure figcaption {
  margin-top: 10px;
  color: var(--vp-c-text-2);
  font-size: 12.5px;
  line-height: 1.55;
  text-align: center;
}

@media (max-width: 860px) {
  .composition-figure {
    margin: 18px auto 22px;
    padding: 12px;
  }

  .cd-pipeline {
    grid-template-columns: minmax(0, 1fr);
    gap: 0;
  }

  .cd-arrow {
    width: auto;
    height: 28px;
    transform: rotate(90deg);
  }
}
</style>
