<script setup lang="ts">
import { computed, ref } from 'vue'
import plans from '../../../../data/plans.json'

const cycle = ref<'monthly' | 'yearly' | 'one_time'>('monthly')

const comparableRows = computed(() => {
  const list = plans.filter(
    (p) => !p.isHistorical && p.billingCycle === cycle.value && p.priceCny !== null && p.priceCny > 0 && p.trafficGb && p.trafficGb > 0
  )
  // Pick representative entry per brand (cheapest in that cycle)
  const byBrand = new Map<string, (typeof list)[number]>()
  for (const p of list) {
    const prev = byBrand.get(p.brandId)
    if (!prev || (p.priceCny ?? 99999) < (prev.priceCny ?? 99999)) {
      byBrand.set(p.brandId, p)
    }
  }
  return Array.from(byBrand.values())
    .sort((a, b) => (a.priceCny ?? 0) - (b.priceCny ?? 0))
    .slice(0, 12)
})

const maxPrice = computed(() => {
  const vals = comparableRows.value.map((r) => r.priceCny ?? 0)
  return Math.max(1, ...vals)
})
</script>

<template>
  <div class="jd-lab-box">
    <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px;">
      <div>
        <span class="jd-badge jd-badge-primary" style="background: rgba(84,198,160,0.18); color: #54C6A0;">图表 05 · 同周期套餐价格零基线对照</span>
        <h3 style="color: #F1F5F9; margin: 6px 0 0;">同计费周期入门实际付款对比（非历史档案）</h3>
      </div>
      <div style="display: flex; gap: 6px;">
        <button class="jd-c-btn" :class="{ active: cycle === 'monthly' }" @click="cycle = 'monthly'">月付</button>
        <button class="jd-c-btn" :class="{ active: cycle === 'yearly' }" @click="cycle = 'yearly'">年付（已知总价）</button>
        <button class="jd-c-btn" :class="{ active: cycle === 'one_time' }" @click="cycle = 'one_time'">一次性</button>
      </div>
    </div>

    <div class="jd-bars">
      <div v-for="r in comparableRows" :key="r.id" class="jd-bar-row">
        <a :href="`/brands/${r.brandId}`" class="jd-bar-label">{{ r.brandName }}</a>
        <div class="jd-bar-track">
          <div class="jd-bar-fill" :style="{ width: `${Math.max(4, Math.round(((r.priceCny ?? 0) / maxPrice) * 100))}%` }"></div>
        </div>
        <div class="jd-bar-val">{{ r.priceDisplay }} · {{ r.trafficDisplay }}</div>
      </div>
    </div>

    <details style="margin-top: 14px;">
      <summary style="cursor: pointer; color: #54C6A0; font-size: 0.85rem; font-weight: 700;">展开静态可读 HTML 对比表</summary>
      <div class="jd-scroll-x" style="margin-top: 8px;">
        <table>
          <thead>
            <tr>
              <th>品牌</th>
              <th>套餐名称</th>
              <th>实际付款</th>
              <th>名义流量</th>
              <th>数据状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in comparableRows" :key="r.id">
              <td>{{ r.brandName }}</td>
              <td>{{ r.name }}</td>
              <td>{{ r.priceDisplay }}</td>
              <td>{{ r.trafficDisplay }}</td>
              <td>{{ r.sourceStatus }}（待核验在售）</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>

    <div class="jd-watermark">机场端 JichangD · jichangd.homes · 仅纳入有明确总价且同周期的可比条目</div>
  </div>
</template>

<style scoped>
.jd-c-btn {
  padding: 5px 12px;
  border-radius: 8px;
  border: 1px solid var(--jd-lab-border);
  background: var(--jd-lab-panel);
  color: var(--jd-lab-muted);
  cursor: pointer;
  font-size: 0.82rem;
}
.jd-c-btn.active { background: #54C6A0; color: #101827; font-weight: 700; border-color: #54C6A0; }
.jd-bars { display: flex; flex-direction: column; gap: 9px; }
.jd-bar-row { display: grid; grid-template-columns: 100px minmax(0, 1fr) 170px; gap: 10px; align-items: center; }
.jd-bar-label { color: #F1F5F9; font-weight: 600; font-size: 0.85rem; text-decoration: none; }
.jd-bar-track { height: 12px; background: var(--jd-lab-grid); border-radius: 999px; overflow: hidden; }
.jd-bar-fill { height: 100%; background: linear-gradient(90deg, #54C6A0, #E4B45D); border-radius: 999px; }
.jd-bar-val { font-size: 0.8rem; color: var(--jd-lab-muted); text-align: right; }
@media (max-width: 640px) {
  .jd-bar-row { grid-template-columns: 1fr; gap: 4px; }
  .jd-bar-val { text-align: left; }
}
</style>
