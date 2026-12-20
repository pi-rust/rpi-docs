import DefaultTheme from 'vitepress/theme'
import CompositionDiagram from './CompositionDiagram.vue'
import Layout from './Layout.vue'
import './style.css'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component('CompositionDiagram', CompositionDiagram)
    if (typeof window !== 'undefined' && 'serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js', { scope: '/' })
      }, { once: true })
    }
  },
}
