<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'
import { donations } from '../donations.mjs'

const { lang } = useData()
const en = computed(() => lang.value.startsWith('en'))
const total = donations.reduce((sum, donation) => sum + donation.fen, 0)
function amount(fen) {
  const value = (fen / 100).toLocaleString('en-US', { maximumFractionDigits: 2 })
  return en.value ? `CNY ${value}` : `${value} 元`
}
</script>

<template>
  <div class="donations">
    <div class="thanks">
      <strong>{{ en ? 'Thank you for supporting rpi' : '感谢每一位支持 rpi 的朋友' }}</strong>
      <p>{{ en ? 'Your donations help us develop rpi and maintain the documentation.' : '你的捐赠支持 rpi 开发和文档维护。' }}</p>
      <a :href="`https://rpi.bigfisharc.cn/support.html?lang=${en ? 'en' : 'zh'}`" target="_blank" rel="noopener noreferrer">
        <svg aria-hidden="true" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">
          <path d="M12 21 3.8 13A5.8 5.8 0 0 1 12 4.8 5.8 5.8 0 0 1 20.2 13Z" />
        </svg>
        {{ en ? 'Support rpi' : '支持 rpi' }} <span aria-hidden="true">↗</span>
      </a>
    </div>
    <div class="records">
      <div class="row">
        <strong>{{ en ? 'Donations' : '捐赠列表' }}</strong>
        <small>{{ en ? 'Oldest first' : '按捐赠时间从早到晚' }}</small>
      </div>
      <ol :aria-label="en ? 'Donations in chronological order' : '捐赠明细，按时间先后排列'">
        <li v-for="(donation, index) in donations" :key="index">
          <div class="row">
            <span>{{ donation.name }}</span>
            <span>{{ amount(donation.fen) }}</span>
          </div>
        </li>
      </ol>
      <div class="row total">
        <span>{{ en ? 'Total' : '合计' }}</span>
        <strong>{{ amount(total) }}</strong>
      </div>
    </div>
  </div>
</template>

<style scoped>
.donations {
  display: grid;
  grid-template-columns: 2fr 3fr;
  border: 1px solid var(--vp-c-divider);
  border-radius: 16px;
  margin-top: 20px;
  overflow: hidden;
  overflow-wrap: anywhere;
}
.thanks, .records { padding: clamp(20px, 3vw, 36px); }
.thanks { background: linear-gradient(130deg, var(--vp-c-brand-soft), var(--vp-c-bg-soft)); }
.thanks strong { font-size: 20px; line-height: 1.4; }
.thanks p { margin: 8px 0 18px; color: var(--vp-c-text-2); font-size: 15px; line-height: 1.65; }
.thanks a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 9px 16px;
  background: var(--vp-c-brand-1);
  color: var(--vp-c-bg);
  border-radius: 9px;
  text-decoration: none;
  font-size: 14px;
  font-weight: 600;
}
.thanks a:hover { text-decoration: underline; }
.row { display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; justify-content: space-between; font-variant-numeric: tabular-nums; }
small, li::marker { color: var(--vp-c-text-2); font-size: 13px; }
.records ol { max-width: none; padding-left: 1.5em; margin: 10px 0; }
.records li { margin: 0; padding: 5px 0 5px 6px; }
.total { padding-top: 12px; border-top: 1px solid var(--vp-c-divider); }
.total strong { color: var(--vp-c-brand-1); font-size: 19px; }
@media (max-width: 767px) {
  .donations { grid-template-columns: minmax(0, 1fr); }
}
</style>
