<script setup>
import { computed, provide } from 'vue'
import { dataSymbol, useData } from 'vitepress'
import DefaultTheme from 'vitepress/theme'
import AdSlot from './AdSlot.vue'
import ImageViewer from './ImageViewer.vue'
import ExtensionOverview from './ExtensionOverview.vue'
import PwaInstall from './PwaInstall.vue'
import WorkrPiShowcase from './WorkrPiShowcase.vue'

const data = useData()
const { page, frontmatter, lang } = data

// For an unpaired archive or report, switch to the other locale's homepage.
provide(dataSymbol, {
  ...data,
  theme: computed(() => frontmatter.value.untranslated
    ? { ...data.theme.value, i18nRouting: false }
    : data.theme.value),
})
</script>

<template>
  <DefaultTheme.Layout>
    <template #nav-bar-content-after>
      <PwaInstall compact />
    </template>
    <template #nav-screen-content-after>
      <PwaInstall />
    </template>
    <template #doc-before>
      <div v-if="page.relativePath.startsWith('blog/posts/') || page.relativePath.startsWith('en/blog/posts/')" class="post-meta">
        <a :href="lang.startsWith('en') ? '/en/blog/' : '/blog/'">← {{ lang.startsWith('en') ? 'Blog' : '博客' }}</a>
        <time>{{ String(frontmatter.date).slice(0, 10) }}</time>
        <span v-if="frontmatter.author">{{ frontmatter.author }}</span>
        <span v-if="page.relativePath.endsWith('.draft.md')">{{ lang.startsWith('en') ? 'Draft' : '草稿' }}</span>
      </div>
    </template>
    <template #doc-after>
      <AdSlot placement="after-document" />
    </template>
    <template #aside-bottom>
      <PwaInstall />
      <AdSlot placement="sidebar-bottom" />
    </template>
    <template #home-features-before>
      <ExtensionOverview />
      <WorkrPiShowcase />
    </template>
    <template #home-hero-after>
      <AdSlot placement="home-hero-after" />
    </template>
  </DefaultTheme.Layout>
  <ImageViewer />
</template>

<style scoped>
.post-meta {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px 16px;
  margin-bottom: 18px;
  font-size: 14px;
  color: var(--vp-c-text-2);
}
.post-meta a { color: var(--vp-c-brand-1); font-weight: 600; }
.post-meta a:hover { text-decoration: underline; }
</style>
