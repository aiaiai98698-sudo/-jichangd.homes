<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import diagnosticRules from '../../../../data/diagnostic-rules.json'

const { platforms } = useSiteData()

const step = ref<1 | 2 | 3>(1)
const selectedDevice = ref('windows')
const selectedSymptomId = ref('node_timeout')
const checkedMap = ref<Record<string, boolean>>({})
const copyStatus = ref('')

const availableSymptoms = computed(() =>
  diagnosticRules.filter((r) => r.devices.includes(selectedDevice.value))
)
const activeRule = computed(
  () => availableSymptoms.value.find((r) => r.id === selectedSymptomId.value) || availableSymptoms.value[0]
)

function goNextToChecks() {
  if (!availableSymptoms.value.some((s) => s.id === selectedSymptomId.value) && availableSymptoms.value[0]) {
    selectedSymptomId.value = availableSymptoms.value[0].id
  }
  step.value = 3
}

function resetWizard() {
  step.value = 1
  checkedMap.value = {}
  copyStatus.value = ''
}

async function copyChecklist() {
  const plat = platforms.find((p) => p.id === selectedDevice.value)?.name || selectedDevice.value
  const rule = activeRule.value
  if (!rule) return
  const lines = [
    `[机场端 D-Diagnostics 脱敏检查清单]`,
    `设备平台：${plat}`,
    `故障症状：${rule.symptom}`,
    `排查步骤：`,
    ...rule.checks.map((c, idx) => {
      const done = checkedMap.value[`${rule.id}-${idx}`] ? '[已完成]' : '[待核查]'
      return `${done} ${c.step}｜目的：${c.purpose}｜建议：${c.action}`
    }),
    `声明：本清单仅基于本地规则排查常见连接与配置问题，不含任何私人订阅、账号或节点凭据。`,
  ]
  try {
    await navigator.clipboard.writeText(lines.join('\n'))
    copyStatus.value = '已复制脱敏检查清单到剪贴板'
  } catch {
    copyStatus.value = '浏览器限制了自动复制，请手动记录上述检查项'
  }
}
</script>

<template>
  <div class="jd-card jd-diag-box">
    <div class="jd-diag-steps" role="navigation" aria-label="诊断步骤">
      <button class="jd-step-pill" :class="{ active: step === 1 }" @click="step = 1">1. 选择设备</button>
      <button class="jd-step-pill" :class="{ active: step === 2 }" @click="step = 2">2. 选择症状</button>
      <button class="jd-step-pill" :class="{ active: step === 3 }" @click="goNextToChecks">3. 检查与清单</button>
      <button class="jd-reset-link" @click="resetWizard">重新诊断</button>
    </div>

    <div v-if="step === 1" class="jd-diag-stage">
      <h3>第一步：选择当前出现异常的设备平台</h3>
      <div class="jd-dev-grid">
        <button
          v-for="p in platforms"
          :key="p.id"
          class="jd-dev-btn"
          :class="{ active: selectedDevice === p.id }"
          @click="selectedDevice = p.id"
        >
          <strong>{{ p.name }}</strong>
          <span>{{ p.proxyModes[0] }}</span>
        </button>
      </div>
      <div class="jd-stage-foot">
        <button class="jd-btn jd-btn-primary" @click="step = 2">下一步：选择故障症状 →</button>
      </div>
    </div>

    <div v-if="step === 2" class="jd-diag-stage">
      <h3>第二步：选择您实际观察到的故障现象</h3>
      <div class="jd-sym-list">
        <label v-for="r in availableSymptoms" :key="r.id" class="jd-sym-item" :class="{ active: selectedSymptomId === r.id }">
          <input v-model="selectedSymptomId" type="radio" :value="r.id" />
          <span>{{ r.symptom }}</span>
        </label>
      </div>
      <div class="jd-stage-foot">
        <button class="jd-btn jd-btn-ghost" @click="step = 1">← 返回上一步</button>
        <button class="jd-btn jd-btn-primary" @click="goNextToChecks">生成分步检查步骤 →</button>
      </div>
    </div>

    <div v-if="step === 3 && activeRule" class="jd-diag-stage">
      <h3>第三步：按序排查「{{ activeRule.symptom }}」</h3>
      <p class="jd-diag-note">
        本工具采用本地规则库辅助定位，不冒充实时节点监控或 AI 自动诊断，也不会自动修改您的本地网络或收集私人订阅。
      </p>
      <div class="jd-check-list">
        <div v-for="(chk, idx) in activeRule.checks" :key="chk.step" class="jd-chk-card">
          <label class="jd-chk-head">
            <input v-model="checkedMap[`${activeRule.id}-${idx}`]" type="checkbox" />
            <strong>{{ chk.step }}</strong>
          </label>
          <div class="jd-chk-body">
            <div><strong>检查目的：</strong>{{ chk.purpose }}</div>
            <div><strong>处理建议：</strong>{{ chk.action }}</div>
            <div class="jd-chk-warn"><strong>注意事项：</strong>{{ chk.caution }}</div>
          </div>
        </div>
      </div>
      <div class="jd-stage-foot">
        <button class="jd-btn jd-btn-ghost" @click="step = 2">← 返回修改症状</button>
        <button class="jd-btn jd-btn-accent" @click="copyChecklist">复制脱敏检查清单</button>
        <a :href="activeRule.relatedArticle" class="jd-btn jd-btn-primary">阅读深度排查教程 →</a>
      </div>
      <p v-if="copyStatus" class="jd-copy-ok">{{ copyStatus }}</p>
    </div>
  </div>
</template>

<style scoped>
.jd-diag-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  padding-bottom: 14px;
  border-bottom: 1px dashed var(--jd-border);
  margin-bottom: 16px;
}
.jd-step-pill {
  padding: 6px 13px;
  border-radius: 999px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.jd-step-pill.active { background: var(--jd-primary); color: #FFFFFF; border-color: var(--jd-primary); }
.jd-reset-link { margin-left: auto; background: none; border: none; color: var(--jd-primary); font-weight: 700; cursor: pointer; }
.jd-diag-stage h3 { margin: 0 0 12px; }
.jd-dev-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.jd-dev-btn {
  text-align: left;
  padding: 12px;
  border-radius: 10px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.jd-dev-btn span { font-size: 0.78rem; color: var(--jd-text-muted); }
.jd-dev-btn.active { border-color: var(--jd-primary); background: var(--jd-bg-soft); }
.jd-sym-list { display: flex; flex-direction: column; gap: 8px; }
.jd-sym-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 14px;
  border-radius: 10px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  cursor: pointer;
  font-weight: 600;
}
.jd-sym-item.active { border-color: var(--jd-primary); background: var(--jd-bg-soft); }
.jd-diag-note { font-size: 0.84rem; color: var(--jd-text-muted); margin: 0 0 12px; }
.jd-check-list { display: flex; flex-direction: column; gap: 10px; }
.jd-chk-card {
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
}
.jd-chk-head { display: flex; align-items: center; gap: 8px; cursor: pointer; margin-bottom: 6px; }
.jd-chk-body { font-size: 0.85rem; line-height: 1.55; padding-left: 22px; }
.jd-chk-warn { color: #92400E; margin-top: 2px; }
.jd-stage-foot { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; }
.jd-copy-ok { margin-top: 10px; font-size: 0.84rem; color: var(--jd-primary); font-weight: 700; }
@media (max-width: 720px) {
  .jd-dev-grid { grid-template-columns: 1fr; }
}
</style>
