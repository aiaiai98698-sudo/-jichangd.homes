<script setup lang="ts">
import { computed, ref } from 'vue'
import resources from '../../../../data/resources.json'

const query = ref('')
const category = ref('all')
const expandedId = ref<string | null>(null)

const categories = computed(() => Array.from(new Set(resources.map((r) => r.category))))

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()
  return resources.filter((r) => {
    if (category.value !== 'all' && r.category !== category.value) return false
    if (q) {
      const hay = `${r.name} ${r.category} ${r.provider} ${r.freeType} ${r.answerFirst} ${r.limits}`.toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })
})
</script>

<template>
  <div class="jd-res-hub">
    <div class="jd-card jd-hub-controls">
      <div class="jd-hub-row">
        <input v-model="query" type="search" class="jd-input" placeholder="检索免费资源（如 Cloudflare Speed Test、FAST.com、SEO、VitePress、7-Zip）..." aria-label="检索免费资源" />
        <select v-model="category" class="jd-select" aria-label="按免费资源分类筛选">
          <option value="all">全部 8 大分类（{{ resources.length }} 项）</option>
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
      </div>
      <p class="jd-hub-hint">
        当前显示 <strong>{{ filtered.length }}</strong> / {{ resources.length }} 项合规免费资源。本站严格区分开源软件、免费基础计划、免费公共服务与免费额度，绝不提供盗版、破解或共享账号。
      </p>
    </div>

    <div class="jd-hub-grid">
      <article v-for="r in filtered" :id="r.id" :key="r.id" class="jd-card jd-hub-card">
        <div class="jd-hc-top">
          <span class="jd-hc-code">{{ r.code }}</span>
          <span class="jd-badge jd-badge-accent">{{ r.freeType }}</span>
        </div>
        <h3>{{ r.name }}</h3>
        <div class="jd-hc-prov">{{ r.category }} ｜ 提供方：{{ r.provider }} ｜ 平台：{{ r.platform }}</div>
        <p class="jd-hc-desc">{{ r.answerFirst }}</p>
        <p class="jd-hc-limits"><strong>限制与授权：</strong>{{ r.limits }}</p>
        <div class="jd-hc-actions">
          <a v-if="r.officialUrl" :href="r.officialUrl" target="_blank" rel="noopener noreferrer" class="jd-btn jd-btn-primary jd-sm-btn">
            官方入口 ↗
          </a>
          <button class="jd-btn jd-btn-ghost jd-sm-btn" @click="expandedId = expandedId === r.id ? null : r.id">
            {{ expandedId === r.id ? '收起问答' : `查看 AEO 问答 (${r.qa.length})` }}
          </button>
        </div>
        <div v-if="expandedId === r.id" class="jd-hc-expand">
          <div v-for="q in r.qa" :key="q.questionId" class="jd-hc-qa">
            <div class="jd-q">{{ q.question }}</div>
            <div class="jd-a">{{ q.answer }}</div>
          </div>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.jd-hub-controls { margin: 16px 0; }
.jd-hub-row { display: grid; grid-template-columns: 1.5fr 1fr; gap: 10px; }
.jd-input, .jd-select { padding: 9px 12px; border-radius: 9px; border: 1px solid var(--jd-border); background: var(--jd-bg-page); font-size: 0.86rem; }
.jd-hub-hint { margin: 8px 0 0; font-size: 0.82rem; color: var(--jd-text-muted); }
.jd-hub-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.jd-hc-top { display: flex; justify-content: space-between; align-items: center; }
.jd-hc-code { font-family: var(--vp-font-family-mono); font-size: 0.8rem; font-weight: 700; color: var(--jd-primary); }
.jd-hub-card h3 { margin: 8px 0 4px; font-size: 1.12rem; }
.jd-hc-prov { font-size: 0.78rem; color: var(--jd-text-muted); margin-bottom: 6px; }
.jd-hc-desc, .jd-hc-limits { font-size: 0.84rem; line-height: 1.55; margin: 0 0 8px; }
.jd-hc-limits { color: var(--jd-text-muted); }
.jd-hc-actions { display: flex; gap: 8px; margin-top: 8px; }
.jd-sm-btn { padding: 7px 12px; font-size: 0.82rem; flex: 1; }
.jd-hc-expand { margin-top: 10px; padding-top: 10px; border-top: 1px dashed var(--jd-border); font-size: 0.82rem; }
.jd-hc-qa { margin-bottom: 7px; background: var(--jd-bg-page); padding: 8px 10px; border-radius: 8px; }
.jd-q { font-weight: 700; }
.jd-a { color: var(--jd-text-muted); margin-top: 2px; }
@media (max-width: 840px) {
  .jd-hub-row, .jd-hub-grid { grid-template-columns: 1fr; }
}
</style>
