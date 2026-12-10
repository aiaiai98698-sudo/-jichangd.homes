import siteConfig from '../../../../data/site-config.json'
import brands from '../../../../data/brands.json'
import evidence from '../../../../data/evidence.json'
import compatibility from '../../../../data/compatibility.json'
import platforms from '../../../../data/platforms.json'

export type BrandRecord = (typeof brands)[number]
export type EvidenceRecord = (typeof evidence)[number]
export type CompatibilityRecord = (typeof compatibility)[number]
export type PlatformRecord = (typeof platforms)[number]

export const FIXED_GSY_HOME_PLANS = [
  {
    id: 'guangsuyun-fixed-1',
    name: '极速版',
    cycle: '月付',
    priceDisplay: '¥25 / 月',
    trafficDisplay: '168GB / 月',
    note: '资料记载全球IPLC、全节点×1倍率、单节点最高2.5Gbps、不限设备。',
  },
  {
    id: 'guangsuyun-fixed-2',
    name: '量子版',
    cycle: '月付',
    priceDisplay: '¥68 / 月',
    trafficDisplay: '568GB / 月',
    note: '大流量月付方案，适合重度视频与团队办公多端场景。',
  },
  {
    id: 'guangsuyun-fixed-3',
    name: '轻量版',
    cycle: '年付',
    priceDisplay: '¥99 / 年',
    trafficDisplay: '69GB / 月',
    note: '折合约 ¥8.25/月（实际一次性年付 ¥99），资料注明不打折。',
  },
  {
    id: 'guangsuyun-fixed-4',
    name: '致敬斯诺克147永久套餐',
    cycle: '一次性',
    priceDisplay: '¥147 / 次',
    trafficDisplay: '247GB 总流量',
    note: '一次性总额（非每月重置、不等于无限流量），资料注明不打折。',
  },
] as const

export function useSiteData() {
  const getBrand = (id: string) => brands.find((b) => b.id === id)
  const getBrandEvidence = (id: string) => evidence.filter((e) => e.brandId === id)
  const getBrandCompat = (id: string) => compatibility.find((c) => c.brandId === id)

  return {
    siteConfig,
    brands,
    evidence,
    compatibility,
    platforms,
    fixedGsyPlans: FIXED_GSY_HOME_PLANS,
    getBrand,
    getBrandEvidence,
    getBrandCompat,
  }
}
