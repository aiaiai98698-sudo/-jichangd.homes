<script setup lang="ts">
import { useSiteData } from '../composables/useSiteData'
import plans from '../../../../data/plans.json'

const { brands, evidence } = useSiteData()

const totalBrands = brands.length
const withAffiliate = brands.filter((b) => Boolean(b.affiliateUrl)).length
const withScreenshot = new Set(evidence.map((e) => e.brandId)).size
const historicalCount = brands.filter((b) => b.isHistorical).length
const noScreenshot = totalBrands - withScreenshot

const metrics = [
  { label: '已建档机场品牌总数（分母）', count: totalBrands, pct: 100, color: '#8CA9D6' },
  { label: '含推广入口记录的品牌', count: withAffiliate, pct: Math.round((withAffiliate / totalBrands) * 100), color: '#54C6A0' },
  { label: '已有实测或用户截图的品牌', count: withScreenshot, pct: Math.round((withScreenshot / totalBrands) * 100), color: '#E4B45D' },
  { label: '尚无独立截图（仅文字资料）', count: noScreenshot, pct: Math.round((noScreenshot / totalBrands) * 100), color: '#A0AABC' },
  { label: '含历史档案/停运待核验品牌', count: historicalCount, pct: Math.round((historicalCount / totalBrands) * 100), color: '#F08B94' },
]
</script>

<template>
  <div class="jd-lab-box">
    <span class="jd-badge jd-badge-accent">图表 12 · 事实证据完整度报告</span>
    <h3 style="color: #F1F5F9; margin: 8px 0 6px;">全库 {{ totalBrands }} 家品牌与 {{ plans.length }} 档套餐资料覆盖统计</h3>
    <p style="font-size: 0.84rem; color: #B3C0D1; margin: 0 0 14px;">
      证据完整度仅反映「本站当前已收录的资料与截图数量」，绝不代表品牌安全性、稳定性评分或推荐等级。
    </p>
    <div style="display: flex; flex-direction: column; gap: 10px;">
      <div v-for="m in metrics" :key="m.label">
        <div style="display: flex; justify-content: space-between; font-size: 0.84rem; margin-bottom: 4px;">
          <span>{{ m.label }}</span>
          <strong>{{ m.count }} / {{ totalBrands }} ({{ m.pct }}%)</strong>
        </div>
        <div style="height: 10px; background: #29374B; border-radius: 999px; overflow: hidden;">
          <div :style="{ width: `${m.pct}%`, height: '100%', background: m.color, borderRadius: '999px' }"></div>
        </div>
      </div>
    </div>
    <div class="jd-watermark">机场端 JichangD · jichangd.homes</div>
  </div>
</template>
