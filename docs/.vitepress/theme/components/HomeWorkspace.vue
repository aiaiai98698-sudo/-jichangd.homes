<script setup lang="ts">
import { computed, ref } from 'vue'
import { useSiteData } from '../composables/useSiteData'
import clients from '../../../../data/clients.json'

const { siteConfig, brands, platforms, fixedGsyPlans } = useSiteData()

const gsy = computed(() => brands.find((b) => b.id === 'guangsuyun')!)
const featured15 = computed(() => brands.filter((b) => b.rank <= 15))

const activePlatformId = ref('windows')
const activePlatform = computed(
  () => platforms.find((p) => p.id === activePlatformId.value) || platforms[0]
)
const platformClients = computed(() => {
  const recIds = activePlatform.value.recommendedClients
  return recIds
    .map((cid) => clients.find((c) => c.id === cid))
    .filter((c): c is NonNullable<typeof c> => Boolean(c))
})

const heroGlow = ref({ x: 50, y: 40, active: false })
function onHeroPointerMove(e: MouseEvent) {
  const el = e.currentTarget as HTMLElement
  const rect = el.getBoundingClientRect()
  heroGlow.value = {
    x: Math.round(((e.clientX - rect.left) / rect.width) * 100),
    y: Math.round(((e.clientY - rect.top) / rect.height) * 100),
    active: true,
  }
}

const activePlanFocus = ref<'all' | 'monthly' | 'yearly' | 'one_time'>('all')
const quickSearchQuery = ref('')
function submitHomeSearch() {
  const q = quickSearchQuery.value.trim()
  if (!q) {
    window.location.href = '/search/'
    return
  }
  window.location.href = `/search/?q=${encodeURIComponent(q)}`
}

const compatPreviewRows = [
  { brand: '光速云', slug: 'guangsuyun', clash: '资料支持', sr: '资料支持', selfClient: '提供自研客户端', note: '具体套餐与版本条件以实际面板为准' },
  { brand: '快狸', slug: 'kuaili', clash: '特定条件', sr: '特定条件', selfClient: '见资料', note: '原资料记载第三方客户端存在一次性订阅条件' },
  { brand: '隐形人', slug: 'invisible', clash: '不支持', sr: '不支持', selfClient: '专属客户端', note: '原资料明确不提供第三方通用订阅' },
  { brand: '飞猫云', slug: 'flycat', clash: '未知', sr: '未知', selfClient: '专属客户端', note: '第三方订阅兼容性未确认' },
  { brand: 'Roxi', slug: 'roxi', clash: '待核实', sr: '待核实', selfClient: 'VIP 3台 / SVIP 5台', note: '设备数资料明确，协议与客户端待核实' },
]

const topHighlights = [
  { label: '机场品牌档案', value: `${siteConfig.buildStats.brandCount} 家`, href: '/brands/' },
  { label: '规范套餐记录', value: `${siteConfig.buildStats.normalizedPlanCount} 档`, href: '/plans/' },
  { label: '全平台客户端', value: `${siteConfig.buildStats.clientCount} 款`, href: '/clients/' },
  { label: 'AI 与免费资源', value: `${siteConfig.buildStats.aiToolCount + siteConfig.buildStats.freeResourceCount} 项`, href: '/toolkit/' },
  { label: '实测与证据图', value: `${siteConfig.buildStats.evidenceScreenshotCount} 张`, href: '/lab/' },
]
</script>

