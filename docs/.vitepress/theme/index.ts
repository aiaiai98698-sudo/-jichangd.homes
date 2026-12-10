import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import { defineAsyncComponent } from 'vue'
import './custom.css'
import Layout from './Layout.vue'

import HomeWorkspace from './components/HomeWorkspace.vue'
import BrandDetailHeader from './components/BrandDetailHeader.vue'
import DisclosureBadge from './components/DisclosureBadge.vue'
import BrandFooter from './components/BrandFooter.vue'

export default {
  extends: DefaultTheme,
  Layout,
  enhanceApp({ app }) {
    app.component('HomeWorkspace', HomeWorkspace)
    app.component('BrandDetailHeader', BrandDetailHeader)
    app.component('DisclosureBadge', DisclosureBadge)
    app.component('BrandFooter', BrandFooter)

    app.component('BrandCatalog', defineAsyncComponent(() => import('./components/BrandCatalog.vue')))
    app.component('PlanDatabase', defineAsyncComponent(() => import('./components/PlanDatabase.vue')))
    app.component('ClientCatalog', defineAsyncComponent(() => import('./components/ClientCatalog.vue')))
    app.component('CompatibilityWorkbench', defineAsyncComponent(() => import('./components/CompatibilityWorkbench.vue')))
    app.component('DiagnosticsWorkbench', defineAsyncComponent(() => import('./components/DiagnosticsWorkbench.vue')))
    app.component('CompareCalculator', defineAsyncComponent(() => import('./components/CompareCalculator.vue')))
    app.component('AiToolsHub', defineAsyncComponent(() => import('./components/AiToolsHub.vue')))
    app.component('FreeResourcesHub', defineAsyncComponent(() => import('./components/FreeResourcesHub.vue')))
    app.component('EvidenceLab', defineAsyncComponent(() => import('./components/EvidenceLab.vue')))
    app.component('GlobalSearchBox', defineAsyncComponent(() => import('./components/GlobalSearchBox.vue')))
    app.component('PricingComparisonChart', defineAsyncComponent(() => import('./components/PricingComparisonChart.vue')))
    app.component('NetworkPathDiagram', defineAsyncComponent(() => import('./components/NetworkPathDiagram.vue')))
    app.component('AvailabilityMatrix', defineAsyncComponent(() => import('./components/AvailabilityMatrix.vue')))
    app.component('EvidenceCoverageChart', defineAsyncComponent(() => import('./components/EvidenceCoverageChart.vue')))
  },
} satisfies Theme
