<script setup>
import DefaultTheme from 'vitepress/theme'
import AdSlot from './AdSlot.vue'
import PwaInstall from './PwaInstall.vue'
</script>

<template>
  <DefaultTheme.Layout>
    <template #nav-bar-content-after>
      <PwaInstall compact />
    </template>
    <template #nav-screen-content-after>
      <PwaInstall />
    </template>
    <template #doc-after>
      <AdSlot placement="after-document" />
    </template>
    <template #aside-bottom>
      <PwaInstall />
      <AdSlot placement="sidebar-bottom" />
    </template>
    <template #home-hero-after>
      <AdSlot placement="home-hero-after" />
    </template>
  </DefaultTheme.Layout>
</template>
