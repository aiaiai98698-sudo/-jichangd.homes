# ARCHITECTURE｜机场端 JichangD 技术架构与路由映射

## 1. 技术栈
- **文档与静态站框架：** VitePress + Vue 3 + TypeScript + Markdown
- **全站搜索：** Pagefind 静态全文索引（构建后生成，支持中文分词、分类筛选与本地搜索历史）
- **数据底座：** `./data/*.json` 单一事实源（由 `scripts/parse_sources.py` 从外部母档案审计提取，构建组件与文章生成器共用）
- **部署目标：** Apache（首选，含 `.htaccess`、`vhost-jichangd.conf`）+ Cloudflare Pages（备用，含 `docs/public/_headers`）
- **索引策略：** 开发阶段 `indexable: false`（`robots.txt` + meta `noindex,nofollow` + `_headers` 预览保护）

## 2. 一级导航与核心路由规划
| 栏目 | 规范路由 | 核心内容与去重归属 |
|---|---|---|
| 机场推荐 | `/recommend/` | 综合推荐、`ranking`、`budget`、`iepl-iplc`、`clash-compatible`、`vpn-vs-airport`、`free-airport-risks` |
| 设备中心 | `/devices/` | `windows`、`macos`、`android`、`ios`、`linux`、`openwrt` 六大专题 |
| 客户端 | `/clients/` | 28 款客户端可检索全库 + `clash-verge-rev`、`shadowrocket`、`v2rayn`、`mihomo-and-clash`、`subscription-guide` |
| 品牌评测 | `/brands/` | 全部 34 家独立品牌规范档案 `/brands/<slug>/`（含光速云 S 级万字深评） |
| 套餐价格 | `/plans/` | 243 条规范套餐数据库、`ranking`（分周期排行）、`yearly`、`one-time`、`calculator-guide` |
| 连接诊断 | `/diagnostics/` | D-Diagnostics 交互工作台 + `node-timeout`、`subscription-failed`、`system-proxy-vs-tun` |
| 网络知识 | `/network/` | `lines-iepl-iplc-bgp`、`protocols-vless-trojan-ss-hy2`、`ip-types-and-regions`、`speedtest-metrics` |
| 工具资源 | `/toolkit/` | `/ai/`（45款）、`/resources/`（48项）、`/compare/`、`/compatibility/`、实用网络工具 |
| 辅助与可信度 | `/lab/`, `/evidence/`, `/intel/`, `/offers/`, `/reviews/`, `/search/`, `/about/`, `/methodology/`, `/editorial-policy/`, `/disclosure/`, `/privacy/`, `/terms/`, `/contact/`, `/changelog/`, `/sitemap/`, `/404.html` | 完整证据实验室、风险情报、转达优惠、搜索与可信度治理中心 |
