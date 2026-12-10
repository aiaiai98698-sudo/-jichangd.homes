<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'

const props = withDefaults(
  defineProps<{
    brandFilter?: string
  }>(),
  { brandFilter: 'all' }
)

const { evidence } = useSiteData()

const selectedBrand = ref(props.brandFilter)
const statusFilter = ref<'all' | 'measured' | 'user_supplied'>('all')
const zoomedImage = ref<(typeof evidence)[number] | null>(null)

const brandOptions = computed(() => {
  const map = new Map<string, string>()
  for (const e of evidence) map.set(e.brandId, e.brandName)
  return Array.from(map.entries())
})

const filtered = computed(() =>
  evidence.filter((e) => {
    if (selectedBrand.value !== 'all' && e.brandId !== selectedBrand.value) return false
    if (statusFilter.value !== 'all' && e.dataStatus !== statusFilter.value) return false
    return true
  })
)
</script>

<template>
  <div class="jd-lab-box jd-ev-lab">
    <div class="jd-ev-head">
      <div>
        <span class="jd-badge jd-badge-accent">D-Lab 原始截图证据档案库（{{ evidence.length }} 份）</span>
        <h3 style="color: #F1F5F9; margin: 8px 0 4px;">实测批次与用户提供测试截图（保留原图数值与局限声明）</h3>
      </div>
      <div class="jd-ev-controls">
        <select v-model="selectedBrand" class="jd-lab-select" aria-label="按品牌筛选证据图">
          <option value="all">全部关联品牌（{{ evidence.length }} 份）</option>
          <option v-for="[bid, bname] in brandOptions" :key="bid" :value="bid">{{ bname }}</option>
        </select>
        <select v-model="statusFilter" class="jd-lab-select" aria-label="按来源属性筛选">
          <option value="all">全部来源属性</option>
          <option value="measured">measured（2026-08-11 测速批次）</option>
          <option value="user_supplied">user_supplied（07-18 / 08-19 提供）</option>
        </select>
      </div>
    </div>

    <div class="jd-ev-grid">
      <article v-for="ev in filtered" :id="ev.id" :key="ev.id" class="jd-ev-card">
        <div class="jd-ev-meta-top">
          <span class="jd-ev-pill" :class="ev.dataStatus === 'measured' ? 'ok' : 'warn'">
            {{ ev.dataStatus }} · {{ ev.reviewStatus }}
          </span>
          <span class="jd-ev-date">{{ ev.dateDisplay }}</span>
        </div>
        <h4>{{ ev.title }}</h4>
        <div class="jd-ev-sub">{{ ev.protocolDisplayed }} ｜ {{ ev.toolFamily }}</div>
        <button class="jd-ev-img-btn" @click="zoomedImage = ev" :aria-label="`放大查看 ${ev.title}`">
          <img :src="ev.thumbPath || ev.imagePath" :alt="ev.alt" width="560" height="700" loading="lazy" />
        </button>
        <p class="jd-ev-caption">{{ ev.caption }}</p>
        <ul class="jd-ev-limits">
          <li v-for="lim in ev.limitations" :key="lim">{{ lim }}</li>
        </ul>
      </article>
    </div>

    <div class="jd-watermark">机场端 JichangD · jichangd.homes</div>

    <div v-if="zoomedImage" class="jd-lightbox" role="dialog" aria-modal="true" @click.self="zoomedImage = null">
      <div class="jd-lb-inner">
        <div class="jd-lb-bar">
          <strong>{{ zoomedImage.title }}</strong>
          <button class="jd-lb-close" @click="zoomedImage = null">关闭 ✕</button>
        </div>
        <img :src="zoomedImage.imagePath" :alt="zoomedImage.alt" />
        <p class="jd-lb-cap">{{ zoomedImage.caption }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.jd-ev-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 12px;
  margin-bottom: 18px;
}
.jd-ev-controls { display: flex; flex-wrap: wrap; gap: 8px; }
.jd-lab-select {
  background: var(--jd-lab-panel);
  color: var(--jd-lab-text);
  border: 1px solid var(--jd-lab-border);
  border-radius: 8px;
  padding: 8px 11px;
  font-size: 0.84rem;
}
.jd-ev-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.jd-ev-card {
  background: var(--jd-lab-panel);
  border: 1px solid var(--jd-lab-border);
  border-radius: 12px;
  padding: 14px;
}
.jd-ev-meta-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 8px; }
.jd-ev-pill { font-size: 0.74rem; padding: 2px 8px; border-radius: 999px; font-weight: 700; }
.jd-ev-pill.ok { background: rgba(84, 198, 160, 0.18); color: #54C6A0; }
.jd-ev-pill.warn { background: rgba(231, 185, 107, 0.18); color: #E7B96B; }
.jd-ev-date { font-family: var(--vp-font-family-mono); font-size: 0.78rem; color: var(--jd-lab-muted); }
.jd-ev-card h4 { margin: 0 0 4px; color: #FFFFFF; font-size: 1rem; }
.jd-ev-sub { font-size: 0.78rem; color: var(--jd-lab-muted); margin-bottom: 10px; }
.jd-ev-img-btn {
  display: block;
  width: 100%;
  padding: 0;
  border: 1px solid var(--jd-lab-border);
  border-radius: 8px;
  overflow: hidden;
  background: #0B1220;
  cursor: zoom-in;
}
.jd-ev-img-btn img { width: 100%; height: auto; display: block; }
.jd-ev-caption { font-size: 0.82rem; color: var(--jd-lab-text); line-height: 1.55; margin: 10px 0 6px; }
.jd-ev-limits { margin: 0; padding-left: 18px; font-size: 0.76rem; color: var(--jd-lab-muted); }
.jd-lightbox {
  position: fixed;
  inset: 0;
  background: rgba(8, 13, 24, 0.88);
  z-index: 999;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}
.jd-lb-inner {
  max-width: 920px;
  max-height: 92vh;
  overflow: auto;
  background: var(--jd-lab-panel);
  border: 1px solid var(--jd-lab-border);
  border-radius: 14px;
  padding: 16px;
}
.jd-lb-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; color: #FFFFFF; }
.jd-lb-close { background: #334155; color: #FFFFFF; border: none; border-radius: 6px; padding: 5px 12px; cursor: pointer; }
.jd-lb-inner img { max-width: 100%; height: auto; display: block; border-radius: 8px; }
.jd-lb-cap { color: var(--jd-lab-muted); font-size: 0.84rem; margin: 10px 0 0; }
@media (max-width: 820px) {
  .jd-ev-grid { grid-template-columns: 1fr; }
}
</style>
