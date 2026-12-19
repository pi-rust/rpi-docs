<script setup>
import { onMounted, onUnmounted, ref } from 'vue'

const deferredPrompt = ref(null)
const isInstalled = ref(false)
const isIos = ref(false)
const showIosTip = ref(false)

function updateInstalledState() {
  isInstalled.value = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true
}

function handleInstallPrompt(event) {
  event.preventDefault()
  deferredPrompt.value = event
}

async function installApp() {
  if (isIos.value) {
    showIosTip.value = true
    return
  }
  if (!deferredPrompt.value) return

  deferredPrompt.value.prompt()
  const choice = await deferredPrompt.value.userChoice
  if (choice.outcome === 'accepted') deferredPrompt.value = null
}

onMounted(() => {
  isIos.value = /iphone|ipad|ipod/i.test(window.navigator.userAgent) ||
    (/macintosh/i.test(window.navigator.userAgent) && window.navigator.maxTouchPoints > 1)
  updateInstalledState()
  window.addEventListener('beforeinstallprompt', handleInstallPrompt)
  window.addEventListener('appinstalled', updateInstalledState)
})

onUnmounted(() => {
  window.removeEventListener('beforeinstallprompt', handleInstallPrompt)
  window.removeEventListener('appinstalled', updateInstalledState)
})
</script>

<template>
  <button
    v-if="!isInstalled && (deferredPrompt || isIos)"
    class="pwa-install"
    type="button"
    :title="isIos ? '在浏览器菜单中选择添加到主屏幕' : '安装 rpi 文档'"
    @click="installApp"
  >
    <span aria-hidden="true">↥</span>
    <span>{{ isIos ? '添加到主屏幕' : '安装文档 App' }}</span>
  </button>
  <p v-if="showIosTip" class="pwa-install-tip">
    请点击浏览器的分享按钮，再选择“添加到主屏幕”。
  </p>
</template>
