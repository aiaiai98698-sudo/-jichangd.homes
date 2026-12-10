<script setup lang="ts">
import { computed, ref } from 'vue'
import aiTools from '../../../../data/ai-tools.json'

const query = ref('')
const category = ref('all')
const expandedId = ref<string | null>(null)

const categories = computed(() => Array.from(new Set(aiTools.map((a) => a.category))))

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase()
  return aiTools.filter((t) => {
    if (category.value !== 'all' && t.category !== category.value) return false
    if (q) {
      const hay = `${t.name} ${t.category} ${t.provider} ${t.answerFirst} ${t.limits}`.toLowerCase()
      if (!hay.includes(q)) return false
    }
    return true
  })
})
</script>

<template>
  <div class="jd-ai-hub">
    <div class="jd-card jd-hub-controls">
      <div class="jd-hub-row">
        <input v-model="query" type="search" class="jd-input" placeholder="检索 AI 工具名（如 ChatGPT、Claude、Gemini、Cursor、Ollama）..." aria-label="检索 AI 工具" />
        <select v-model="category" class="jd-select" aria-label="按 AI 工具分类筛选">
          <option value="all">全部 8 大分类（{{ aiTools.length }} 款）</option>
          <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
        </select>
      </div>
      <p class="jd-hub-hint">
        当前显示 <strong>{{ filtered.length }}</strong> / {{ aiTools.length }} 款 AI 工具。注意：软件/模型与网络条件分别管理，订阅会员不等于 API 额度，使用机场也不承诺绕过平台地区、账号或风控限制。
      </p>
    </div>

    <div class="jd-hub-grid">
      <article v-for="t in filtered" :id="t.id" :key="t.id" class="jd-card jd-hub-card">
        <div class="jd-hc-top">
          <span class="jd-hc-code">{{ t.code }}</span>
          <span class="jd-badge jd-badge-primary">{{ t.category }}</span>
        </div>
        <h3>{{ t.name }}</h3>
        <div class="jd-hc-prov">提供方：{{ t.provider }} ｜ 状态：{{ t.status }}</div>
        <p class="jd-hc-desc">{{ t.answerFirst }}</p>
        <p class="jd-hc-limits"><strong>使用边界：</strong>{{ t.limits }}</p>
        <div class="jd-hc-actions">
          <a v-if="t.officialUrl" :href="t.officialUrl" target="_blank" rel="noopener noreferrer" class="jd-btn jd-btn-primary jd-sm-btn">
            官方入口 ↗
          </a>
          <button class="jd-btn jd-btn-ghost jd-sm-btn" @click="expandedId = expandedId === t.id ? null : t.id">
            {{ expandedId === t.id ? '收起问答' : `查看 AEO 问答 (${t.qa.length})` }}
          </button>
        </div>
        <div v-if="expandedId === t.id" class="jd-hc-expand">
          <div class="jd-hc-task"><strong>典型核研任务：</strong>{{ t.mainTask }}</div>
          <div v-for="q in t.qa" :key="q.questionId" class="jd-hc-qa">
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
.jd-hc-desc, .jd-hc-limits { font-size: 0.84rem; line-height: 1.55; margin: 0 0 8px; color: var(--jd-text); }
.jd-hc-limits { color: var(--jd-text-muted); }
.jd-hc-actions { display: flex; gap: 8px; margin-top: 8px; }
.jd-sm-btn { padding: 7px 12px; font-size: 0.82rem; flex: 1; }
.jd-hc-expand { margin-top: 10px; padding-top: 10px; border-top: 1px dashed var(--jd-border); font-size: 0.82rem; }
.jd-hc-task { margin-bottom: 8px; color: var(--jd-text-muted); }
.jd-hc-qa { margin-bottom: 7px; background: var(--jd-bg-page); padding: 8px 10px; border-radius: 8px; }
.jd-q { font-weight: 700; }
.jd-a { color: var(--jd-text-muted); margin-top: 2px; }
@media (max-width: 840px) {
  .jd-hub-row, .jd-hub-grid { grid-template-columns: 1fr; }
}
</style>
