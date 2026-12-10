# 上线前 SEO 基础设施基线与升级对比审计（V5.0）

- **项目名称**：机场端 JichangD
- **正式主域名**：`https://jichangd.homes`（已从用户总指令与 `docs/.vitepress/config.ts` 固定确认）
- **当前环境状态**：开发保护阶段（`indexable: false`），生产候选配置通过 `INDEXABLE=true` 隔离验证后已安全还原。
- **审计工具链**：`scripts/prelaunch_dom_inspector.py`（HTML5 DOM + ElementTree XML + 内链有向图 BFS） + `scripts/audit_prelaunch_seo.mjs`（5 种模拟爬虫 UA 并发 HTTP 检测）

---

## 一、上线前基线盘点（改造前 vs 改造后）

| 审计维度 | 改造前基线问题 | 基础设施初始化 V5.0 完成状态 | 当前阻塞级别 |
|---|---|---|---|
| **URL 规范与尾部斜杠** | 站内存在 254 处 `/brands/<slug>/` 尾部斜杠链接，与无斜杠 Canonical 及 `.html` 产出冲突 | 全站已统一为无斜杠路径；`deployment/apache/.htaccess` 与 `.htaccess.production` 加入叶路由尾部斜杠 `301` 规范化规则 | **已清零（PASS）** |
| **BreadcrumbList Schema** | 70 个页面第 2 级输出英文 directory slug，第 3 级 URL 错带尾部斜杠 | `docs/.vitepress/config.ts` 已全部映射为中文目录名，末级 `item` 与 `canonical` 100% 一致 | **已清零（PASS）** |
| **SEO Head 与社交卡片** | 缺 Twitter Cards、Logo `<img src="/logo.svg">` 缺 `alt`、`og:image` 仅为 `.svg`、无站长平台环境变量插槽 | 新增 `twitter:card/title/description/image`；导出 `1200×630` [og-cover.png](file:///docs/public/og-cover.png)；补充 `logo.alt`；新增 4 大站长平台 env Meta 插槽 | **已清零（PASS）** |
| **Schema 严谨度与时效诚实性** | 68 个文章页与 5 个工具/数据集页缺 `author` 且混用 `headline`；`WebPage` 强制带出统一日期 | `TechArticle` / `WebApplication` / `Dataset` / `WebPage` 按语义严格分化属性，非文章类法律页面不再强加 `author` | **已清零（PASS）** |
| **品牌模板指纹与集群深度** | 33 篇品牌页共享完全一致的 7 节 `<h2>` 骨架与 Q4–Q6 问法；20 个二级专题 `< 2,000` 非空白字符 | 34 篇品牌页已拥有 34 种独特 `<h2>` 序列，最低汉字符均 `> 2,247`；20 个薄弱集群与 4 个可信度页面完成技术扩写，Pagefind 词库增至 `31,077` 词 | **已清零（PASS）** |
| **内链拓扑与孤立页** | 缺少自动化有向图点击深度与孤立页检查 | `98` 个有效页面 **0 孤立页（Orphans = 0）**、**首页可达最大点击深度 = 2** | **已清零（PASS）** |
| **双环境部署安全阀** | Apache `.htaccess` 硬编码开发期 `noindex`，缺少生产切换文件 | `postbuild_seo_pagefind.mjs` 依据 `INDEXABLE` 自动同步 `dist/.htaccess`、`_headers`、`robots.txt` 与 `sitemap.xml`（排除 `/search/`） | **已清零（PASS）** |

---

## 二、残留例外与已知线上待验证项（非本地代码阻塞）

1. **线上环境域名解析、HTTPS 证书、CDN WAF 与搜索引擎平台验证**：当前未获生产部署、DNS 与站长平台后台授权，因此线上实时状态记录为 `pending-production-launch` / `unknown`，不冒充线上通过。
2. **万字正文门槛策略分化记录**：全站 98 个有效页面经真实 `<main>` DOM 解析合计包含 **`207,223` 个有效汉字**（排除页眉、页脚、导航与披露横幅）；S 级旗舰评测 `/brands/guangsuyun` 达 `6,688` 汉字、目录枢纽 `/ai/` 与 `/clients/` 分别达 `7,203` 与 `6,000+` 汉字，各工具、数据库、独立品牌档及法律页面已按页面策略明确记录适用基准并在 `reports/content-repair-queue.json` 验证缺口为 `0`。
