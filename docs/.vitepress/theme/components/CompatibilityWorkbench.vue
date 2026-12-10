<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import clients from '../../../../data/clients.json'

const { brands, platforms, compatibility } = useSiteData()

const selectedOs = ref('windows')
const selectedBrandId = ref('guangsuyun')
const selectedClientId = ref('clash-verge-rev')

const osClients = computed(() => {
  const plat = platforms.find((p) => p.id === selectedOs.value)
  if (!plat) return clients
  return clients.filter((c) => {
    const pStr = c.platformsRaw.toLowerCase()
    if (plat.id === 'ios') return pStr.includes('ios') || pStr.includes('ipados')
    return pStr.includes(plat.id)
  })
})

const selectedBrand = computed(() => brands.find((b) => b.id === selectedBrandId.value))
const selectedClient = computed(() => clients.find((c) => c.id === selectedClientId.value))
const compatRecord = computed(() => compatibility.find((r) => r.brandId === selectedBrandId.value))

const verdict = computed(() => {
  const rec = compatRecord.value
  const cl = selectedClient.value
  const br = selectedBrand.value
  if (!rec || !cl || !br) {
    return { status: 'unknown', label: '未知', badgeClass: 'jd-badge-neutral', detail: '缺少对应实体记录。' }
  }

  // Check if selected client actually runs on selected OS
  const pStr = cl.platformsRaw.toLowerCase()
  const osMatch = selectedOs.value === 'ios' ? (pStr.includes('ios') || pStr.includes('ipados')) : pStr.includes(selectedOs.value)
  if (!osMatch) {
    return {
      status: 'os_mismatch',
      label: '系统与客户端不匹配',
      badgeClass: 'jd-badge-danger',
      detail: `${cl.name} 的支持平台为「${cl.platformsRaw}」，不直接运行于所选平台。`,
    }
  }

  const rawMap = rec.clients as Record<string, string | undefined>
  const explicit = rawMap[cl.id]

  if (rec.mode === 'proprietary_only' || explicit === 'unsupported') {
    return {
      status: 'unsupported',
      label: '资料明确不支持第三方订阅',
      badgeClass: 'jd-badge-danger',
      detail: rec.note,
    }
  }
  if (explicit === 'conditional' || rec.mode === 'conditional_third_party') {
    return {
      status: 'conditional',
      label: '特定套餐 / 条件支持',
      badgeClass: 'jd-badge-warn',
      detail: rec.note,
    }
  }
  if (explicit === 'vendor_reported') {
    return {
      status: 'vendor_reported',
      label: '品牌资料记载支持（待实测）',
      badgeClass: 'jd-badge-primary',
      detail: rec.note,
    }
  }
  if (explicit === 'untested') {
    return {
      status: 'untested',
      label: '尚未测试（不可由协议直接推定）',
      badgeClass: 'jd-badge-neutral',
      detail: `尽管 ${cl.name} 支持主流协议，但不能仅凭协议自动推定兼容 ${br.name} 订阅。${rec.note}`,
    }
  }
  return {
    status: 'unknown',
    label: '未知 / 待核实',
    badgeClass: 'jd-badge-neutral',
    detail: rec.note,
  }
})
</script>

<template>
  <div class="jd-compat">
    <div class="jd-card jd-compat-panel">
      <h3>D-Compatibility 兼容性交互查询</h3>
      <p class="jd-muted">
        选择您的操作系统、目标客户端与机场品牌，查询真实资料核验状态。本站<strong>不收集私人订阅地址、账号或令牌</strong>，也不将单一协议自动等同于全部套餐兼容。
      </p>

      <div class="jd-compat-selectors">
        <div>
          <label for="compat-os">1. 操作系统平台</label>
          <select id="compat-os" v-model="selectedOs" class="jd-select">
            <option v-for="p in platforms" :key="p.id" :value="p.id">{{ p.name }}</option>
          </select>
        </div>

        <div>
          <label for="compat-client">2. 代理客户端（{{ osClients.length }} 款适配该系统）</label>
          <select id="compat-client" v-model="selectedClientId" class="jd-select">
            <option v-for="c in clients" :key="c.id" :value="c.id">
              {{ c.name }}（{{ c.platformsRaw }}）
            </option>
          </select>
        </div>

        <div>
          <label for="compat-brand">3. 机场品牌（34 家）</label>
          <select id="compat-brand" v-model="selectedBrandId" class="jd-select">
            <option v-for="b in brands" :key="b.id" :value="b.id">
              #{{ String(b.rank).padStart(2, '0') }} {{ b.name }}
            </option>
          </select>
        </div>
      </div>

      <div class="jd-verdict-box">
        <div class="jd-vb-top">
          <span class="jd-badge" :class="verdict.badgeClass">{{ verdict.label }}</span>
          <span class="jd-vb-src">来源：{{ compatRecord?.source }} · 更新：{{ compatRecord?.updatedAt }}</span>
        </div>
        <div class="jd-vb-title">
          {{ selectedBrand?.name }} × {{ selectedClient?.name }}（{{ platforms.find((p) => p.id === selectedOs)?.shortName }}）
        </div>
        <p class="jd-vb-detail">{{ verdict.detail }}</p>
        <div class="jd-vb-links">
          <a v-if="selectedBrand" :href="selectedBrand.canonicalUrl">查看 {{ selectedBrand.name }} 套餐条件 →</a>
          <a v-if="selectedClient" :href="`/clients/#${selectedClient.id}`">查看 {{ selectedClient.name }} 官方入口 →</a>
          <a href="/diagnostics/">遇到导入失败？进入故障诊断 →</a>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.jd-compat-panel h3 { margin: 0 0 6px; }
.jd-muted { font-size: 0.88rem; color: var(--jd-text-muted); margin: 0 0 14px; }
.jd-compat-selectors {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 16px;
}
.jd-compat-selectors label {
  display: block;
  font-size: 0.82rem;
  font-weight: 700;
  margin-bottom: 5px;
}
.jd-select {
  width: 100%;
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.88rem;
}
.jd-verdict-box {
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
  border-radius: 12px;
  padding: 16px;
}
.jd-vb-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; }
.jd-vb-src { font-size: 0.78rem; color: var(--jd-text-muted); }
.jd-vb-title { font-size: 1.08rem; font-weight: 800; margin: 10px 0 6px; }
.jd-vb-detail { font-size: 0.88rem; line-height: 1.6; margin: 0 0 10px; }
.jd-vb-links { display: flex; flex-wrap: wrap; gap: 14px; font-size: 0.84rem; font-weight: 700; }
.jd-vb-links a { color: var(--jd-primary); }
@media (max-width: 820px) {
  .jd-compat-selectors { grid-template-columns: 1fr; }
}
</style>
