import { defineConfig, type HeadConfig } from 'vitepress'

const isIndexable = process.env.INDEXABLE !== 'false'
const SITE_URL = 'https://jichangd.homes'

const verificationMetas: HeadConfig[] = []
if (process.env.GOOGLE_SITE_VERIFICATION) {
  verificationMetas.push(['meta', { name: 'google-site-verification', content: process.env.GOOGLE_SITE_VERIFICATION }])
}
if (process.env.BING_SITE_VERIFICATION) {
  verificationMetas.push(['meta', { name: 'msvalidate.01', content: process.env.BING_SITE_VERIFICATION }])
}
if (process.env.BAIDU_SITE_VERIFICATION) {
  verificationMetas.push(['meta', { name: 'baidu-site-verification', content: process.env.BAIDU_SITE_VERIFICATION }])
}
if (process.env.SHENMA_SITE_VERIFICATION) {
  verificationMetas.push(['meta', { name: 'shenma-site-verification', content: process.env.SHENMA_SITE_VERIFICATION }])
}

export default defineConfig({
  lang: 'zh-CN',
  title: '机场端 JichangD',
  titleTemplate: ':title｜机场端 JichangD',
  description:
    '机场端提供机场推荐、品牌深度评测、套餐价格比较、Windows及手机客户端知识、订阅兼容性查询、网络故障诊断、AI工具及免费资源分享。',
  cleanUrls: true,
  lastUpdated: false,
  appearance: false,
  vite: {
    build: {
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes('data/brands.json')) return 'data-brands'
            if (id.includes('data/plans.json')) return 'data-plans'
            if (id.includes('data/clients.json')) return 'data-clients'
            if (id.includes('data/ai-tools.json')) return 'data-ai'
            if (id.includes('data/resources.json')) return 'data-resources'
            if (id.includes('data/')) return 'data-core'
          },
        },
      },
    },
  },
  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#176B68' }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:site_name', content: '机场端 JichangD' }],
    ['meta', { property: 'og:image', content: `${SITE_URL}/og-cover.png` }],
    ['meta', { property: 'og:image:width', content: '1200' }],
    ['meta', { property: 'og:image:height', content: '630' }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
    ['meta', { name: 'twitter:image', content: `${SITE_URL}/og-cover.png` }],
    ...verificationMetas,
  ],
  transformHead({ pageData }) {
    const heads: HeadConfig[] = []
    const isIndex = /(^|\/)index\.md$/.test(pageData.relativePath)
    const rel = pageData.relativePath
      .replace(/(^|\/)index\.md$/, '$1')
      .replace(/\.md$/, '')
      .replace(/\/+$/, '')
    const pathUrl = rel === '' ? '/' : isIndex ? `/${rel}/` : `/${rel}`
    const canonical = `${SITE_URL}${pathUrl}`

    const pageTitle = pageData.title || '机场端 JichangD'
    const pageDesc =
      pageData.description ||
      '中文机场推荐与全平台网络连接知识门户。从每一台设备，连接更广阔的世界。'
    heads.push(['link', { rel: 'canonical', href: canonical }])
    heads.push(['meta', { property: 'og:url', content: canonical }])
    heads.push(['meta', { property: 'og:title', content: pageTitle }])
    heads.push(['meta', { property: 'og:description', content: pageDesc }])
    heads.push(['meta', { name: 'twitter:title', content: pageTitle }])
    heads.push(['meta', { name: 'twitter:description', content: pageDesc }])

    const is404 = pageData.relativePath === '404.md'
    const isNoindex = pageData.frontmatter?.noindex === true
    const robotsContent = !isIndexable || is404 || isNoindex ? 'noindex, nofollow' : 'index, follow'
    heads.push(['meta', { name: 'robots', content: robotsContent }])

    const ldObjects: Record<string, unknown>[] = []
    if (pathUrl === '/') {
      ldObjects.push({
        '@context': 'https://schema.org',
        '@type': 'Organization',
        name: '机场端 JichangD',
        url: SITE_URL,
        logo: `${SITE_URL}/logo.svg`,
        sameAs: ['https://t.me/XXFF555333'],
      })
      ldObjects.push({
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: '机场端 JichangD',
        url: SITE_URL,
        inLanguage: 'zh-CN',
        potentialAction: {
          '@type': 'SearchAction',
          target: `${SITE_URL}/search/?q={search_term_string}`,
          'query-input': 'required name=search_term_string',
        },
      })
    } else if (!is404) {
      const schemaType = (pageData.frontmatter?.schemaType as string) || 'TechArticle'
      const authorEntity = {
        '@type': 'Organization',
        name: '机场端研究与编辑团队',
        url: `${SITE_URL}/editorial-policy/`,
      }
      const publisherEntity = {
        '@type': 'Organization',
        name: '机场端 JichangD',
        url: SITE_URL,
        logo: {
          '@type': 'ImageObject',
          url: `${SITE_URL}/logo.svg`,
        },
      }
      const datePublished = (pageData.frontmatter?.date as string) || '2026-12-10'
      const dateModified = (pageData.frontmatter?.updated as string) || '2026-12-10'

      if (schemaType === 'WebApplication') {
        ldObjects.push({
          '@context': 'https://schema.org',
          '@type': 'WebApplication',
          name: pageData.title,
          description: pageData.description,
          url: canonical,
          inLanguage: 'zh-CN',
          applicationCategory: 'UtilitiesApplication',
          operatingSystem: 'Web, Windows, macOS, Android, iOS, Linux',
          offers: {
            '@type': 'Offer',
            price: '0',
            priceCurrency: 'CNY',
          },
          author: authorEntity,
          publisher: publisherEntity,
          datePublished,
          dateModified,
        })
      } else if (schemaType === 'Dataset') {
        ldObjects.push({
          '@context': 'https://schema.org',
          '@type': 'Dataset',
          name: pageData.title,
          description: pageData.description,
          url: canonical,
          inLanguage: 'zh-CN',
          creator: {
            '@type': 'Organization',
            name: '机场端研究与编辑团队',
            url: `${SITE_URL}/methodology/`,
          },
          publisher: publisherEntity,
          license: `${SITE_URL}/terms/`,
          datePublished,
          dateModified,
        })
      } else if (schemaType === 'WebPage' || schemaType === 'CollectionPage') {
        ldObjects.push({
          '@context': 'https://schema.org',
          '@type': schemaType,
          name: pageData.title,
          description: pageData.description,
          url: canonical,
          mainEntityOfPage: canonical,
          inLanguage: 'zh-CN',
          publisher: publisherEntity,
        })
      } else {
        ldObjects.push({
          '@context': 'https://schema.org',
          '@type': schemaType,
          headline: pageData.title,
          name: pageData.title,
          description: pageData.description,
          url: canonical,
          mainEntityOfPage: canonical,
          inLanguage: 'zh-CN',
          datePublished,
          dateModified,
          author: authorEntity,
          publisher: publisherEntity,
        })
      }

      const dirLabels: Record<string, string> = {
        recommend: '机场推荐',
        devices: '设备中心',
        clients: '客户端',
        brands: '品牌评测',
        plans: '套餐价格',
        diagnostics: '连接诊断',
        network: '网络知识',
        toolkit: '工具资源',
        ai: 'AI 工具库',
        resources: '免费资源',
        compare: '消费对比',
        compatibility: '兼容性查询',
        lab: '数据实验室',
        evidence: '事实证据',
        intel: '风险情报',
        offers: '机场转达',
        reviews: '评测聚合',
        search: '全站搜索',
        about: '关于机场端',
        methodology: '评测方法',
        'editorial-policy': '编辑原则',
        disclosure: '商业披露',
        privacy: '隐私政策',
        terms: '使用条款',
        contact: '联系方式',
        changelog: '更新记录',
        sitemap: '网站地图',
      }
      const parts = pathUrl.split('/').filter(Boolean)
      const breadcrumbItems = [
        { '@type': 'ListItem', position: 1, name: '首页', item: `${SITE_URL}/` },
        ...parts.map((seg, idx) => {
          const isLast = idx === parts.length - 1
          return {
            '@type': 'ListItem',
            position: idx + 2,
            name: isLast ? pageData.title : (dirLabels[seg] || seg),
            item: isLast ? canonical : `${SITE_URL}/${parts.slice(0, idx + 1).join('/')}/`,
          }
        }),
      ]
      ldObjects.push({
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement: breadcrumbItems,
      })

      const faqList = pageData.frontmatter?.faqSchema as Array<{ q: string; a: string }> | undefined
      if (Array.isArray(faqList) && faqList.length > 0) {
        ldObjects.push({
          '@context': 'https://schema.org',
          '@type': 'FAQPage',
          mainEntity: faqList.map((item) => ({
            '@type': 'Question',
            name: item.q,
            acceptedAnswer: {
              '@type': 'Answer',
              text: item.a,
            },
          })),
        })
      }
    }

    for (const obj of ldObjects) {
      heads.push(['script', { type: 'application/ld+json' }, JSON.stringify(obj)])
    }
    return heads
  },
  themeConfig: {
    logo: { src: '/logo.svg', alt: '机场端 JichangD' },
    siteTitle: '机场端 JichangD',
    outline: { level: [2, 3], label: '本页目录' },
    docFooter: { prev: '上一篇', next: '下一篇' },
    sidebarMenuLabel: '栏目导航',
    returnToTopLabel: '回到顶部',
    nav: [
      {
        text: '机场推荐',
        activeMatch: '^/recommend/',
        items: [
          { text: '综合机场推荐总览', link: '/recommend/' },
          { text: '机场商业与资料榜单', link: '/recommend/ranking' },
          { text: '低预算与年付入门', link: '/recommend/budget' },
          { text: 'IEPL / IPLC 专线专题', link: '/recommend/iepl-iplc' },
          { text: 'Clash 兼容机场研究', link: '/recommend/clash-compatible' },
          { text: 'VPN 与机场区别', link: '/recommend/vpn-vs-airport' },
          { text: '免费机场风险研究', link: '/recommend/free-airport-risks' },
        ],
      },
      {
        text: '设备中心',
        activeMatch: '^/devices/',
        items: [
          { text: '六大设备平台总览', link: '/devices/' },
          { text: 'Windows 代理指南', link: '/devices/windows' },
          { text: 'macOS 代理指南', link: '/devices/macos' },
          { text: 'Android 代理指南', link: '/devices/android' },
          { text: 'iPhone / iPad 指南', link: '/devices/ios' },
          { text: 'Linux 代理指南', link: '/devices/linux' },
          { text: 'OpenWrt 软路由指南', link: '/devices/openwrt' },
        ],
      },
      {
        text: '客户端',
        activeMatch: '^/clients/',
        items: [
          { text: '28 款客户端完整知识库', link: '/clients/' },
          { text: 'Clash Verge Rev 指南', link: '/clients/clash-verge-rev' },
          { text: 'Shadowrocket 小火箭指南', link: '/clients/shadowrocket' },
          { text: 'v2rayN 安装与多核心', link: '/clients/v2rayn' },
          { text: 'Clash 与 Mihomo 演变', link: '/clients/mihomo-and-clash' },
          { text: '订阅导入与格式解析', link: '/clients/subscription-guide' },
        ],
      },
      {
        text: '品牌评测',
        activeMatch: '^/(brands|reviews)/',
        items: [
          { text: '34 家机场品牌全库', link: '/brands/' },
          { text: '光速云旗舰深评（第一主推）', link: '/brands/guangsuyun' },
          { text: '暮光加速档案评测', link: '/brands/twilight' },
          { text: '飞猫云档案评测', link: '/brands/flycat' },
          { text: 'Roxi 档案评测', link: '/brands/roxi' },
          { text: '品牌评测与证据聚合', link: '/reviews/' },
        ],
      },
      {
        text: '套餐价格',
        activeMatch: '^/(plans|offers)/',
        items: [
          { text: '全站套餐价格数据库', link: '/plans/' },
          { text: '分周期价格排行榜', link: '/plans/ranking' },
          { text: '年付机场与折算研究', link: '/plans/yearly' },
          { text: '不限时一次性套餐', link: '/plans/one-time' },
          { text: '成本计算口径说明', link: '/plans/calculator-guide' },
          { text: '机场优惠与转达入口', link: '/offers/' },
        ],
      },
      {
        text: '连接诊断',
        activeMatch: '^/diagnostics/',
        items: [
          { text: 'D-Diagnostics 诊断工作台', link: '/diagnostics/' },
          { text: '节点超时与失联排查', link: '/diagnostics/node-timeout' },
          { text: '订阅导入与更新失败', link: '/diagnostics/subscription-failed' },
          { text: '系统代理与 TUN 差异', link: '/diagnostics/system-proxy-vs-tun' },
        ],
      },
      {
        text: '网络知识',
        activeMatch: '^/(network|lab|evidence|intel)/',
        items: [
          { text: '网络技术百科总览', link: '/network/' },
          { text: 'IEPL / IPLC / BGP 线路', link: '/network/lines-iepl-iplc-bgp' },
          { text: 'VLESS / Trojan / SS / Hy2', link: '/network/protocols-vless-trojan-ss-hy2' },
          { text: '节点地区与 IP 属性解析', link: '/network/ip-types-and-regions' },
          { text: '测速指标与晚高峰口径', link: '/network/speedtest-metrics' },
          { text: 'D-Lab 数据实验室', link: '/lab/' },
          { text: '事实证据中心', link: '/evidence/' },
          { text: '消费风险情报', link: '/intel/' },
        ],
      },
      {
        text: '工具资源',
        activeMatch: '^/(toolkit|compare|compatibility|ai|resources|search)/',
        items: [
          { text: 'D-Toolkit 工具资源中心', link: '/toolkit/' },
          { text: 'D-Compare 多品牌对比与计算', link: '/compare/' },
          { text: 'D-Compatibility 兼容性矩阵', link: '/compatibility/' },
          { text: 'AI 工具知识库（45 款）', link: '/ai/' },
          { text: '免费资源分享库（48 项）', link: '/resources/' },
          { text: '全站检索中心', link: '/search/' },
        ],
      },
    ],
    sidebar: {
      '/recommend/': [
        {
          text: '机场推荐与选型',
          items: [
            { text: '综合推荐总览', link: '/recommend/' },
            { text: '商业推荐与资料榜单', link: '/recommend/ranking' },
            { text: '低预算与年付研究', link: '/recommend/budget' },
            { text: 'IEPL / IPLC 专线专题', link: '/recommend/iepl-iplc' },
            { text: 'Clash 兼容机场研究', link: '/recommend/clash-compatible' },
            { text: 'VPN 与机场区别', link: '/recommend/vpn-vs-airport' },
            { text: '免费机场风险解析', link: '/recommend/free-airport-risks' },
          ],
        },
      ],
      '/devices/': [
        {
          text: 'D-Device 六大设备中心',
          items: [
            { text: '全平台设备总览', link: '/devices/' },
            { text: 'Windows 设备专题', link: '/devices/windows' },
            { text: 'macOS 设备专题', link: '/devices/macos' },
            { text: 'Android 设备专题', link: '/devices/android' },
            { text: 'iPhone / iPad 专题', link: '/devices/ios' },
            { text: 'Linux 设备专题', link: '/devices/linux' },
            { text: 'OpenWrt 软路由专题', link: '/devices/openwrt' },
          ],
        },
      ],
      '/clients/': [
        {
          text: 'D-Client 客户端知识库',
          items: [
            { text: '28 款客户端完整百科', link: '/clients/' },
            { text: 'Clash Verge Rev', link: '/clients/clash-verge-rev' },
            { text: 'Shadowrocket (iOS)', link: '/clients/shadowrocket' },
            { text: 'v2rayN (Windows)', link: '/clients/v2rayn' },
            { text: 'Clash 与 Mihomo 演变', link: '/clients/mihomo-and-clash' },
            { text: '订阅格式与导入教程', link: '/clients/subscription-guide' },
          ],
        },
      ],
      '/plans/': [
        {
          text: '套餐价格数据库',
          items: [
            { text: '全部套餐数据库', link: '/plans/' },
            { text: '分周期价格排行榜', link: '/plans/ranking' },
            { text: '年付机场研究', link: '/plans/yearly' },
            { text: '不限时一次性流量', link: '/plans/one-time' },
            { text: '消费计算公式与口径', link: '/plans/calculator-guide' },
          ],
        },
      ],
      '/diagnostics/': [
        {
          text: 'D-Diagnostics 连接诊断',
          items: [
            { text: '交互式故障诊断工作台', link: '/diagnostics/' },
            { text: '节点超时与无法连通', link: '/diagnostics/node-timeout' },
            { text: '订阅导入与更新失败', link: '/diagnostics/subscription-failed' },
            { text: '系统代理与 TUN 模式差异', link: '/diagnostics/system-proxy-vs-tun' },
          ],
        },
      ],
      '/network/': [
        {
          text: '网络技术与线路百科',
          items: [
            { text: '技术百科总览', link: '/network/' },
            { text: 'IEPL / IPLC / BGP 与中转', link: '/network/lines-iepl-iplc-bgp' },
            { text: 'VLESS / Trojan / SS / Hy2', link: '/network/protocols-vless-trojan-ss-hy2' },
            { text: '节点地区与 IP 属性解析', link: '/network/ip-types-and-regions' },
            { text: '测速指标与晚高峰口径', link: '/network/speedtest-metrics' },
          ],
        },
      ],
      '/ai/': [
        {
          text: 'AI 工具知识中心',
          items: [
            { text: '45 款 AI 工具全库', link: '/ai/' },
            { text: '主流对话助手比较', link: '/ai/assistants-comparison' },
            { text: 'AI 编程与开发工具', link: '/ai/coding-tools' },
            { text: 'AI 网络连接与平台限制', link: '/ai/connectivity-and-limits' },
          ],
        },
      ],
      '/resources/': [
        {
          text: '免费资源分享中心',
          items: [
            { text: '48 项免费资源全库', link: '/resources/' },
            { text: '开源与免费计划授权辨析', link: '/resources/open-source-and-free-tiers' },
          ],
        },
      ],
      '/compare/': [
        {
          text: 'D-Compare 消费对比与算账',
          items: [
            { text: '多品牌对比与计算器', link: '/compare/' },
            { text: '光速云 vs 暮光加速', link: '/compare/guangsuyun-vs-twilight' },
            { text: '极连云 vs 光年梯', link: '/compare/jilianyun-vs-guangnianti' },
            { text: 'Roxi vs U1S1', link: '/compare/roxi-vs-u1s1' },
            { text: '光速云 vs 快狸 vs 隐形人', link: '/compare/guangsuyun-vs-kuaili-vs-invisible' },
          ],
        },
      ],
    },
  },
})
