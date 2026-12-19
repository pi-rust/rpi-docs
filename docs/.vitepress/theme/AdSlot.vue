<script setup>
import { computed } from 'vue'
import { useData } from 'vitepress'

defineProps({
  placement: {
    type: String,
    required: true,
  },
})

const { lang } = useData()
const en = computed(() => String(lang.value || '').toLowerCase().startsWith('en'))
const labels = computed(() => en.value
  ? { aria: 'Advertisement slot', text: 'Ad slot' }
  : { aria: '广告位', text: '广告位' })

const enabled = import.meta.env.VITE_ADS_ENABLED === 'true'
</script>

<template>
  <div v-if="enabled" class="ad-slot" :data-ad-placement="placement" :aria-label="labels.aria">
    <span>{{ labels.text }}</span>
  </div>
</template>
