<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import plans from '../../../../data/plans.json'

const { brands } = useSiteData()

// 1. Multi-brand comparison
const brandAId = ref('guangsuyun')
const brandBId = ref('twilight')
const brandCId = ref('roxi')

const comparedBrands = computed(() =>
  [brandAId.value, brandBId.value, brandCId.value]
    .map((id) => brands.find((b) => b.id === id))
    .filter((b): b is NonNullable<typeof b> => Boolean(b))
)

// 2. Plan & Budget Calculator (strict formulas, refuses invalid/unknown inputs)
const selectedPlanId = ref('guangsuyun-p01')
const expectedMonthlyGb = ref<number>(120)
const multiplierInput = ref<number>(1)

const activePlan = computed(() => plans.find((p) => p.id === selectedPlanId.value) || plans[0])

const calcResult = computed(() => {
  const p = activePlan.value
  const usage = Number(expectedMonthlyGb.value)
  const mult = Number(multiplierInput.value)

  if (!p) return { valid: false, reason: '未选择有效套餐' }
  if (!Number.isFinite(usage) || usage <= 0) {
    return { valid: false, reason: '预计每月实际流量消耗必须大于 0 GB。' }
  }
  if (!Number.isFinite(mult) || mult <= 0) {
    return { valid: false, reason: '节点流量倍率必须大于 0（默认 1 倍）。' }
  }
  if (p.priceCny === null || p.priceCny === undefined) {
    return { valid: false, reason: `所选记录「${p.brandName} · ${p.name}」缺少明确实际付款总额，拒绝估算假单价。` }
  }
  if (!p.trafficGb || p.trafficGb <= 0) {
    return { valid: false, reason: `所选记录「${p.brandName} · ${p.name}」缺少明确名义流量数值，无法计算名义单价。` }
  }

  const effectiveUsageGb = +(usage * mult).toFixed(2)
  let eqMonthlyPrice: string = '不适用（非年付）'
  let nominalUnitCost: number | null = null
  let durationText = ''
  let formulaNote = ''

  if (p.billingCycle === 'monthly') {
    nominalUnitCost = +(p.priceCny / p.trafficGb).toFixed(3)
    eqMonthlyPrice = `¥${p.priceCny} / 月（实际月付）`
    durationText = effectiveUsageGb <= p.trafficGb ? '满足单月名义额度（未用部分通常不结转）' : `超出单月名义额度（需 ${p.trafficGb}GB，按 ${mult}× 倍率折算需 ${effectiveUsageGb}GB）`
    formulaNote = `月付名义每GB成本 ＝ 实付 ¥${p.priceCny} ÷ 月度额度 ${p.trafficGb}GB`
  } else if (p.billingCycle === 'yearly') {
    eqMonthlyPrice = `¥${(p.priceCny / 12).toFixed(2)} / 月（实际一次年付 ¥${p.priceCny}）`
    const totalNominal = p.resetCycle.includes('月') ? p.trafficGb * 12 : p.trafficGb
    nominalUnitCost = +(p.priceCny / totalNominal).toFixed(3)
    const perMonthCap = p.resetCycle.includes('月') ? p.trafficGb : p.trafficGb / 12
    durationText = effectiveUsageGb <= perMonthCap ? '按月均额度可覆盖您的预计用量' : `按月均 ${perMonthCap.toFixed(1)}GB 估算，预计用量 ${effectiveUsageGb}GB 将超额`
    formulaNote = `年付折合月价 ＝ ¥${p.priceCny} ÷ 12；名义每GB ＝ ¥${p.priceCny} ÷ 年内名义总流量 ${totalNominal}GB`
  } else if (p.billingCycle === 'one_time') {
    nominalUnitCost = +(p.priceCny / p.trafficGb).toFixed(3)
    const estMonths = +(p.trafficGb / effectiveUsageGb).toFixed(1)
    eqMonthlyPrice = '一次性买断（不按月续费）'
    durationText = `约可用 ${estMonths} 个月（仅为总量 ÷ 预计月用量估算，不代表服务期限保证）`
    formulaNote = `一次性每GB成本 ＝ ¥${p.priceCny} ÷ 总流量 ${p.trafficGb}GB；预计月数 ＝ ${p.trafficGb}GB ÷ ${effectiveUsageGb}GB`
  } else if (p.billingCycle === 'quarterly') {
    const totalNominal = p.resetCycle.includes('月') ? p.trafficGb * 3 : p.trafficGb
    nominalUnitCost = +(p.priceCny / totalNominal).toFixed(3)
    eqMonthlyPrice = `折合 ¥${(p.priceCny / 3).toFixed(2)} / 月（实际季付 ¥${p.priceCny}）`
    durationText = `季度周期内名义总流量 ${totalNominal}GB`
    formulaNote = `季付名义每GB ＝ ¥${p.priceCny} ÷ ${totalNominal}GB`
  } else {
    return { valid: false, reason: `周期类型「${p.billingCycleLabel}」暂不支持统一自动折算。` }
  }

  return {
    valid: true,
    eqMonthlyPrice,
    nominalUnitCost,
    effectiveUsageGb,
    durationText,
    formulaNote,
  }
})
</script>

