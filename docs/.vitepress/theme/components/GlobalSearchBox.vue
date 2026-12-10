<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import clients from '../../../../data/clients.json'
import aiTools from '../../../../data/ai-tools.json'
import resources from '../../../../data/resources.json'

const { brands, evidence } = useSiteData()

type SearchHit = {
  url: string
  title: string
  excerpt: string
  category: string
}

const CATEGORIES = [
  '全部',
  '机场品牌',
  '套餐价格',
  '客户端',
  '设备平台',
  'AI工具',
  '免费资源',
  '技术知识',
  '故障诊断',
  '事实证据',
]

const query = ref('')
const activeCategory = ref('全部')
const loading = ref(false)
const pagefindReady = ref(false)
const pagefindHits = ref<SearchHit[]>([])
const history = ref<string[]>([])

const HISTORY_KEY = 'jichangd_search_history'
let pagefindApi: any = null

function loadHistory() {
  try {
    const raw = localStorage.getItem(HISTORY_KEY)
    if (raw) history.value = JSON.parse(raw).slice(0, 8)
  } catch {
    history.value = []
  }
}

function saveHistory(term: string) {
  const clean = term.trim()
  if (!clean) return
  const next = [clean, ...history.value.filter((x) => x !== clean)].slice(0, 8)
  history.value = next
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(next))
  } catch {}
}

function clearHistory() {
  history.value = []
  try {
    localStorage.removeItem(HISTORY_KEY)
  } catch {}
}

function inferCategory(url: string): string {
  if (url.startsWith('/brands/')) return '机场品牌'
  if (url.startsWith('/plans/')) return '套餐价格'
  if (url.startsWith('/clients/')) return '客户端'
  if (url.startsWith('/devices/')) return '设备平台'
  if (url.startsWith('/ai/')) return 'AI工具'
  if (url.startsWith('/resources/')) return '免费资源'
  if (url.startsWith('/network/')) return '技术知识'
  if (url.startsWith('/diagnostics/')) return '故障诊断'
  if (url.startsWith('/lab/') || url.startsWith('/evidence/')) return '事实证据'
  return '全站专题'
}

// Structured entity fallback when running in dev or supplementing Pagefind
const entityFallbackHits = computed<SearchHit[]>(() => {
  const q = query.value.trim().toLowerCase()
  if (!q) return []
  const hits: SearchHit[] = []

  for (const b of brands) {
    const hay = `${b.name} ${b.id} ${b.researchFocus} ${b.answerFirst} ${b.plans.map((p) => p.priceDisplay + p.name).join(' ')}`.toLowerCase()
    if (hay.includes(q)) {
      hits.push({
        url: b.canonicalUrl,
        title: `${b.name} — 机场品牌档案评测`,
        excerpt: `${b.researchFocus}｜${b.answerFirst.slice(0, 110)}...`,
        category: '机场品牌',
      })
    }
  }
  for (const c of clients) {
    const hay = `${c.name} ${c.platformsRaw} ${c.researchFocus} ${c.answerFirst}`.toLowerCase()
    if (hay.includes(q)) {
      hits.push({
        url: `/clients/#${c.id}`,
        title: `${c.name} — 客户端百科 (${c.platformsRaw})`,
        excerpt: c.answerFirst,
        category: '客户端',
      })
    }
  }
  for (const a of aiTools) {
    const hay = `${a.name} ${a.category} ${a.provider} ${a.answerFirst}`.toLowerCase()
    if (hay.includes(q)) {
      hits.push({
        url: `/ai/#${a.id}`,
        title: `${a.name} — AI 工具档案 (${a.category})`,
        excerpt: a.answerFirst,
        category: 'AI工具',
      })
    }
  }
  for (const r of resources) {
    const hay = `${r.name} ${r.category} ${r.provider} ${r.answerFirst}`.toLowerCase()
    if (hay.includes(q)) {
      hits.push({
        url: `/resources/#${r.id}`,
        title: `${r.name} — 免费资源档案 (${r.category})`,
        excerpt: r.answerFirst,
        category: '免费资源',
      })
    }
  }
  for (const ev of evidence) {
    const hay = `${ev.brandName} ${ev.title} ${ev.caption}`.toLowerCase()
    if (hay.includes(q)) {
      hits.push({
        url: `/lab/#${ev.id}`,
        title: ev.title,
        excerpt: ev.caption,
        category: '事实证据',
      })
    }
  }
  return hits
})