<template>
  <div class="jd-home">
    <!-- 1. Asymmetric Three-Column D-Interface Hero -->
    <section
      class="jd-hero-grid"
      :style="{
        '--glow-x': `${heroGlow.x}%`,
        '--glow-y': `${heroGlow.y}%`,
      }"
      @mousemove="onHeroPointerMove"
      @mouseleave="heroGlow.active = false"
    >
      <!-- Left Rail: 6 Device Platforms -->
      <aside class="jd-device-rail" aria-label="六大设备平台导航">
        <div class="jd-rail-head">
          <span class="jd-badge jd-badge-primary">D-Device</span>
          <span>设备端入口</span>
        </div>
        <div class="jd-rail-tabs" role="tablist">
          <button
            v-for="plat in platforms"
            :key="plat.id"
            role="tab"
            :aria-selected="activePlatformId === plat.id"
            class="jd-rail-tab"
            :class="{ active: activePlatformId === plat.id }"
            @click="activePlatformId = plat.id"
          >
            <span class="jd-rail-name">{{ plat.shortName }}</span>
            <span class="jd-rail-arch">{{ plat.architectures[0] }}</span>
          </button>
        </div>
        <div class="jd-rail-detail">
          <div class="jd-rail-detail-title">{{ activePlatform.name }} 代理要点</div>
          <p class="jd-rail-detail-desc">{{ activePlatform.summary }}</p>
          <div class="jd-rail-clients">
            <a
              v-for="cl in platformClients.slice(0, 4)"
              :key="cl.id"
              :href="`/clients/#${cl.id}`"
              class="jd-chip-link"
            >
              {{ cl.name }}
            </a>
          </div>
          <a :href="activePlatform.canonicalUrl" class="jd-rail-cta">
            进入 {{ activePlatform.shortName }} 专题 →
          </a>
        </div>
      </aside>

      <!-- Center: Original Brand Hero & Interactive Topology -->
      <div class="jd-hero-center">
        <div class="jd-hero-eyebrow">
          <span class="jd-badge jd-badge-accent">D-Interface · 多终端科技工作台</span>
          <span class="jd-concept-code">{{ siteConfig.concept }}</span>
        </div>
        <h1 class="jd-hero-h1">
          机场推荐与客户端使用指南：全平台设备兼容、套餐价格及网络连接研究
        </h1>
        <p class="jd-hero-slogan">{{ siteConfig.slogan }}</p>
        <p class="jd-hero-sub">
          拒绝无依据榜单与黑盒测速。机场端围绕「设备 → 操作系统 → 客户端 → 协议 → 品牌套餐 → 消费决策」构建可追溯的中文网络知识工作台。
        </p>

        <!-- SVG Topology Sketch (Illustration) -->
        <div class="jd-topo-box" aria-label="设备到服务连接路径原理示意">
          <svg viewBox="0 0 640 112" width="640" height="112" class="jd-topo-svg" role="img" aria-label="设备-客户端-线路-服务连接原理图">
            <rect x="6" y="20" width="118" height="68" rx="12" fill="#FFFFFF" stroke="#176B68" stroke-width="1.8" />
            <text x="65" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="#192D32">1. 终端设备</text>
            <text x="65" y="70" text-anchor="middle" font-size="11" fill="#52686B">{{ activePlatform.shortName }} / 路由</text>

            <path d="M124 54 H168" stroke="#176B68" stroke-width="2" stroke-dasharray="5 4" class="jd-flow-line" />
            <circle cx="146" cy="54" r="3" fill="#E4B45D" />

            <rect x="168" y="20" width="128" height="68" rx="12" fill="#FFFFFF" stroke="#176B68" stroke-width="1.8" />
            <text x="232" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="#192D32">2. 代理客户端</text>
            <text x="232" y="70" text-anchor="middle" font-size="11" fill="#52686B">Mihomo / sing-box</text>

            <path d="M296 54 H340" stroke="#176B68" stroke-width="2" stroke-dasharray="5 4" class="jd-flow-line" />
            <circle cx="318" cy="54" r="3" fill="#E4B45D" />

            <rect x="340" y="20" width="132" height="68" rx="12" fill="#E8F0ED" stroke="#176B68" stroke-width="1.8" />
            <text x="406" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="#192D32">3. 机场接入层</text>
            <text x="406" y="70" text-anchor="middle" font-size="11" fill="#52686B">IEPL / 中转 / 订阅</text>

            <path d="M472 54 H516" stroke="#E4B45D" stroke-width="2.2" stroke-dasharray="5 4" class="jd-flow-line" />
            <circle cx="494" cy="54" r="3" fill="#176B68" />

            <rect x="516" y="20" width="118" height="68" rx="12" fill="#101827" stroke="#334155" stroke-width="1.8" />
            <text x="575" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="#F1F5F9">4. 目标服务</text>
            <text x="575" y="70" text-anchor="middle" font-size="11" fill="#B3C0D1">AI / 科研 / 流媒体</text>
          </svg>
          <div class="jd-topo-caption">原理示意：实际链路表现受套餐权限、订阅格式、节点地区及目标平台账号规则共同影响。</div>
        </div>

        <!-- Quick Search + Primary CTAs -->
        <form class="jd-hero-search" @submit.prevent="submitHomeSearch">
          <input
            v-model="quickSearchQuery"
            type="search"
            placeholder="搜索机场品牌、客户端（Clash / Shadowrocket）、套餐价格或故障症状..."
            aria-label="全站快捷检索"
          />
          <button type="submit" class="jd-btn jd-btn-primary">站内检索</button>
        </form>

        <div class="jd-hero-actions">
          <a href="/recommend/" class="jd-btn jd-btn-primary">查看综合机场推荐</a>
          <a href="/compatibility/" class="jd-btn jd-btn-ghost">客户端兼容查询</a>
          <a href="/diagnostics/" class="jd-btn jd-btn-ghost">连接故障诊断</a>
          <a href="/compare/" class="jd-btn jd-btn-ghost">套餐与成本对比</a>
        </div>

        <div class="jd-stat-strip">
          <a v-for="st in topHighlights" :key="st.label" :href="st.href" class="jd-stat-item">
            <span class="jd-stat-val">{{ st.value }}</span>
            <span class="jd-stat-lbl">{{ st.label }}</span>
          </a>
        </div>
      </div>

      <!-- Right: Guangsuyun Flagship Spotlight -->
      <aside class="jd-flagship-card" aria-label="第一主推机场：光速云">
        <div class="jd-flagship-top">
          <div class="jd-brand-monogram" aria-hidden="true">光速</div>
          <div>
            <div class="jd-badge jd-badge-accent">第一商业主推 · 01</div>
            <h2 class="jd-flagship-name">{{ gsy.name }}</h2>
            <div class="jd-flagship-meta">资料记载 2020 年运营 · IEPL / IPLC · VLESS</div>
          </div>
        </div>

        <p class="jd-flagship-summary">
          提供自研客户端及 Clash / Shadowrocket 第三方订阅；套餐涵盖月付、年付及 147 元一次性流量包，全档位均在评测页完整收录。
        </p>

        <div class="jd-coupon-bar">
          <span>新人优惠码：<strong>{{ gsy.couponCode }}</strong></span>
          <span class="jd-coupon-note">适用条件以结账页为准</span>
        </div>

        <div class="jd-fixed-plans-head">
          <span>首页固定四档套餐</span>
          <span class="jd-badge jd-badge-neutral">月付 → 年付 → 一次性</span>
        </div>

        <div class="jd-fixed-plan-list">
          <div v-for="fp in fixedGsyPlans" :key="fp.id" class="jd-fixed-plan-row">
            <div>
              <div class="jd-fp-name">{{ fp.name }} <span class="jd-fp-cycle">{{ fp.cycle }}</span></div>
              <div class="jd-fp-note">{{ fp.note }}</div>
            </div>
            <div class="jd-fp-right">
              <div class="jd-fp-price">{{ fp.priceDisplay }}</div>
              <div class="jd-fp-traffic">{{ fp.trafficDisplay }}</div>
            </div>
          </div>
        </div>

        <div class="jd-flagship-actions">
          <a
            :href="gsy.affiliateUrl || '#'"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="jd-btn jd-btn-accent jd-full-btn"
          >
            前往光速云注册入口 ↗
          </a>
          <a href="/brands/guangsuyun" class="jd-btn jd-btn-ghost jd-full-btn">
            阅读光速云 S 级万字深评
          </a>
        </div>
        <p class="jd-micro-disclosure">
          含推广链接，通过链接注册可能为本站带来佣金；商业推荐位不影响客观价格榜与实测局限说明。
        </p>
      </aside>
    </section>

    <!-- 2. Seven Independent Projects Overview -->
    <section class="jd-section">
      <div class="jd-section-head">
        <div>
          <span class="jd-badge jd-badge-primary">核心工程</span>
          <h2>机场端七大独立工作台</h2>
        </div>
        <a href="/toolkit/" class="jd-more-link">查看全部工具与知识库 →</a>
      </div>
      <div class="jd-seven-grid">
        <a href="/devices/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Device</div>
          <h3>六大设备平台中心</h3>
          <p>覆盖 Windows、macOS、Android、iOS、Linux、OpenWrt 架构识别与系统权限规范。</p>
        </a>
        <a href="/clients/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Client</div>
          <h3>28 款客户端百科</h3>
          <p>完整导入 Clash Verge Rev、Shadowrocket、v2rayN、Mihomo 与 sing-box 官方入口。</p>
        </a>
        <a href="/compatibility/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Compatibility</div>
          <h3>真实兼容性核验</h3>
          <p>按系统、客户端与套餐查询真实兼容条件，区分专属客户端、条件支持与未知状态。</p>
        </a>
        <a href="/diagnostics/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Diagnostics</div>
          <h3>连接故障分步诊断</h3>
          <p>本地规则式排查节点超时、订阅导入失败、DNS 异常与 TUN 冲突，可导出脱敏清单。</p>
        </a>
        <a href="/lab/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Lab</div>
          <h3>实测证据与数据图</h3>
          <p>归档 23 张原始测试与解锁截图、光速云历史数据与 12 类可读研究图表。</p>
        </a>
        <a href="/compare/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Compare</div>
          <h3>消费对比与成本计算</h3>
          <p>多品牌对照、月付/年付折算与一次性流量每 GB 成本核算，严守未知不计算原则。</p>
        </a>
        <a href="/ai/" class="jd-card jd-eng-card">
          <div class="jd-eng-code">D-Toolkit</div>
          <h3>AI 与免费资源库</h3>
          <p>收录 45 款 AI 工具使用条件与 48 项免费开源工具、测速与建站资源。</p>
        </a>
      </div>
    </section>

    <!-- 3. 15 Featured Commercial Recommendations + 34 Brands Overview -->
    <section class="jd-section">
      <div class="jd-section-head">
        <div>
          <span class="jd-badge jd-badge-accent">商业推荐索引</span>
          <h2>重点商业推荐品牌（前 15 家展示序）与全库 34 家档案</h2>
        </div>
        <div class="jd-head-links">
          <a href="/recommend/" class="jd-more-link">综合推荐说明 →</a>
          <a href="/brands/" class="jd-more-link">查看全部 34 家 →</a>
        </div>
      </div>
      <DisclosureBadge />
      <div class="jd-brand-grid">
        <article v-for="b in featured15" :key="b.id" class="jd-card jd-brand-tile">
          <div class="jd-bt-top">
            <span class="jd-bt-rank">#{{ String(b.rank).padStart(2, '0') }}</span>
            <span class="jd-badge" :class="b.rank === 1 ? 'jd-badge-accent' : 'jd-badge-neutral'">
              {{ b.tierLabel }}
            </span>
          </div>
          <h3>
            <a :href="b.canonicalUrl">{{ b.name }}</a>
          </h3>
          <p class="jd-bt-focus">{{ b.researchFocus }}</p>
          <div class="jd-bt-tags">
            <span v-for="r in b.routes.slice(0, 2)" :key="r" class="jd-mini-tag">{{ r }}</span>
            <span v-for="p in b.protocols.slice(0, 2)" :key="p" class="jd-mini-tag">{{ p }}</span>
            <span class="jd-mini-tag">{{ b.planCount }} 档记录</span>
          </div>
          <div class="jd-bt-actions">
            <a :href="b.canonicalUrl" class="jd-link-primary">查看档案评测</a>
            <a
              v-if="b.affiliateUrl"
              :href="b.affiliateUrl"
              target="_blank"
              rel="nofollow sponsored noopener"
              class="jd-link-ext"
            >
              官网入口 ↗
            </a>
          </div>
        </article>
      </div>
    </section>

    <!-- 4. Client Compatibility Matrix Preview + Plans Breakdown -->
    <section class="jd-section jd-two-col">
      <div class="jd-card">
        <div class="jd-section-head-compact">
          <h3>客户端与订阅兼容性精选核查</h3>
          <a href="/compatibility/">打开完整矩阵 →</a>
        </div>
        <p class="jd-muted-p">
          客户端支持 VLESS 或 Clash 协议，不代表机场任意套餐均提供通用第三方订阅。下表展示典型核查差异：
        </p>
        <div class="jd-scroll-x">
          <table class="jd-compact-table">
            <thead>
              <tr>
                <th>品牌</th>
                <th>Clash</th>
                <th>Shadowrocket</th>
                <th>客户端方式</th>
                <th>条件说明</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in compatPreviewRows" :key="row.slug">
                <td><a :href="`/brands/${row.slug}`">{{ row.brand }}</a></td>
                <td>{{ row.clash }}</td>
                <td>{{ row.sr }}</td>
                <td>{{ row.selfClient }}</td>
                <td>{{ row.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="jd-card">
        <div class="jd-section-head-compact">
          <h3>按付款周期浏览套餐研究</h3>
          <a href="/plans/ranking">分周期排行榜 →</a>
        </div>
        <div class="jd-cycle-pills">
          <button class="jd-pill-btn" :class="{ active: activePlanFocus === 'all' }" @click="activePlanFocus = 'all'">全周期视角</button>
          <button class="jd-pill-btn" :class="{ active: activePlanFocus === 'monthly' }" @click="activePlanFocus = 'monthly'">月付套餐</button>
          <button class="jd-pill-btn" :class="{ active: activePlanFocus === 'yearly' }" @click="activePlanFocus = 'yearly'">年付折算</button>
          <button class="jd-pill-btn" :class="{ active: activePlanFocus === 'one_time' }" @click="activePlanFocus = 'one_time'">一次性流量</button>
        </div>
        <div v-if="activePlanFocus === 'all' || activePlanFocus === 'monthly'" class="jd-cycle-note">
          <strong>月付周期：</strong>适合先验证线路稳定性与客户端兼容度；例如光速云极速版 ¥25/月（168GB/月）、快狸月付 ¥15 起。
          <a href="/plans/">浏览全部月付档案 →</a>
        </div>
        <div v-if="activePlanFocus === 'all' || activePlanFocus === 'yearly'" class="jd-cycle-note">
          <strong>年付周期：</strong>区分「已知实际年付总价（如光速云轻量版 ¥99/年）」与「仅提供月折算价且总价待核实（如大佬云/闪电鼠等）」。
          <a href="/plans/yearly">年付机场研究 →</a>
        </div>
        <div v-if="activePlanFocus === 'all' || activePlanFocus === 'one_time'" class="jd-cycle-note">
          <strong>一次性流量：</strong>不限时总额度（如光速云 147 元 247GB）适合低频备用，但“不过期”不等于服务永久运营承诺。
          <a href="/plans/one-time">一次性流量指南 →</a>
        </div>
      </div>
    </section>

    <!-- 5. D-Lab Preview & Knowledge Clusters -->
    <section class="jd-section jd-lab-box">
      <div class="jd-section-head">
        <div>
          <span class="jd-badge jd-badge-accent">D-Lab · 证据与实测档案</span>
          <h2 style="color: #FFFFFF; border-top: none; padding-top: 0; margin-top: 8px;">真实测速批次与证据完整性治理</h2>
        </div>
        <a href="/lab/" style="color: #54C6A0; font-weight: 600; text-decoration: none;">进入 D-Lab 实验室 →</a>
      </div>
      <div class="jd-lab-grid">
        <div class="jd-lab-stat">
          <div class="jd-lab-num">16 张 PNG</div>
          <div class="jd-lab-lbl">2026-08-11 节点测速实测批次</div>
          <p>保留原始 MAI-TEST-BOT / 喵速截图、0B 与高延迟异常节点及单日快照局限，不以此直接制作主观速度冠军榜。</p>
        </div>
        <div class="jd-lab-stat">
          <div class="jd-lab-num">5 张 08-19 截图</div>
          <div class="jd-lab-lbl">光速云文件夹测试与解锁图</div>
          <p>前 3 张 62 节点 SS 与主推资料节点高度吻合；后 2 张 70 节点 Vless/AnyTLS 明确标注“图面未印品牌名/不同节点集，待核验”。</p>
        </div>
        <div class="jd-lab-stat">
          <div class="jd-lab-num">2 张 07-18 截图</div>
          <div class="jd-lab-lbl">无忧链接 Vless 速度与流媒体记录</div>
          <p>记录 50 节点 Vless 订阅速度与 YouTube/Netflix/Disney+ 基础测试，按原始文件名归档并标注局限。</p>
        </div>
      </div>
      <div class="jd-watermark">机场端 JichangD · jichangd.homes</div>
    </section>

    <!-- 6. Tutorials, AI Tools, Free Resources & Risk Center -->
    <section class="jd-section jd-four-grid">
      <a href="/clients/clash-verge-rev" class="jd-card jd-hub-link">
        <span class="jd-badge jd-badge-primary">客户端教程</span>
        <h3>Clash 与 Mihomo 家族指南</h3>
        <p>理清 Clash Verge Rev、FlClash、Clash Mi 与 Mihomo 内核关系、规则分流与 TUN 模式。</p>
      </a>
      <a href="/clients/shadowrocket" class="jd-card jd-hub-link">
        <span class="jd-badge jd-badge-primary">iOS 生态</span>
        <h3>Shadowrocket 合规选购与配置</h3>
        <p>坚持官方 App Store 获取渠道，对比 Stash、Quantumult X 与 Surge 5 授权差异。</p>
      </a>
      <a href="/ai/" class="jd-card jd-hub-link">
        <span class="jd-badge jd-badge-accent">45 款档案</span>
        <h3>AI 工具与连接条件库</h3>
        <p>覆盖 ChatGPT、Claude、Gemini、Codex、Cursor 等官方入口、额度边界与网络排查。</p>
      </a>
      <a href="/resources/" class="jd-card jd-hub-link">
        <span class="jd-badge jd-badge-neutral">48 项资源</span>
        <h3>免费资源与测速检测工具</h3>
        <p>汇总 Cloudflare Speed Test、FAST.com、GSC、VitePress 与开源桌面工具的授权与用法。</p>
      </a>
    </section>
  </div>
</template>

<style scoped>
.jd-home {
  max-width: 1380px;
  margin: 0 auto;
  padding: 20px 20px 10px;
}

.jd-hero-grid {
  position: relative;
  display: grid;
  grid-template-columns: 270px minmax(0, 1fr) 355px;
  gap: 20px;
  align-items: start;
  padding: 22px;
  border-radius: 20px;
  border: 1px solid var(--jd-border);
  background:
    radial-gradient(640px circle at var(--glow-x, 50%) var(--glow-y, 40%), rgba(23, 107, 104, 0.08), transparent 65%),
    linear-gradient(180deg, #FFFFFF 0%, #F4F8F6 100%);
}

.jd-device-rail,
.jd-flagship-card {
  background: var(--jd-bg-surface);
  border: 1px solid var(--jd-border);
  border-radius: 16px;
  padding: 16px;
}

.jd-rail-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.85rem;
  font-weight: 700;
  margin-bottom: 10px;
}

.jd-rail-tabs {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.jd-rail-tab {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  text-align: left;
  padding: 9px 11px;
  border-radius: 10px;
  border: 1px solid transparent;
  background: var(--jd-bg-page);
  cursor: pointer;
  transition: all 140ms ease;
}
.jd-rail-tab:hover {
  border-color: #A8CAC5;
}
.jd-rail-tab.active {
  background: var(--jd-primary);
  color: #FFFFFF;
}
.jd-rail-name {
  font-weight: 700;
  font-size: 0.9rem;
}
.jd-rail-arch {
  font-size: 0.72rem;
  opacity: 0.8;
  font-family: var(--vp-font-family-mono);
}

.jd-rail-detail {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed var(--jd-border);
}
.jd-rail-detail-title {
  font-weight: 700;
  font-size: 0.88rem;
  margin-bottom: 4px;
}
.jd-rail-detail-desc {
  font-size: 0.8rem;
  color: var(--jd-text-muted);
  line-height: 1.5;
  margin: 0 0 10px;
}
.jd-rail-clients {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 10px;
}
.jd-chip-link {
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--jd-bg-soft);
  color: var(--jd-primary);
  text-decoration: none;
  font-weight: 600;
}
.jd-rail-cta {
  display: inline-block;
  font-size: 0.84rem;
  font-weight: 700;
  color: var(--jd-primary);
  text-decoration: none;
}

.jd-hero-center {
  padding: 4px 6px;
}
.jd-hero-eyebrow {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}
.jd-concept-code {
  font-family: var(--vp-font-family-mono);
  font-size: 0.76rem;
  color: var(--jd-text-muted);
  letter-spacing: 0.04em;
}
.jd-hero-h1 {
  font-size: clamp(1.55rem, 2.3vw, 2.15rem);
  line-height: 1.26;
  font-weight: 800;
  color: var(--jd-text);
  margin: 0 0 10px;
}
.jd-hero-slogan {
  font-size: 1.04rem;
  font-weight: 700;
  color: var(--jd-primary);
  margin: 0 0 8px;
}
.jd-hero-sub {
  font-size: 0.94rem;
  color: var(--jd-text-muted);
  line-height: 1.65;
  margin: 0 0 14px;
}

.jd-topo-box {
  background: var(--jd-bg-surface);
  border: 1px solid var(--jd-border);
  border-radius: 14px;
  padding: 10px 12px;
  margin-bottom: 14px;
}
.jd-topo-svg {
  width: 100%;
  height: auto;
  display: block;
}
.jd-flow-line {
  animation: jd-dash 1.8s linear infinite;
}
@keyframes jd-dash {
  to {
    stroke-dashoffset: -18;
  }
}
.jd-topo-caption {
  font-size: 0.75rem;
  color: var(--jd-text-muted);
  margin-top: 4px;
}

.jd-hero-search {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.jd-hero-search input {
  flex: 1;
  min-width: 0;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--jd-border);
  background: #FFFFFF;
  color: var(--jd-text);
  font-size: 0.9rem;
}
.jd-hero-search input:focus {
  outline: 2px solid rgba(23, 107, 104, 0.28);
  border-color: var(--jd-primary);
}

.jd-hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}

.jd-stat-strip {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}
.jd-stat-item {
  background: #FFFFFF;
  border: 1px solid var(--jd-border);
  border-radius: 10px;
  padding: 8px 10px;
  text-decoration: none;
  display: flex;
  flex-direction: column;
}
.jd-stat-val {
  font-size: 1rem;
  font-weight: 800;
  color: var(--jd-primary);
}
.jd-stat-lbl {
  font-size: 0.74rem;
  color: var(--jd-text-muted);
}

.jd-flagship-top {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}
.jd-brand-monogram {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: linear-gradient(135deg, #176B68, #192D32);
  color: #E4B45D;
  font-weight: 800;
  font-size: 0.95rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.jd-flagship-name {
  margin: 2px 0;
  font-size: 1.25rem;
  font-weight: 800;
  border: none;
  padding: 0;
}
.jd-flagship-meta {
  font-size: 0.76rem;
  color: var(--jd-text-muted);
}
.jd-flagship-summary {
  font-size: 0.84rem;
  color: var(--jd-text-muted);
  line-height: 1.55;
  margin: 0 0 10px;
}
.jd-coupon-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #FEF8EC;
  border: 1px solid #F3DCA8;
  border-radius: 9px;
  padding: 7px 10px;
  font-size: 0.82rem;
  margin-bottom: 10px;
}
.jd-coupon-note {
  font-size: 0.72rem;
  color: #7C550E;
}
.jd-fixed-plans-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.82rem;
  font-weight: 700;
  margin-bottom: 8px;
}
.jd-fixed-plan-list {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-bottom: 12px;
}
.jd-fixed-plan-row {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 10px;
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
}
.jd-fp-name {
  font-size: 0.86rem;
  font-weight: 700;
}
.jd-fp-cycle {
  font-size: 0.72rem;
  color: var(--jd-primary);
  font-weight: 600;
}
.jd-fp-note {
  font-size: 0.72rem;
  color: var(--jd-text-muted);
  line-height: 1.35;
}
.jd-fp-right {
  text-align: right;
  flex-shrink: 0;
}
.jd-fp-price {
  font-size: 0.9rem;
  font-weight: 800;
  color: var(--jd-primary);
}
.jd-fp-traffic {
  font-size: 0.74rem;
  color: var(--jd-text-muted);
}
.jd-flagship-actions {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.jd-full-btn {
  width: 100%;
}
.jd-micro-disclosure {
  font-size: 0.72rem;
  color: var(--jd-text-muted);
  margin: 8px 0 0;
  line-height: 1.45;
}

.jd-section {
  margin-top: 38px;
}
.jd-section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}
.jd-section-head h2 {
  margin: 6px 0 0;
  font-size: 1.38rem;
  font-weight: 800;
  border: none;
  padding: 0;
}
.jd-head-links {
  display: flex;
  gap: 14px;
}
.jd-more-link {
  color: var(--jd-primary);
  font-weight: 700;
  font-size: 0.9rem;
  text-decoration: none;
}

.jd-seven-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}
.jd-eng-card {
  text-decoration: none;
  color: inherit;
}
.jd-eng-code {
  font-family: var(--vp-font-family-mono);
  font-size: 0.76rem;
  font-weight: 700;
  color: var(--jd-primary);
  margin-bottom: 4px;
}
.jd-eng-card h3 {
  margin: 0 0 6px;
  font-size: 1rem;
  font-weight: 700;
}
.jd-eng-card p {
  margin: 0;
  font-size: 0.84rem;
  color: var(--jd-text-muted);
  line-height: 1.5;
}