<template>
  <div class="jd-compare-wrap">
    <!-- Part 1: Multi-brand side-by-side comparison -->
    <section class="jd-card jd-cmp-section">
      <h3>1. 多品牌横向对比（读取同一数据底座）</h3>
      <p class="jd-muted">选择最多 3 家品牌进行参数与资料完整度并列比较；未知项保持待核实，不补零也不计算主观评分。</p>
      <div class="jd-brand-pickers">
        <select v-model="brandAId" class="jd-select" aria-label="对比品牌 A">
          <option v-for="b in brands" :key="b.id" :value="b.id">#{{ b.rank }} {{ b.name }}</option>
        </select>
        <select v-model="brandBId" class="jd-select" aria-label="对比品牌 B">
          <option v-for="b in brands" :key="b.id" :value="b.id">#{{ b.rank }} {{ b.name }}</option>
        </select>
        <select v-model="brandCId" class="jd-select" aria-label="对比品牌 C">
          <option v-for="b in brands" :key="b.id" :value="b.id">#{{ b.rank }} {{ b.name }}</option>
        </select>
      </div>

      <div class="jd-scroll-x">
        <table class="jd-cmp-table">
          <thead>
            <tr>
              <th>比较维度</th>
              <th v-for="b in comparedBrands" :key="b.id">
                <a :href="b.canonicalUrl">{{ b.name }}</a>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>收录类型与推荐序</td>
              <td v-for="b in comparedBrands" :key="b.id">#{{ String(b.rank).padStart(2, '0') }} · {{ b.tierLabel }}</td>
            </tr>
            <tr>
              <td>已收录套餐档数</td>
              <td v-for="b in comparedBrands" :key="b.id">{{ b.planCount }} 档（{{ b.isHistorical ? '含历史档案' : '待核验在售' }}）</td>
            </tr>
            <tr>
              <td>线路与协议资料</td>
              <td v-for="b in comparedBrands" :key="b.id">{{ b.networkSummary }}</td>
            </tr>
            <tr>
              <td>客户端与订阅条件</td>
              <td v-for="b in comparedBrands" :key="b.id">{{ b.clientSummary }}</td>
            </tr>
            <tr>
              <td>优惠 / 邀请码</td>
              <td v-for="b in comparedBrands" :key="b.id">{{ b.couponCode || '暂未提供' }}</td>
            </tr>
            <tr>
              <td>关键限制与待核实项</td>
              <td v-for="b in comparedBrands" :key="b.id">{{ b.limitsSummary }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- Part 2: Strict Budget & Traffic Cost Calculator -->
    <section class="jd-card jd-cmp-section">
      <h3>2. 套餐名义流量成本与一次性消耗计算器</h3>
      <p class="jd-muted">
        主动选择套餐并输入月均预计用量与倍率，系统仅按公开算式核算；关键字段未知时将明确拒绝强行计算。本工具不改动任何固定套餐展示卡片。
      </p>

      <div class="jd-calc-inputs">
        <div>
          <label for="calc-plan">选择套餐（来自 243 条数据库）</label>
          <select id="calc-plan" v-model="selectedPlanId" class="jd-select">
            <option v-for="p in plans" :key="p.id" :value="p.id">
              {{ p.brandName }} · {{ p.name }}（{{ p.priceDisplay }} / {{ p.trafficDisplay }}）
            </option>
          </select>
        </div>
        <div>
          <label for="calc-usage">预计每月实际需求（GB）</label>
          <input id="calc-usage" v-model.number="expectedMonthlyGb" type="number" min="1" step="1" class="jd-input" />
        </div>
        <div>
          <label for="calc-mult">预计节点流量倍率（×）</label>
          <input id="calc-mult" v-model.number="multiplierInput" type="number" min="0.1" step="0.1" class="jd-input" />
        </div>
      </div>

      <div v-if="calcResult.valid" class="jd-calc-result">
        <div class="jd-cr-grid">
          <div class="jd-cr-cell">
            <span>实际付款与折算口径</span>
            <strong>{{ calcResult.eqMonthlyPrice }}</strong>
          </div>
          <div class="jd-cr-cell">
            <span>名义每 GB 成本</span>
            <strong>¥{{ calcResult.nominalUnitCost }} / GB</strong>
          </div>
          <div class="jd-cr-cell">
            <span>按 {{ multiplierInput }}× 倍率折算月消耗</span>
            <strong>{{ calcResult.effectiveUsageGb }} GB / 月</strong>
          </div>
        </div>
        <p class="jd-cr-duration"><strong>评估结论：</strong>{{ calcResult.durationText }}</p>
        <p class="jd-cr-formula"><strong>计算依据：</strong>{{ calcResult.formulaNote }}</p>
      </div>
      <div v-else class="jd-calc-invalid">
        <strong>无法完成该计算：</strong>{{ calcResult.reason }}
      </div>
    </section>
  </div>
</template>

<style scoped>
.jd-cmp-section { margin: 18px 0; }
.jd-cmp-section h3 { margin: 0 0 6px; }
.jd-muted { font-size: 0.86rem; color: var(--jd-text-muted); margin: 0 0 14px; }
.jd-brand-pickers, .jd-calc-inputs {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.jd-calc-inputs label { display: block; font-size: 0.8rem; font-weight: 700; margin-bottom: 4px; }
.jd-select, .jd-input {
  width: 100%;
  padding: 8px 11px;
  border-radius: 9px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.86rem;
}
.jd-cmp-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.jd-cmp-table th, .jd-cmp-table td { border: 1px solid var(--jd-border); padding: 9px 11px; text-align: left; }
.jd-cmp-table th { background: var(--jd-bg-soft); }
.jd-calc-result {
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
  border-radius: 12px;
  padding: 14px;
}
.jd-cr-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 10px; }
.jd-cr-cell { background: #FFFFFF; border: 1px solid var(--jd-border); border-radius: 9px; padding: 10px; display: flex; flex-direction: column; gap: 4px; }
.jd-cr-cell span { font-size: 0.76rem; color: var(--jd-text-muted); }
.jd-cr-cell strong { font-size: 0.98rem; color: var(--jd-primary); }
.jd-cr-duration, .jd-cr-formula { font-size: 0.84rem; margin: 4px 0; line-height: 1.5; }
.jd-calc-invalid { background: #FEF3C7; color: #92400E; padding: 12px 14px; border-radius: 10px; font-size: 0.88rem; }
@media (max-width: 820px) {
  .jd-brand-pickers, .jd-calc-inputs, .jd-cr-grid { grid-template-columns: 1fr; }
}
</style>
