<script setup>
defineProps({
  placement: {
    type: String,
    required: true,
  },
})

const enabled = import.meta.env.VITE_ADS_ENABLED === 'true'
</script>

<template>
  <div v-if="enabled" class="ad-slot" :data-ad-placement="placement" aria-label="广告位">
    <span>广告位</span>
  </div>
</template>
