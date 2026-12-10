<script setup lang="ts">
import { computed } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import DisclosureBadge from './DisclosureBadge.vue'

const props = defineProps<{
  brandId: string
}>()

const { getBrand, getBrandEvidence, getBrandCompat } = useSiteData()

const brand = computed(() => getBrand(props.brandId))
const evList = computed(() => getBrandEvidence(props.brandId))
const compat = computed(() => getBrandCompat(props.brandId))
</script>

<template>
  <div v-if="brand" class="jd-bdh">
    <div class="jd-card jd-bdh-box">
      <div class="jd-bdh-top">
        <div class="jd-bdh-title-row">
          <span class="jd-badge" :class="brand.rank === 1 ? 'jd-badge-accent' : 'jd-badge-primary'">
            展示序 #{{ String(brand.rank).padStart(2, '0') }} · {{ brand.tierLabel }}
          </span>
          <span v-if="brand.isHistorical" class="jd-badge jd-badge-warn">含历史记录（在售状态待核验）</span>
          <span v-else class="jd-badge jd-badge-neutral">资料状态：{{ brand.archiveStatus }}</span>
        </div>
        <div class="jd-bdh-cta-row">
          <a
            v-if="brand.affiliateUrl"
            :href="brand.affiliateUrl"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="jd-btn jd-btn-accent"
          >
            前往 {{ brand.name }} 注册入口 ↗
          </a>
          <a href="/compare/" class="jd-btn jd-btn-ghost">加入消费对比</a>
        </div>
      </div>

      <div class="jd-bdh-meta-grid">
        <div class="jd-meta-cell">
          <div class="jd-mc-label">核心研究主轴</div>
          <div class="jd-mc-val">{{ brand.researchFocus }}</div>
        </div>
        <div class="jd-meta-cell">
          <div class="jd-mc-label">线路与协议资料</div>
          <div class="jd-mc-val">{{ brand.networkSummary || '未完整披露' }}</div>
        </div>
        <div class="jd-meta-cell">
          <div class="jd-mc-label">客户端与订阅条件</div>
          <div class="jd-mc-val">{{ compat?.note || brand.clientSummary || '待核实' }}</div>
        </div>
        <div class="jd-meta-cell">
          <div class="jd-mc-label">优惠 / 邀请码</div>
          <div class="jd-mc-val">
            <code v-if="brand.couponCode">{{ brand.couponCode }}</code>
            <span v-else>资料未提供</span>
            <span v-if="brand.couponNote" style="font-size: 0.78rem; margin-left: 6px;">（{{ brand.couponNote }}）</span>
          </div>
        </div>
      </div>

      <div v-if="evList.length > 0" class="jd-bdh-ev-strip">
        <strong>关联实测 / 用户提供截图证据（{{ evList.length }} 份）：</strong>
        <a href="#evidence">跳至本页证据解读 ↓</a>
        <span style="margin: 0 6px;">|</span>
        <a href="/lab/">在 D-Lab 查看原图 →</a>
      </div>
    </div>

    <DisclosureBadge />
  </div>
</template>

<style scoped>
.jd-bdh { margin: 12px 0 20px; }
.jd-bdh-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding-bottom: 14px;
  border-bottom: 1px dashed var(--jd-border);
}
.jd-bdh-title-row { display: flex; flex-wrap: wrap; gap: 6px; }
.jd-bdh-cta-row { display: flex; flex-wrap: wrap; gap: 8px; }
.jd-bdh-meta-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 14px;
}
.jd-meta-cell {
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
  border-radius: 10px;
  padding: 10px 12px;
}
.jd-mc-label {
  font-size: 0.76rem;
  font-weight: 700;
  color: var(--jd-text-muted);
  margin-bottom: 4px;
}
.jd-mc-val { font-size: 0.88rem; color: var(--jd-text); line-height: 1.5; }
.jd-bdh-ev-strip {
  margin-top: 12px;
  padding: 8px 12px;
  border-radius: 9px;
  background: #EDF7F4;
  border: 1px solid #BEE2D8;
  font-size: 0.84rem;
}
.jd-bdh-ev-strip a { color: var(--jd-primary); font-weight: 700; }
@media (max-width: 720px) {
  .jd-bdh-meta-grid { grid-template-columns: 1fr; }
}
</style>
