<script setup lang="ts">
import DefaultTheme from 'vitepress/theme'
import { useData, useRouter } from 'vitepress'
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import BrandFooter from './components/BrandFooter.vue'

const { Layout } = DefaultTheme
const { page, frontmatter } = useData()
const router = useRouter()

const TOP_NAV_TARGETS: Record<string, string> = {
  机场推荐: '/recommend/',
  设备中心: '/devices/',
  客户端: '/clients/',
  品牌评测: '/brands/',
  套餐价格: '/plans/',
  连接诊断: '/diagnostics/',
  网络知识: '/network/',
  工具资源: '/toolkit/',
}

function handleTopNavClick(e: MouseEvent) {
  const target = e.target as HTMLElement | null
  if (!target) return
  if (target.closest('.text-icon')) return
  const btn = target.closest('.VPNavBarMenuGroup > .button') as HTMLElement | null
  if (!btn) return
  const label = btn.textContent?.trim() || ''
  const dest = TOP_NAV_TARGETS[label]
  if (dest) {
    e.preventDefault()
    e.stopPropagation()
    router.go(dest)
  }
}

const progress = ref(0)
const isHome = computed(() => frontmatter.value.layout === 'home' || page.value.relativePath === 'index.md')

const pageCategory = computed(() => {
  const rel = page.value.relativePath || ''
  if (rel.startsWith('brands/') || rel.startsWith('reviews/')) return '机场品牌'
  if (rel.startsWith('plans/') || rel.startsWith('offers/') || rel.startsWith('compare/')) return '套餐价格'
  if (rel.startsWith('clients/') || rel.startsWith('compatibility/')) return '客户端'
  if (rel.startsWith('devices/')) return '设备平台'
  if (rel.startsWith('ai/')) return 'AI工具'
  if (rel.startsWith('resources/')) return '免费资源'
  if (rel.startsWith('network/')) return '技术知识'
  if (rel.startsWith('diagnostics/')) return '故障诊断'
  if (rel.startsWith('lab/') || rel.startsWith('evidence/') || rel.startsWith('intel/')) return '事实证据'
  return '全站专题'
})

const breadcrumbs = computed(() => {
  if (isHome.value) return []
  const rel = page.value.relativePath.replace(/(^|\/)index\.md$/, '$1').replace(/\.md$/, '')
  const segs = rel.split('/').filter(Boolean)
  const labelMap: Record<string, string> = {
    recommend: '机场推荐',
    devices: '设备中心',
    clients: '客户端',
    brands: '品牌评测',
    plans: '套餐价格',
    diagnostics: '连接诊断',
    network: '网络知识',
    toolkit: '工具资源',
    ai: 'AI 工具库',
    resources: '免费资源',
    compare: '消费对比',
    compatibility: '兼容性查询',
    lab: '数据实验室',
    evidence: '事实证据',
    intel: '风险情报',
    offers: '机场转达',
    reviews: '评测聚合',
    search: '全站搜索',
    about: '关于机场端',
    methodology: '评测方法',
    'editorial-policy': '编辑原则',
    disclosure: '商业披露',
    privacy: '隐私政策',
    terms: '使用条款',
    contact: '联系方式',
    changelog: '更新记录',
    sitemap: '网站地图',
    windows: 'Windows',
    macos: 'macOS',
    android: 'Android',
    ios: 'iPhone / iPad',
    linux: 'Linux',
    openwrt: 'OpenWrt',
  }
  const list = [{ name: '首页', url: '/' }]
  segs.forEach((seg, idx) => {
    const url = `/${segs.slice(0, idx + 1).join('/')}/`
    const isLast = idx === segs.length - 1
    list.push({
      name: isLast ? (page.value.title || labelMap[seg] || seg) : (labelMap[seg] || seg),
      url,
    })
  })
  return list
})

function updateProgress() {
  const docHeight = document.documentElement.scrollHeight - window.innerHeight
  if (docHeight <= 0) {
    progress.value = 0
    return
  }
  progress.value = Math.min(100, Math.max(0, Math.round((window.scrollY / docHeight) * 100)))
}

onMounted(() => {
  window.addEventListener('scroll', updateProgress, { passive: true })
  document.addEventListener('click', handleTopNavClick, true)
  updateProgress()
})

onUnmounted(() => {
  window.removeEventListener('scroll', updateProgress)
  document.removeEventListener('click', handleTopNavClick, true)
})

watch(
  () => page.value.relativePath,
  () => {
    progress.value = 0
    if (typeof window !== 'undefined') setTimeout(updateProgress, 100)
  }
)
</script>

<template>
  <div class="jd-shell">
    <div v-if="!isHome" class="jd-reading-track" aria-hidden="true">
      <div class="jd-reading-bar" :style="{ width: `${progress}%` }"></div>
    </div>

    <Layout>
      <template #doc-before>
        <span class="jd-sr-only" data-pagefind-filter="category">{{ pageCategory }}</span>
        <nav v-if="!isHome && breadcrumbs.length > 1" class="jd-breadcrumb" aria-label="面包屑导航">
          <template v-for="(item, idx) in breadcrumbs" :key="item.url">
            <a v-if="idx < breadcrumbs.length - 1" :href="item.url">{{ item.name }}</a>
            <span v-else class="jd-bc-current">{{ item.name }}</span>
            <span v-if="idx < breadcrumbs.length - 1" class="jd-bc-sep">/</span>
          </template>
          <span v-if="frontmatter.updated" class="jd-doc-meta">
            核验更新：{{ frontmatter.updated }}
          </span>
        </nav>
      </template>

      <template #layout-bottom>
        <BrandFooter />
      </template>
    </Layout>
  </div>
</template>

<style scoped>
.jd-reading-track {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: transparent;
  z-index: 60;
  pointer-events: none;
}
.jd-reading-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--jd-primary), var(--jd-accent));
  transition: width 80ms linear;
}
.jd-breadcrumb {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 0.84rem;
  color: var(--jd-text-muted);
  margin-bottom: 14px;
  padding-bottom: 10px;
  border-bottom: 1px dashed var(--jd-border);
}
.jd-breadcrumb a {
  color: var(--jd-primary);
  text-decoration: none;
}
.jd-breadcrumb a:hover {
  text-decoration: underline;
}
.jd-bc-current {
  color: var(--jd-text);
  font-weight: 600;
}
.jd-bc-sep {
  opacity: 0.5;
}
.jd-doc-meta {
  margin-left: auto;
  font-size: 0.78rem;
  background: var(--jd-bg-soft);
  padding: 2px 8px;
  border-radius: 6px;
}
</style>