async function runSearch(term?: string) {
  if (typeof term === 'string') query.value = term
  const q = query.value.trim()
  if (!q) {
    pagefindHits.value = []
    return
  }
  saveHistory(q)

  if (!pagefindApi) {
    pagefindHits.value = []
    return
  }
  loading.value = true
  try {
    const searchOpts = activeCategory.value !== '全部' ? { filters: { category: activeCategory.value } } : {}
    const searchRes = await pagefindApi.search(q, searchOpts)
    const slice = searchRes.results.slice(0, 30)
    const loaded = await Promise.all(slice.map((r: any) => r.data()))
    pagefindHits.value = loaded.map((item: any) => ({
      url: item.url.replace(/index\.html$/, '').replace(/\.html$/, '/').replace(/(.+)\/$/, (m: string, p: string) => {
        if (['brands', 'recommend', 'devices', 'clients', 'plans', 'diagnostics', 'network', 'ai', 'resources', 'toolkit', 'compare', 'compatibility', 'lab', 'evidence', 'intel', 'offers', 'reviews', 'search'].includes(p.slice(1))) {
          return `${p}/`
        }
        return p.includes('/') && !p.endsWith('index') ? p : m
      }),
      title: item.meta?.title || item.url,
      excerpt: item.excerpt || '',
      category: item.filters?.category?.[0] || inferCategory(item.url),
    }))
  } catch {
    pagefindHits.value = []
  } finally {
    loading.value = false
  }
}

const mergedHits = computed(() => {
  const seen = new Set<string>()
  const all: SearchHit[] = []
  for (const h of [...pagefindHits.value, ...entityFallbackHits.value]) {
    if (seen.has(h.url)) continue
    seen.add(h.url)
    if (activeCategory.value === '全部' || h.category === activeCategory.value) {
      all.push(h)
    }
  }
  return all
})

const quickPresets = ['光速云', 'Roxi', '99元年付', 'Clash', 'Shadowrocket', 'Windows', 'ChatGPT', '免费SEO工具', 'IEPL', '订阅失败', '节点超时']

onMounted(async () => {
  loadHistory()
  const params = new URLSearchParams(window.location.search)
  const initialQ = params.get('q')
  try {
    const pfPath = '/pagefind/pagefind.js'
    pagefindApi = await import(/* @vite-ignore */ pfPath)
    if (pagefindApi?.init) await pagefindApi.init()
    pagefindReady.value = true
  } catch {
    pagefindReady.value = false
  }
  if (initialQ) {
    query.value = initialQ
    await runSearch(initialQ)
  }
})
</script>

