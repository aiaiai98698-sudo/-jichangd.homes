<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'

const { brands } = useSiteData()

const query = ref('')
const tierFilter = ref<'all' | 'featured' | 'directory' | 'historical'>('all')
const routeFilter = ref<string>('all')
const sortMode = ref<'commercial' | 'plans_desc' | 'name_asc'>('commercial')

const filteredBrands = computed(() => {
  const q = query.value.trim().toLowerCase()
  let list = brands.filter((b) => {
    if (tierFilter.value === 'featured' && b.rank > 15) return false
    if (tierFilter.value === 'directory' && b.rank <= 15) return false
    if (tierFilter.value === 'historical' && !b.isHistorical) return false
    if (routeFilter.value !== 'all' && !b.routes.includes(routeFilter.value)) return false
    if (q) {
      const hay = `${b.name} ${b.id} ${b.researchFocus} ${b.networkSummary} ${b.protocols.join(' ')} ${b.routes.join(' ')}`.toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })

  if (sortMode.value === 'plans_desc') {
    list = [...list].sort((a, b) => b.planCount - a.planCount || a.rank - b.rank)
  } else if (sortMode.value === 'name_asc') {
    list = [...list].sort((a, b) => a.name.localeCompare(b.name, 'zh-CN'))
  } else {
    list = [...list].sort((a, b) => a.rank - b.rank)
  }
  return list
})

function resetFilters() {
  query.value = ''
  tierFilter.value = 'all'
  routeFilter.value = 'all'
  sortMode.value = 'commercial'
}
</script>

<template>
  <div class="jd-catalog-wrap">
    <div class="jd-filter-bar jd-card">
      <div class="jd-filter-row">
        <input
          v-model="query"
          type="search"
          class="jd-input"
          placeholder="检索品牌名、协议（VLESS / Trojan）、线路（IEPL / IPLC）或特点..."
          aria-label="筛选机场品牌"
        />
        <select v-model="tierFilter" class="jd-select" aria-label="按收录层级筛选">
          <option value="all">全部 34 家品牌</option>
          <option value="featured">重点商业推荐（前 15 家）</option>
          <option value="directory">其他收录品牌（19 家）</option>
          <option value="historical">仅看含历史档案标记品牌</option>
        </select>
        <select v-model="routeFilter" class="jd-select" aria-label="按线路资料筛选">
          <option value="all">全部线路类型</option>
          <option value="IEPL">资料含 IEPL</option>
          <option value="IPLC">资料含 IPLC</option>
          <option value="BGP">资料含 BGP</option>
          <option value="中转">资料含中转</option>
        </select>
        <select v-model="sortMode" class="jd-select" aria-label="排序方式">
          <option value="commercial">默认商业展示顺序</option>
          <option value="plans_desc">按已收录套餐档数</option>
          <option value="name_asc">按品牌名称</option>
        </select>
      </div>
      <div class="jd-filter-meta">
        <span>当前显示 <strong>{{ filteredBrands.length }}</strong> / {{ brands.length }} 家品牌</span>
        <span v-if="sortMode === 'commercial'">说明：默认顺序为商业展示序，不代表客观性能或稳定性排名。</span>
        <button v-if="query || tierFilter !== 'all' || routeFilter !== 'all' || sortMode !== 'commercial'" class="jd-reset-btn" @click="resetFilters">
          重置筛选
        </button>
      </div>
    </div>

    <div v-if="filteredBrands.length === 0" class="jd-empty jd-card">
      <p>未找到匹配条件的机场品牌档案。</p>
      <button class="jd-btn jd-btn-primary" @click="resetFilters">恢复全部 34 家品牌</button>
    </div>

    <div v-else class="jd-catalog-grid">
      <article v-for="b in filteredBrands" :key="b.id" class="jd-card jd-brand-card">
        <div class="jd-bc-head">
          <span class="jd-rank-num">#{{ String(b.rank).padStart(2, '0') }}</span>
          <div class="jd-bc-badges">
            <span class="jd-badge" :class="b.rank === 1 ? 'jd-badge-accent' : b.rank <= 15 ? 'jd-badge-primary' : 'jd-badge-neutral'">
              {{ b.tierLabel }}
            </span>
            <span v-if="b.isHistorical" class="jd-badge jd-badge-warn">含历史档案</span>
          </div>
        </div>
        <h3><a :href="b.canonicalUrl">{{ b.name }}</a></h3>
        <p class="jd-bc-focus">{{ b.researchFocus }}</p>
        <p class="jd-bc-net">{{ b.networkSummary }}</p>
        <div class="jd-bc-meta-row">
          <span>收录套餐：{{ b.planCount }} 档</span>
          <span v-if="b.couponCode">优惠/邀请码：<code>{{ b.couponCode }}</code></span>
        </div>
        <div class="jd-bc-foot">
          <a :href="b.canonicalUrl" class="jd-btn jd-btn-ghost jd-sm-btn">完整档案评测</a>
          <a
            v-if="b.affiliateUrl"
            :href="b.affiliateUrl"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="jd-btn jd-btn-primary jd-sm-btn"
          >
            官网入口 ↗
          </a>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.jd-filter-bar { margin: 16px 0 20px; }
.jd-filter-row {
  display: grid;
  grid-template-columns: 1.5fr 1fr 0.9fr 1fr;
  gap: 10px;
}
.jd-input, .jd-select {
  padding: 9px 12px;
  border-radius: 9px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  color: var(--jd-text);
  font-size: 0.88rem;
}
.jd-filter-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  margin-top: 10px;
  font-size: 0.82rem;
  color: var(--jd-text-muted);
}
.jd-reset-btn {
  margin-left: auto;
  background: transparent;
  border: 1px solid var(--jd-border);
  border-radius: 6px;
  padding: 3px 10px;
  cursor: pointer;
  color: var(--jd-primary);
  font-weight: 600;
}
.jd-catalog-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}
.jd-bc-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
.jd-bc-badges { display: flex; gap: 4px; flex-wrap: wrap; }
.jd-rank-num { font-family: var(--vp-font-family-mono); font-weight: 800; color: var(--jd-primary); }
.jd-brand-card h3 { margin: 8px 0 4px; font-size: 1.12rem; }
.jd-brand-card h3 a { color: var(--jd-text); text-decoration: none; }
.jd-brand-card h3 a:hover { color: var(--jd-primary); }
.jd-bc-focus { font-size: 0.84rem; font-weight: 600; color: var(--jd-text); margin: 0 0 6px; }
.jd-bc-net { font-size: 0.8rem; color: var(--jd-text-muted); margin: 0 0 10px; line-height: 1.5; }
.jd-bc-meta-row {
  display: flex;
  justify-content: space-between;
  font-size: 0.78rem;
  color: var(--jd-text-muted);
  padding: 7px 0;
  border-top: 1px dashed var(--jd-border);
}
.jd-bc-foot { display: flex; gap: 8px; margin-top: 8px; }
.jd-sm-btn { padding: 7px 12px; font-size: 0.82rem; flex: 1; }
.jd-empty { text-align: center; padding: 36px; }
@media (max-width: 1024px) {
  .jd-filter-row { grid-template-columns: 1fr 1fr; }
  .jd-catalog-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
  .jd-filter-row, .jd-catalog-grid { grid-template-columns: 1fr; }
}
</style>
