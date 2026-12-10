<script setup lang="ts">
import { computed, ref } from 'vue'
import plans from '../../../../data/plans.json'

const props = withDefaults(
  defineProps<{
    defaultCycle?: 'monthly' | 'quarterly' | 'yearly' | 'one_time' | 'all'
    hideCycleTabs?: boolean
  }>(),
  {
    defaultCycle: 'monthly',
    hideCycleTabs: false,
  }
)

const cycle = ref<string>(props.defaultCycle)
const includeHistorical = ref(false)
const search = ref('')
const sortBy = ref<'price_asc' | 'unit_asc' | 'traffic_desc'>('price_asc')

function computeUnitPrice(p: (typeof plans)[number]): number | null {
  if (p.priceCny === null || p.priceCny === undefined || !p.trafficGb || p.trafficGb <= 0) return null
  if (p.billingCycle === 'monthly') return +(p.priceCny / p.trafficGb).toFixed(3)
  if (p.billingCycle === 'quarterly') {
    const totalGb = p.resetCycle.includes('月') ? p.trafficGb * 3 : p.trafficGb
    return +(p.priceCny / totalGb).toFixed(3)
  }
  if (p.billingCycle === 'semiannual') {
    const totalGb = p.resetCycle.includes('月') ? p.trafficGb * 6 : p.trafficGb
    return +(p.priceCny / totalGb).toFixed(3)
  }
  if (p.billingCycle === 'yearly') {
    const totalGb = p.resetCycle.includes('月') ? p.trafficGb * 12 : p.trafficGb
    return +(p.priceCny / totalGb).toFixed(3)
  }
  if (p.billingCycle === 'one_time') return +(p.priceCny / p.trafficGb).toFixed(3)
  return null
}

const filtered = computed(() => {
  const q = search.value.trim().toLowerCase()
  const rows = plans
    .filter((p) => {
      if (!includeHistorical.value && p.isHistorical) return false
      if (cycle.value !== 'all' && p.billingCycle !== cycle.value) return false
      if (q) {
        const hay = `${p.brandName} ${p.name} ${p.conditions} ${p.priceDisplay}`.toLowerCase()
        if (!hay.includes(q)) return false
      }
      return true
    })
    .map((p) => ({
      ...p,
      unitPrice: computeUnitPrice(p),
    }))

  if (sortBy.value === 'price_asc') {
    return [...rows].sort((a, b) => (a.priceCny ?? 999999) - (b.priceCny ?? 999999))
  }
  if (sortBy.value === 'unit_asc') {
    return [...rows].sort((a, b) => (a.unitPrice ?? 999999) - (b.unitPrice ?? 999999))
  }
  return [...rows].sort((a, b) => (b.trafficGb ?? 0) - (a.trafficGb ?? 0))
})
</script>

<template>
  <div class="jd-plan-db">
    <div class="jd-card jd-pdb-controls">
      <div v-if="!hideCycleTabs" class="jd-pdb-tabs" role="tablist">
        <button class="jd-tab" :class="{ active: cycle === 'monthly' }" @click="cycle = 'monthly'">月付套餐</button>
        <button class="jd-tab" :class="{ active: cycle === 'quarterly' }" @click="cycle = 'quarterly'">季付套餐</button>
        <button class="jd-tab" :class="{ active: cycle === 'yearly' }" @click="cycle = 'yearly'">年付套餐</button>
        <button class="jd-tab" :class="{ active: cycle === 'one_time' }" @click="cycle = 'one_time'">一次性流量</button>
        <button class="jd-tab" :class="{ active: cycle === 'all' }" @click="cycle = 'all'">全部周期</button>
      </div>

      <div class="jd-pdb-inputs">
        <input v-model="search" type="search" class="jd-input" placeholder="搜索品牌或套餐名..." aria-label="筛选套餐" />
        <select v-model="sortBy" class="jd-select" aria-label="套餐排序方式">
          <option value="price_asc">按实际付款从低到高（未知置后）</option>
          <option value="unit_asc">按名义每 GB 成本从低到高</option>
          <option value="traffic_desc">按名义流量额度从高到低</option>
        </select>
        <label class="jd-chk">
          <input v-model="includeHistorical" type="checkbox" />
          <span>包含历史档案套餐</span>
        </label>
      </div>

      <p class="jd-pdb-hint">
        当前匹配 <strong>{{ filtered.length }}</strong> 条记录。不同付款周期严禁混排；名义每 GB 成本按「实付金额 ÷ 周期内名义总流量」计算，未知字段保持空缺不强算。
      </p>
    </div>

    <div class="jd-scroll-x jd-card" style="padding: 0;">
      <table class="jd-pdb-table">
        <thead>
          <tr>
            <th>品牌</th>
            <th>套餐名称</th>
            <th>付款周期</th>
            <th>实际价格</th>
            <th>名义流量</th>
            <th>名义每 GB</th>
            <th>条件与状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in filtered" :key="row.id">
            <td><a :href="`/brands/${row.brandId}`">{{ row.brandName }}</a></td>
            <td>{{ row.name }}</td>
            <td>{{ row.billingCycleLabel }}</td>
            <td><strong>{{ row.priceDisplay }}</strong></td>
            <td>{{ row.trafficDisplay }}</td>
            <td>{{ row.unitPrice !== null ? `¥${row.unitPrice}/GB` : '未知/不可比' }}</td>
            <td>
              <span v-if="row.isHistorical" class="jd-badge jd-badge-warn">历史记录</span>
              <span v-else class="jd-badge jd-badge-neutral">待核验在售</span>
              <span class="jd-cond-txt">{{ row.conditions }}</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.jd-pdb-controls { margin: 14px 0; }
.jd-pdb-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.jd-tab {
  padding: 7px 14px;
  border-radius: 9px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-weight: 600;
  font-size: 0.85rem;
  cursor: pointer;
}
.jd-tab.active { background: var(--jd-primary); color: #FFFFFF; border-color: var(--jd-primary); }
.jd-pdb-inputs {
  display: grid;
  grid-template-columns: 1.2fr 1fr auto;
  gap: 10px;
  align-items: center;
}
.jd-input, .jd-select {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.86rem;
}
.jd-chk { display: flex; align-items: center; gap: 6px; font-size: 0.84rem; cursor: pointer; }
.jd-pdb-hint { margin: 10px 0 0; font-size: 0.82rem; color: var(--jd-text-muted); }
.jd-pdb-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.jd-pdb-table th, .jd-pdb-table td { padding: 9px 11px; border-bottom: 1px solid var(--jd-border); text-align: left; }
.jd-pdb-table th { background: var(--jd-bg-soft); }
.jd-cond-txt { display: block; font-size: 0.76rem; color: var(--jd-text-muted); margin-top: 2px; }
@media (max-width: 780px) {
  .jd-pdb-inputs { grid-template-columns: 1fr; }
}
</style>