<template>
  <div class="jd-search-wrap">
    <div class="jd-card jd-search-box">
      <form class="jd-search-form" @submit.prevent="runSearch()">
        <input
          v-model="query"
          type="search"
          class="jd-search-input"
          placeholder="输入关键词：光速云、Roxi、99元年付、Clash、Shadowrocket、ChatGPT、IEPL、节点超时..."
          aria-label="全站全文搜索输入框"
        />
        <button type="submit" class="jd-btn jd-btn-primary">搜索全站</button>
      </form>

      <div class="jd-preset-row">
        <span>高频检索测试词：</span>
        <button v-for="p in quickPresets" :key="p" class="jd-preset-btn" @click="runSearch(p)">{{ p }}</button>
      </div>

      <div v-if="history.length > 0" class="jd-history-row">
        <span>本地搜索历史：</span>
        <button v-for="h in history" :key="h" class="jd-hist-btn" @click="runSearch(h)">{{ h }}</button>
        <button class="jd-clear-btn" @click="clearHistory">清除历史</button>
      </div>

      <div class="jd-cat-tabs" role="tablist">
        <button
          v-for="cat in CATEGORIES"
          :key="cat"
          class="jd-cat-btn"
          :class="{ active: activeCategory === cat }"
          @click="activeCategory = cat; if (query.trim()) runSearch()"
        >
          {{ cat }}
        </button>
      </div>

      <div class="jd-engine-status">
        引擎状态：{{ pagefindReady ? 'Pagefind 静态全文索引 + 结构化实体双引擎已就绪' : '结构化实体索引模式（静态 build 后自动激活 Pagefind 全文索引）' }}
      </div>
    </div>

    <div v-if="loading && mergedHits.length === 0" class="jd-card" style="text-align: center; padding: 28px;">正在检索索引...</div>

    <div v-else-if="!loading && query.trim() && mergedHits.length === 0" class="jd-card jd-empty-search">
      <h3>未找到与「{{ query }}」匹配的结果</h3>
      <p>建议尝试更短的关键词（如品牌名、协议名称、设备系统或故障现象），或前往 <a href="/diagnostics/">连接诊断工作台</a> 与 <a href="/compatibility/">兼容性查询</a>。</p>
    </div>

    <div v-else-if="mergedHits.length > 0" class="jd-hit-list">
      <div class="jd-hit-count">共找到 <strong>{{ mergedHits.length }}</strong> 条匹配结果</div>
      <article v-for="hit in mergedHits" :key="hit.url" class="jd-card jd-hit-card">
        <div class="jd-hit-top">
          <span class="jd-badge jd-badge-primary">{{ hit.category }}</span>
          <span class="jd-hit-url">{{ hit.url }}</span>
        </div>
        <h3><a :href="hit.url">{{ hit.title }}</a></h3>
        <p class="jd-hit-excerpt" v-html="hit.excerpt"></p>
      </article>
    </div>
  </div>
</template>

<style scoped>
.jd-search-box { margin: 14px 0 20px; }
.jd-search-form { display: flex; gap: 10px; margin-bottom: 12px; }
.jd-search-input {
  flex: 1;
  padding: 11px 14px;
  border-radius: 10px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.95rem;
}
.jd-preset-row, .jd-history-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
  font-size: 0.8rem;
  color: var(--jd-text-muted);
  margin-bottom: 8px;
}
.jd-preset-btn, .jd-hist-btn {
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.78rem;
  cursor: pointer;
}
.jd-preset-btn:hover, .jd-hist-btn:hover { border-color: var(--jd-primary); color: var(--jd-primary); }
.jd-clear-btn { background: none; border: none; color: #991B1B; cursor: pointer; font-weight: 600; font-size: 0.78rem; }
.jd-cat-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.jd-cat-btn {
  padding: 5px 11px;
  border-radius: 8px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}
.jd-cat-btn.active { background: var(--jd-primary); color: #FFFFFF; border-color: var(--jd-primary); }
.jd-engine-status { margin-top: 10px; font-size: 0.76rem; color: var(--jd-text-muted); }
.jd-hit-count { font-size: 0.88rem; margin-bottom: 10px; color: var(--jd-text-muted); }
.jd-hit-list { display: flex; flex-direction: column; gap: 12px; }
.jd-hit-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.jd-hit-url { font-family: var(--vp-font-family-mono); font-size: 0.76rem; color: var(--jd-text-muted); }
.jd-hit-card h3 { margin: 6px 0 4px; font-size: 1.06rem; }
.jd-hit-card h3 a { color: var(--jd-primary); text-decoration: none; }
.jd-hit-excerpt { margin: 0; font-size: 0.85rem; color: var(--jd-text-muted); line-height: 1.55; }
.jd-empty-search { text-align: center; padding: 30px; }
@media (max-width: 600px) {
  .jd-search-form { flex-direction: column; }
}
</style>