.jd-brand-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 12px;
}
.jd-brand-tile h3 {
  margin: 8px 0 4px;
  font-size: 1.06rem;
}
.jd-brand-tile h3 a {
  color: var(--jd-text);
  text-decoration: none;
}
.jd-brand-tile h3 a:hover {
  color: var(--jd-primary);
}
.jd-bt-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.jd-bt-rank {
  font-family: var(--vp-font-family-mono);
  font-weight: 800;
  color: var(--jd-primary);
}
.jd-bt-focus {
  font-size: 0.84rem;
  color: var(--jd-text-muted);
  margin: 0 0 10px;
  line-height: 1.45;
}
.jd-bt-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 12px;
}
.jd-mini-tag {
  font-size: 0.74rem;
  padding: 2px 7px;
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
  border-radius: 6px;
  color: var(--jd-text-muted);
}
.jd-bt-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 8px;
  border-top: 1px dashed var(--jd-border);
  font-size: 0.84rem;
  font-weight: 600;
}
.jd-link-primary {
  color: var(--jd-primary);
  text-decoration: none;
}
.jd-link-ext {
  color: var(--jd-accent-deep);
  text-decoration: none;
}

.jd-two-col {
  display: grid;
  grid-template-columns: 1.25fr 1fr;
  gap: 16px;
}
.jd-section-head-compact {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.jd-section-head-compact h3 {
  margin: 0;
  font-size: 1.08rem;
}
.jd-section-head-compact a {
  font-size: 0.84rem;
  font-weight: 700;
  color: var(--jd-primary);
  text-decoration: none;
}
.jd-muted-p {
  font-size: 0.85rem;
  color: var(--jd-text-muted);
  margin: 0 0 10px;
}
.jd-compact-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}
.jd-compact-table th,
.jd-compact-table td {
  border: 1px solid var(--jd-border);
  padding: 7px 9px;
  text-align: left;
}
.jd-compact-table th {
  background: var(--jd-bg-soft);
}
.jd-cycle-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}
.jd-pill-btn {
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid var(--jd-border);
  background: var(--jd-bg-page);
  font-size: 0.8rem;
  font-weight: 600;
  cursor: pointer;
}
.jd-pill-btn.active {
  background: var(--jd-primary);
  color: #FFFFFF;
  border-color: var(--jd-primary);
}
.jd-cycle-note {
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--jd-bg-page);
  border: 1px solid var(--jd-border);
  font-size: 0.84rem;
  line-height: 1.55;
  margin-bottom: 8px;
}
.jd-cycle-note a {
  display: inline-block;
  margin-left: 6px;
  color: var(--jd-primary);
  font-weight: 700;
}

