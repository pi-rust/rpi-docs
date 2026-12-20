<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'
import packageArt from './art/package.svg'
import desktopArt from './art/desktop.svg'
import agentArt from './art/agent.svg'

const { lang } = useData()
const zh = computed(() => !lang.value.startsWith('en'))
const libraries = ['rpi-ai', 'rpi-agent', 'rpi-tools', 'rpi-harness', 'rpi-plugin-sdk']
const steps = computed(() => [
  {
    art: packageArt,
    name: 'Agent Package',
    inputs: zh.value ? '技能 + 扩展 + 提示词' : 'Skills + extensions + prompts',
    detail: 'ZIP · rpi-package.json',
  },
  {
    art: desktopArt,
    name: zh.value ? 'WorkrPi 桌面插件' : 'WorkrPi Desktop Plugin',
    inputs: zh.value ? 'Agent Package + 桌面 UI' : 'Agent Package + desktop UI',
    detail: 'TAR · plugin.json',
  },
  {
    art: agentArt,
    name: zh.value ? '完整 Agent' : 'Complete Agent',
    inputs: zh.value ? '以上组件 + 核心运行时' : 'All components + core runtime',
    detail: zh.value ? '模型 · 会话 · 工具' : 'Models · sessions · tools',
  },
])
</script>

<template>
  <figure class="composition-figure">
    <div class="pipeline">
      <div v-for="(step, i) in steps" :key="step.art" class="stage">
        <img :src="step.art" width="200" height="156" alt="">
        <svg v-if="i < steps.length - 1" class="connector" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">
          <line x1="4" y1="9" x2="98%" y2="9" stroke-dasharray="2 6" />
          <circle cx="4" cy="9" r="2.5" fill="currentColor" />
          <path class="tip" d="m-10 3 7 6-7 6" stroke-linejoin="round" />
        </svg>
        <div class="description">
          <strong><span>0{{ i + 1 }}</span>{{ step.name }}</strong>
          <div>{{ step.inputs }}</div>
          <small>{{ step.detail }}</small>
        </div>
      </div>
    </div>
    <figcaption>
      <div class="foundation">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">
          <path d="m2 7 10-5 10 5-10 5z" fill="currentColor" fill-opacity=".14" />
          <path d="m2 12 10 5 10-5M2 17l10 5 10-5" />
        </svg>
        <div>
          <strong>{{ zh ? '共享核心库 · Library-first' : 'Shared core libraries · Library-first' }}</strong>
          <small>{{ zh ? '可嵌入多个宿主，支持离线测试' : 'Embed in multiple hosts and test offline' }}</small>
        </div>
      </div>
      <div class="libraries">
        <code v-for="lib in libraries" :key="lib">{{ lib }}</code>
      </div>
    </figcaption>
  </figure>
</template>

<style scoped>
.composition-figure {
  container-type: inline-size;
  margin: 24px auto 28px;
  border-radius: 18px;
  border: 1px solid var(--vp-c-divider);
  background: var(--vp-c-bg);
  overflow: hidden;
  font-size: 14px;
  line-height: 1.5;
  color: var(--vp-c-text-1);
}
.pipeline {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  padding: 26px 2% 32px;
  text-align: center;
}
.stage {
  --accent: var(--vp-c-brand-1);
  --art-size: clamp(134px, 17cqw, 190px);
  position: relative;
}
.stage:nth-child(2) { --accent: #604bc6; }
.stage:nth-child(3) { --accent: #2167bd; }
.dark .stage:nth-child(2) { --accent: #b5a9ff; }
.dark .stage:nth-child(3) { --accent: #86c4ff; }
.stage img {
  width: var(--art-size);
  height: auto;
  margin: 0 auto 16px;
  background: radial-gradient(ellipse, color-mix(in srgb, var(--accent) 10%, transparent), transparent 70%);
}
.connector {
  position: absolute;
  top: calc(var(--art-size) * .39 - 9px);
  left: calc(50% + var(--art-size) / 2);
  width: calc(100% - var(--art-size));
  height: 18px;
  color: color-mix(in srgb, var(--vp-c-text-2) 64%, transparent);
}
.tip { transform: translateX(100%); }
.composition-figure strong {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 9px;
  font-size: clamp(17px, 1.8cqw, 21px);
  line-height: 1.35;
  font-weight: 700;
  letter-spacing: -.02em;
  margin-bottom: 8px;
}
.description span {
  background: color-mix(in srgb, var(--accent) 10%, transparent);
  color: var(--accent);
  border-radius: 7px;
  padding: 4px 6px;
  font: 650 12px/1.2 var(--vp-font-family-mono);
  letter-spacing: 0;
}
.composition-figure small {
  display: block;
  color: var(--vp-c-text-2);
  font-size: 13px;
  margin-top: 4px;
}
.stage:not(:last-child) small { font-family: var(--vp-font-family-mono); }
figcaption, .foundation, .libraries {
  display: flex;
  align-items: center;
  gap: 12px;
}
figcaption {
  padding: 19px 4%;
  justify-content: space-between;
  border-top: 1px solid var(--vp-c-divider);
  background: linear-gradient(110deg, var(--vp-c-brand-soft), var(--vp-c-bg-soft));
}
.foundation svg { color: var(--vp-c-brand-1); }
.foundation strong { justify-content: flex-start; font-size: 16px; margin: 0; }
.foundation small { margin-top: 2px; }
.libraries { flex-wrap: wrap; gap: 6px; justify-content: center; }
.libraries code {
  color: var(--vp-c-text-1);
  background: var(--vp-c-bg);
  padding: 4px 8px;
  font-size: 12px;
}
@container (max-width: 925px) {
  figcaption { flex-direction: column; }
  .foundation strong { justify-content: center; }
  .foundation svg { display: none; }
}
@container (min-width: 660px) and (max-width: 799px) {
  .stage { --art-size: 124px; font-size: 13px; }
  .description strong { font-size: 15px; gap: 5px; }
}
@container (max-width: 659px) {
  .pipeline { grid-template-columns: 1fr; padding: 12px 5%; text-align: left; }
  .stage {
    display: flex;
    align-items: center;
    gap: 4cqw;
    padding: 18px 0;
    --art-size: clamp(72px, 25cqw, 138px);
  }
  .stage img { margin: 0; }
  .stage:not(:last-child) { border-bottom: 1px solid var(--vp-c-divider); }
  .connector { display: none; }
  .description strong { justify-content: flex-start; gap: 6px; margin-bottom: 5px; }
  .description { font-size: 13px; }
  .description small { font-size: 12px; }
}
@container (max-width: 420px) {
  .description strong { font-size: 15px; }
  .description span { padding: 3px 4px; font-size: 11px; }
  .libraries { max-width: 254px; }
  .libraries code { font-size: 11px; padding: 3px 5px; }
}
</style>
