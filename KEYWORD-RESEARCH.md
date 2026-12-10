# KEYWORD-RESEARCH｜机场端 JichangD SEO/GEO/AEO 关键词研究与 URL 映射

> 说明：本台账汇总七份源资料中提取的 **2,268 条候选关键词记录（去重 2,247 组）** 与 **567 条原始 AEO 问答**。候选词仅作搜索意图规划与章节归属参考，因未接入真实搜索量与 SERP 抓取 API，所有月搜索量与竞争难度统一标记为 `unknown`（不编造虚构数据）。

## 1. 优先级与集群分布
| 优先级 | 搜索集群 | 规范归属路由 | 覆盖典型词示例 |
|---|---|---|---|
| P0 | 核心综合流量词 | `/recommend/` & `/recommend/ranking/` | 机场推荐、机场排行榜、梯子推荐、科学上网、稳定机场、性价比机场 |
| P1 | 主推品牌光速云全词群 | `/brands/guangsuyun/` | 光速云机场、光速云评测、光速云 99元年付、光速云 147元、光速云 AMM优惠码、光速云 Clash订阅 |
| P1 | 商业购买与计费周期词 | `/plans/` & `/plans/yearly/` & `/plans/one-time/` | 机场价格、便宜机场、月付机场、年付机场、不限时机场、永久流量套餐、机场优惠码 |
| P2 | 34 家机场品牌精准词 | `/brands/<slug>/` | 暮光加速、飞猫云、微风网络、大佬云、星岛梦、Roxi 等品牌词 + 评测/价格/优惠码/优缺点（816 组） |
| P3 | 设备端与 28 款客户端词 | `/devices/<platform>/` & `/clients/` | Windows机场、Mac客户端、iPhone机场、Clash Verge Rev、Shadowrocket、v2rayN、Mihomo（336 组） |
| P3 | 兼容性与网络技术词 | `/compatibility/` & `/network/` | 机场客户端兼容性、IEPL、IPLC、BGP、VLESS、Trojan、Hysteria 2、原生IP、晚高峰测速 |
| P4 | AI 工具与免费资源扩展词 | `/ai/` & `/resources/` | ChatGPT使用条件、Claude官网、Gemini、免费AI工具、Cloudflare Speed Test、免费SEO工具（1,116 组） |
| P5 | 故障诊断与风险避坑长尾词 | `/diagnostics/` & `/intel/` | 节点超时怎么办、订阅导入失败、系统代理与TUN区别、机场跑路预警、虚假测速识别 |

## 2. 完整机器可读索引
全部 2,268 条候选词与 567 条问答均保存在 `data/keywords.json` 与 `data/questions-answers.json`，包含 `keyword`、`intent`、`entityId`、`entityType`、`canonicalUrl`、`sectionAnchor`、`priority` 与 `searchVolume: null`。
