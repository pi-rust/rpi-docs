<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'

const { lang } = useData()
const zh = computed(() => !String(lang.value || '').toLowerCase().startsWith('en'))

const coreChips = ['rpi-ai', 'rpi-agent', 'rpi-tools', 'rpi-harness', 'rpi-plugin-sdk']

const t = computed(() => zh.value
  ? {
      aria: '库优先组合关系图：技能、扩展与提示词组合成 Agent Package；Package 加桌面 UI 成为 WorkrPi 桌面插件；所有组件在核心库之上组合为完整 Agent。',
      steps: [
        {
          comps: [
            { title: '技能 Skills', sub: '方法论 · SKILL.md' },
            { title: '扩展 Extensions', sub: '工具 / Provider / 服务' },
            { title: '提示词 Prompts', sub: '常驻指令 / 命令模板' },
          ],
          result: { title: 'Agent Package', sub: '可分发内核 · ZIP + rpi-package.json' },
          next: '可分发内核',
        },
        {
          comps: [
            { title: 'Agent Package', sub: '技能 + 扩展 + 提示词' },
            { title: '桌面 UI', sub: '面板 / 入口 / 命令模板 / 权限' },
          ],
          result: { title: 'WorkrPi 桌面插件', sub: '产品化形态 · TAR + plugin.json' },
          next: '所有加在一起',
        },
        {
          comps: [
            { title: '核心运行时 + 模型 + 会话 + 工具', sub: 'Agent 引擎与执行' },
            { title: 'Package · 插件 · UI', sub: '以及技能 / 扩展 / 提示词' },
          ],
          result: { title: '完整 Agent', sub: '终端 / 桌面与移动 / Web / IDE / 服务' },
        },
      ],
      coreLabel: '核心库 · Library-first',
      coreNote: '可嵌入 · 多宿主共用 · 可离线测试',
      caption: '图：库优先的组合关系——技能 + 扩展 + 提示词组成 Agent Package；Package + 桌面 UI 成为插件；所有组件在核心库之上组合为完整 Agent。',
    }
  : {
      aria: 'Library-first composition diagram: skills, extensions, and prompts form an Agent Package; Package plus desktop UI becomes a WorkrPi desktop plugin; all components compose on top of the core libraries into a complete Agent.',
      steps: [
        {
          comps: [
            { title: 'Skills', sub: 'SKILL.md + scripts' },
            { title: 'Extensions', sub: 'Tools · Providers' },
            { title: 'Prompts', sub: 'Instructions · commands' },
          ],
          result: { title: 'Agent Package', sub: 'Distributable core · ZIP' },
          next: 'Distributable core',
        },
        {
          comps: [
            { title: 'Agent Package', sub: 'Skills + Extensions + Prompts' },
            { title: 'Desktop UI', sub: 'Panels / entries / commands / permissions' },
          ],
          result: { title: 'WorkrPi Desktop Plugin', sub: 'Productized form · TAR + plugin.json' },
          next: 'Everything combined',
        },
        {
          comps: [
            { title: 'Core runtime + Model + Sessions + Tools', sub: 'Agent engine and execution' },
            { title: 'Package · Plugin · UI', sub: 'Plus skills / extensions / prompts' },
          ],
          result: { title: 'Complete Agent', sub: 'Terminal / Desktop & mobile / Web / IDE / Services' },
        },
      ],
      coreLabel: 'Core libraries · Library-first',
      coreNote: 'Embeddable · Shared by hosts · Offline testable',
      caption: 'Diagram: library-first composition — skills + extensions + prompts form an Agent Package; Package + desktop UI makes a plugin; everything composes on top of the core libraries into a complete Agent.',
    })
</script>

<template>
  <figure class="composition-figure">
    <div class="cd-stack" role="img" :aria-label="t.aria">
      <template v-for="(step, i) in t.steps" :key="i">
        <div class="cd-equation">
          <template v-for="(c, j) in step.comps" :key="c.title">
            <span v-if="j > 0" class="cd-op" aria-hidden="true">+</span>
            <div class="cd-block">
              <strong>{{ c.title }}</strong>
              <small>{{ c.sub }}</small>
            </div>
          </template>
          <span class="cd-op cd-arrow" aria-hidden="true">→</span>
          <div class="cd-result">
            <strong>{{ step.result.title }}</strong>
            <small>{{ step.result.sub }}</small>
          </div>
        </div>
        <div v-if="step.next" class="cd-link">
          <span aria-hidden="true">↓</span>
          {{ step.next }}
        </div>
      </template>
      <div class="cd-core">
        <div class="cd-core-head">
          <strong>{{ t.coreLabel }}</strong>
          <span>{{ t.coreNote }}</span>
        </div>
        <div class="cd-core-chips">
          <code v-for="c in coreChips" :key="c">{{ c }}</code>
        </div>
      </div>
    </div>
    <figcaption>{{ t.caption }}</figcaption>
  </figure>
</template>

<style scoped>
.composition-figure {
  max-width: 820px;
  margin: 20px auto 24px;
  padding: 14px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 14px;
  background: var(--vp-c-bg);
}

.cd-stack {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.cd-equation {
  display: flex;
  flex-wrap: wrap;
  align-items: stretch;
  justify-content: center;
  gap: 5px 6px;
}

.cd-block,
.cd-result {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
  padding: 6px 10px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 9px;
  background: var(--vp-c-bg-soft);
  text-align: left;
}

.cd-result {
  border-color: var(--vp-c-brand-1);
  background: var(--vp-c-brand-soft);
}

.cd-block strong,
.cd-result strong {
  color: var(--vp-c-text-1);
  font-size: 12.5px;
  font-weight: 600;
  line-height: 1.35;
}

.cd-block small,
.cd-result small {
  color: var(--vp-c-text-2);
  font-size: 10.5px;
  line-height: 1.35;
}

.cd-op {
  display: flex;
  align-items: center;
  padding: 0 1px;
  color: var(--vp-c-text-3);
  font-size: 13px;
  font-weight: 600;
}

.cd-arrow {
  color: var(--vp-c-brand-1);
  font-size: 15px;
}

.cd-link {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  margin: 1px 0;
  color: var(--vp-c-text-3);
  font-size: 10.5px;
  line-height: 1.25;
}

.cd-link span {
  color: var(--vp-c-brand-1);
  font-size: 11px;
}

.cd-core {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 5px 10px;
  margin-top: 4px;
  padding: 8px 10px;
  border: 1px solid var(--vp-c-brand-1);
  border-radius: 10px;
  background: var(--vp-c-brand-soft);
}

.cd-core-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: center;
  gap: 3px 7px;
}

.cd-core-head strong {
  color: var(--vp-c-text-1);
  font-size: 12px;
  font-weight: 700;
}

.cd-core-head span {
  color: var(--vp-c-text-2);
  font-size: 10.5px;
}

.cd-core-chips {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px;
}

.cd-core-chips code {
  padding: 2px 7px;
  border: 1px solid var(--vp-c-divider);
  border-radius: 999px;
  background: var(--vp-c-bg);
  color: var(--vp-c-text-1);
  font-size: 10.5px;
  line-height: 1.4;
}

.composition-figure figcaption {
  margin-top: 8px;
  color: var(--vp-c-text-2);
  font-size: 12px;
  line-height: 1.55;
  text-align: center;
}

@media (max-width: 560px) {
  .composition-figure {
    padding: 11px 9px;
  }

  .cd-block,
  .cd-result {
    flex: 1 1 auto;
  }

  .cd-op {
    display: none;
  }

  .cd-arrow {
    display: flex;
    width: 100%;
    justify-content: center;
  }
}
</style>