.jd-lab-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}
.jd-lab-stat {
  background: var(--jd-lab-panel);
  border: 1px solid var(--jd-lab-border);
  border-radius: 12px;
  padding: 16px;
}
.jd-lab-num {
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--jd-lab-ok);
}
.jd-lab-lbl {
  font-weight: 700;
  margin: 4px 0 6px;
}
.jd-lab-stat p {
  font-size: 0.83rem;
  color: var(--jd-lab-muted);
  margin: 0;
  line-height: 1.55;
}

.jd-four-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}
.jd-hub-link {
  text-decoration: none;
  color: inherit;
}
.jd-hub-link h3 {
  margin: 8px 0 6px;
  font-size: 1rem;
}
.jd-hub-link p {
  margin: 0;
  font-size: 0.83rem;
  color: var(--jd-text-muted);
  line-height: 1.5;
}

@media (max-width: 1180px) {
  .jd-hero-grid {
    grid-template-columns: 240px minmax(0, 1fr);
  }
  .jd-flagship-card {
    grid-column: 1 / -1;
  }
  .jd-seven-grid,
  .jd-four-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 820px) {
  .jd-hero-grid {
    grid-template-columns: 1fr;
    padding: 14px;
  }
  .jd-rail-tabs {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .jd-stat-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .jd-brand-grid,
  .jd-two-col,
  .jd-lab-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 520px) {
  .jd-seven-grid,
  .jd-four-grid,
  .jd-rail-tabs {
    grid-template-columns: 1fr;
  }
  .jd-hero-search {
    flex-direction: column;
  }
}
</style>
