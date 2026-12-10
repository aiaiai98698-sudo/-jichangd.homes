<script setup lang="ts">
import { computed, ref } from 'vue'
import clients from '../../../../data/clients.json'

const query = ref('')
const platform = ref('all')
const license = ref('all')
const expandedId = ref<string | null>(null)

const filteredClients = computed(() => {
  const q = query.value.trim().toLowerCase()
  return clients.filter((c) => {
    if (platform.value !== 'all') {
      const pStr = c.platformsRaw.toLowerCase()
      if (!pStr.includes(platform.value.toLowerCase())) return false
    }
    if (license.value !== 'all' && c.licenseType !== license.value) return false
    if (q) {
      const hay = `${c.name} ${c.aliases.join(' ')} ${c.platformsRaw} ${c.researchFocus} ${c.answerFirst}`.toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })
})
</script>

<template>
  <div class="jd-clients-wrap">
    <div class="jd-card jd-cl-filters">
      <div class="jd-cl-row">
        <input v-model="query" type="search" class="jd-input" placeholder="搜索客户端名（如 Clash Verge Rev、Shadowrocket、sing-box）..." aria-label="筛选客户端" />
        <select v-model="platform" class="jd-select" aria-label="按操作系统筛选">
          <option value="all">全部平台（{{ clients.length }} 款）</option>
          <option value="Windows">Windows</option>
          <option value="macOS">macOS</option>
          <option value="Android">Android</option>
          <option value="iOS">iOS / iPadOS</option>
          <option value="Linux">Linux</option>
          <option value="OpenWrt">OpenWrt 软路由</option>
        </select>
        <select v-model="license" class="jd-select" aria-label="按授权方式筛选">
          <option value="all">全部授权类型</option>
          <option value="open_source_or_free">开源 / 免费项目</option>
          <option value="commercial_or_appstore">App Store 买断或商业授权</option>
        </select>
      </div>
      <div class="jd-cl-meta">当前匹配 <strong>{{ filteredClients.length }}</strong> / {{ clients.length }} 款客户端档案（软件兼容某协议不等于能导入任意机场订阅）。</div>
    </div>

    <div class="jd-cl-grid">
      <article v-for="c in filteredClients" :id="c.id" :key="c.id" class="jd-card jd-cl-card">
        <div class="jd-cl-head">
          <span class="jd-cl-code">{{ c.code }}</span>
          <span class="jd-badge" :class="c.licenseType === 'commercial_or_appstore' ? 'jd-badge-accent' : 'jd-badge-primary'">
            {{ c.licenseType === 'commercial_or_appstore' ? '商业 / App Store 授权' : '开源 / 免费项目' }}
          </span>
        </div>
        <h3>{{ c.name }}</h3>
        <div class="jd-cl-plat">支持平台：{{ c.platformsRaw }}</div>
        <p class="jd-cl-focus"><strong>研究焦点：</strong>{{ c.researchFocus }}</p>
        <p class="jd-cl-desc">{{ c.answerFirst }}</p>
        <p v-if="c.facts" class="jd-cl-facts"><strong>核验备注：</strong>{{ c.facts }}</p>

        <div class="jd-cl-actions">
          <a
            v-if="c.officialUrl"
            :href="c.officialUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="jd-btn jd-btn-primary jd-sm-btn"
          >
            官方项目入口 ↗
          </a>
          <button
            class="jd-btn jd-btn-ghost jd-sm-btn"
            @click="expandedId = expandedId === c.id ? null : c.id"
          >
            {{ expandedId === c.id ? '收起问答与实体关系' : `查看 AEO 问答 (${c.qa.length})` }}
          </button>
        </div>

        <div v-if="expandedId === c.id" class="jd-cl-expand">
          <div class="jd-cl-geo"><strong>GEO 实体关系：</strong>{{ c.geoRelations }}</div>
          <div v-for="q in c.qa" :key="q.questionId" class="jd-cl-qa">
            <div class="jd-q">{{ q.question }}</div>
            <div class="jd-a">{{ q.answer }}</div>
          </div>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.jd-cl-filters { margin: 16px 0; }
.jd-cl-row { display: grid; grid-template-columns: 1.5fr 1fr 1fr; gap: 10px; }
.jd-input, .jd-select {
  padding: 9px 12px;
  border-radius: 9px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.86rem;
}
.jd-cl-meta { margin-top: 8px; font-size: 0.82rem; color: var(--jd-text-muted); }
.jd-cl-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.jd-cl-head { display: flex; justify-content: space-between; align-items: center; }
.jd-cl-code { font-family: var(--vp-font-family-mono); font-size: 0.8rem; font-weight: 700; color: var(--jd-primary); }
.jd-cl-card h3 { margin: 8px 0 4px; font-size: 1.12rem; }
.jd-cl-plat { font-size: 0.82rem; font-weight: 600; color: var(--jd-primary); margin-bottom: 6px; }
.jd-cl-focus, .jd-cl-desc, .jd-cl-facts { font-size: 0.84rem; color: var(--jd-text-muted); line-height: 1.55; margin: 0 0 8px; }
.jd-cl-actions { display: flex; gap: 8px; margin-top: 10px; }
.jd-sm-btn { padding: 7px 12px; font-size: 0.82rem; flex: 1; }
.jd-cl-expand {
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px dashed var(--jd-border);
  font-size: 0.82rem;
}
.jd-cl-geo { margin-bottom: 8px; color: var(--jd-text-muted); }
.jd-cl-qa { margin-bottom: 8px; background: var(--jd-bg-page); padding: 8px 10px; border-radius: 8px; }
.jd-q { font-weight: 700; color: var(--jd-text); }
.jd-a { color: var(--jd-text-muted); margin-top: 2px; }
@media (max-width: 860px) {
  .jd-cl-row, .jd-cl-grid { grid-template-columns: 1fr; }
}
</style>
