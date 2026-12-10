<div align="center">

<img src="docs/public/logo.svg" alt="机场端 JichangD Logo" width="84" height="84" />

# 机场端 · JichangD

**Device · Discovery · Diagnostics · Data**

> 从每一台设备，连接更广阔的世界。

[![Framework](https://img.shields.io/badge/VitePress-1.6.4-176B68?style=flat-square&logo=vitepress)](https://vitepress.dev/)
[![Vue](https://img.shields.io/badge/Vue-3.5-192D32?style=flat-square&logo=vue.js)](https://vuejs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square&logo=typescript)](https://www.typescriptlang.org/)
[![Search](https://img.shields.io/badge/Pagefind-1.6.0-E4B45D?style=flat-square)](https://pagefind.app/)
[![Domain](https://img.shields.io/badge/Domain-jichangd.homes-176B68?style=flat-square)](https://jichangd.homes)
[![Indexable](https://img.shields.io/badge/Indexable-false%20(Dev%20Protected)-52686B?style=flat-square)](#%E7%B4%A2%E5%BC%95%E4%B8%8E%E5%8F%8C%E7%8E%AF%E5%A2%83%E9%83%A8%E7%BD%B2%E8%AF%B4%E6%98%8E)
[![Verified](https://img.shields.io/badge/Prelaunch%20QA-PASS%20(S%3D0%20A%3D0)-176B68?style=flat-square)](#%E6%9C%AC%E5%9C%B0%E9%AA%8C%E6%94%B6%E4%B8%8E%E8%B4%A8%E9%87%8F%E9%97%A8%E7%A6%81)

[官方网站（正式规划域名）](https://jichangd.homes) · [Telegram 联系 `@XXFF555333`](https://t.me/XXFF555333) · [Prelaunch SEO 报告](reports/prelaunch-final-report.md) · [Site DNA](SITE-DNA.md)

</div>

---

## 简介与原创定位

**机场端（JichangD）** 是一个聚焦**跨平台设备体验、代理客户端兼容性、订阅协议机制、套餐精算比较、连接故障分步诊断与真实性能证据治理**的中文网络科技门户。

站点采用原创 **D-Interface 多终端科技工作台** 视觉设计语言（主色 `#176B68` 深松石青 / 强调色 `#E4B45D` 日光金 / `#F8FAF8` 云母白，数据实验室深色画布 `#101827`），彻底分离「商业展示序」「历史记录」「品牌声明」与「实测截图证据」，不将商业推荐包装成客观性能排名，也不通过人工平均数或随机数字掩盖未知数据。

```text
设备 (Device) ─▶ 操作系统 (OS) ─▶ 客户端 (Client) ─▶ 内核/协议 (Core/Protocol)
                                                             │
消费决策 (Decision) ◀─ 诊断与证据 (Diagnostics/Lab) ◀─ 机场与套餐条件 (Brand/Plan)
```

---

## 七大独立特色工程

| 工程代号 | 路由入口 | 核心能力与实际交付内容 |
|---|---|---|
| **D-Device** | `/devices/` | 覆盖 **Windows / macOS / Android / iPhone & iPad / Linux / OpenWrt** 六大平台安装、权限（TUN / Network Extension / fw4 nftables）与避坑全书 |
| **D-Client** | `/clients/` | 完整导入 **28 款客户端**档案（Clash Verge Rev、v2rayN、FlClash、Shadowrocket、Stash、OpenClash、PassWall2 等），保留官方入口、内核与维护状态 |
| **D-Compatibility** | `/compatibility/` | 34 家机场 × 套餐条件 × 6 大平台交互兼容性工作台（区分 `已核验`、`品牌记载`、`条件限制`、`明确不支持`、`未知` 等七级状态） |
| **D-Diagnostics** | `/diagnostics/` | 纯本地规则式 5 步连接诊断向导（节点超时、订阅 `403/404/429/YAML` 报错、系统代理 vs TUN 冲突排查与脱敏清单导出） |
| **D-Lab & Evidence** | `/lab/` · `/evidence/` | 收录 **23 张原始实测与用户提供截图**（`2026-08-11` 16 家测速 PNG、`07-18`、`08-19` 参考图），配套静态可读 HTML 对照表与五项已知冲突治理 |
| **D-Compare & Plans** | `/compare/` · `/plans/` | **243 档去重套餐数据库**（月付/年付/一次性严格分榜）、多品牌横评与单位流量/折算精算器（严格禁用“智能化”改动首页固定套餐） |
| **D-Toolkit** | `/toolkit/` · `/ai/` · `/resources/` | 整合 **45 款 AI 工具**知识库、**48 项合规免费开源资源**授权解析与公共网络检测直达入口 |

---

## 全站实测核验规模（构建基准）

| 指标维度 | 核实数量与事实口径 |
|---|---|
| **静态页面与路由** | **99 个 HTML 文件**（98 个可访问有效页面 + `404.html`），生产态 `Sitemap` **97 条**规范 HTTPS URL（自动过滤 `/search/` 与 `404`） |
| **正文汉字深度** | 构建后 `<main>` / `#VPContent` 剔除模板外壳净正文合计 **`207,223` 个汉字**；34 家品牌独立评测合计 **`92,437` 字**（34 种差异化 `<h2>` 骨架） |
| **机场品牌与套餐** | **34 家机场品牌**（#01 主推 **光速云**、#02–#15 重点推荐、#16–#34 扩展收录含 5 家历史归档隔离）· **243 档去重套餐**（源自 231 条原始行 + 12 条摘要） |
| **客户端 / AI / 资源** | **28 款客户端** · **45 款 AI 工具** · **48 项免费资源** · **567 条核验问答** · **2,268 组关键词储备** |
| **全站全文搜索** | Pagefind 中文索引覆盖 **98 页 / 31,077 词** + 1 个原生分类过滤器，支持本地历史管理与零 Hits 引导 |
| **内链与风控指标** | **0 孤立页** · **首页可达最大点击深度 = 2** · **134 处推广外链 100% 携带 `rel="nofollow sponsored noopener"`** · **84 页 `FAQPage` DOM 100% 对齐** |

---

## 目录结构

```text
.
├── docs/                          # VitePress 站点源码与静态页面（Markdown + Vue 3）
│   ├── .vitepress/
│   │   ├── config.ts              # 站点导航、SEO Head、Twitter/OG、JSON-LD 与 env 验证钩子
│   │   └── theme/                 # D-Interface 主题样式、Layout 及 18 个交互 Vue 组件
│   ├── brands/                    # 34 家机场品牌独立评测（含光速云 S 级旗舰长评）
│   ├── recommend/ · plans/        # 推荐榜单、分周期套餐专题与优惠转达（/offers/）
│   ├── devices/ · clients/        # 六大设备平台中心与客户端深度指南
│   ├── network/ · diagnostics/    # 线路协议百科与故障排查专题
│   ├── ai/ · resources/ · compare/# AI 工具、免费资源授权辨析与横向对比专题
│   └── public/                    # SVG/PNG 品牌标识、1200x630 og-cover.png、已脱敏证据图与 _headers
├── data/                          # 唯一结构化 JSON 数据底座（brands/plans/clients/ai/resources/evidence 等）
├── scripts/                       # 数据解析、品牌生成、SEO/Pagefind 后处理、Prelaunch/Playwright 自动化审计
├── deployment/apache/             # Apache 生产/开发双环境 .htaccess 配置（301 规范化 + 404 + MIME + 缓存）
├── reports/                       # 上线前 SEO V5.0 机器可读 JSON/CSV 与人工交接报告（不进入 dist 构建目录）
├── SITE-DNA.md · ARCHITECTURE.md  # 品牌设计规范、系统架构、数据冲突审计（DATA-AUDIT.md）及 QA 报告
└── package.json                   # 脚本入口与工程依赖
```

---

## 本地开发与全站验收命令

> 环境要求：**Node.js >= 20**（推荐 Node 22/24）与 Python 3（用于 HTML5 DOM/XML/图结构验证脚本）。

```bash
# 1. 安装依赖
npm install

# 2. 启动本地热更新开发预览
npm run dev

# 3. 执行完整本地构建与门禁校验（TS + 数据93项 + VitePress构建 + Pagefind + SEO审计）
npm run verify

# 4. 执行 V5.0 上线前全站 DOM / XML / 内链图 / 5-UA 模拟爬虫审计（产出至 reports/）
npm run verify:prelaunch

# 5. 执行独立生产候选演练（INDEXABLE=true 核验 97 条 Sitemap 与 .htaccess 后自动恢复开发态）
npm run verify:prod-candidate

# 6. 动态空闲端口启动无头 Chromium，验收 5 类视口（375-1440px）、4 大工作台与 11 个 Pagefind 查询词
npm run verify:playwright

# 7. 本地预览静态产物
npm run preview
```

---

## 索引与双环境部署说明

- **当前开发保护状态（默认 `indexable: false`）**：
  为遵循开发阶段保护要求，默认构建输出的 `robots.txt`（`Disallow: /`）、`_headers`（`X-Robots-Tag: noindex, nofollow`）、`.htaccess` 与全站 `<meta name="robots">` 均锁定禁止公网收录；`sitemap.xml` 为空 `<urlset>`。
- **授权上线切换与部署（Apache 首选 / Cloudflare Pages 备用）**：
  1. **Apache 静态部署**：运行 `INDEXABLE=true npm run build && INDEXABLE=true npm run verify:seo && INDEXABLE=true npm run verify:prelaunch`，[postbuild_seo_pagefind.mjs](scripts/postbuild_seo_pagefind.mjs) 会自动将 [deployment/apache/.htaccess.production](deployment/apache/.htaccess.production)（含 `HTTPS`/`non-www` 301、叶路由无斜杠 301 与真实 `404` 映射）及干净 `_headers`、`robots.txt`、97 条 `sitemap.xml` 输出至 `docs/.vitepress/dist/`。
  2. **Cloudflare Pages 备用部署**：构建命令设为 `npm run build`，输出目录设为 `docs/.vitepress/dist`，环境变量注入 `INDEXABLE=true` 与 `NODE_VERSION=22`。
  3. **搜索平台接入准备**：支持通过构建环境变量 `GOOGLE_SITE_VERIFICATION`、`BING_SITE_VERIFICATION`、`BAIDU_SITE_VERIFICATION`、`SHENMA_SITE_VERIFICATION` 注入零占位符验证标签，并配备干跑优先脚本 [scripts/indexnow_submit.mjs](scripts/indexnow_submit.mjs)（详细上线操作见 [reports/search-platform-setup.md](reports/search-platform-setup.md)）。

---

## 合规与真实性边界声明

- 站点商业推荐与客观事实、分周期价格计算、客户端兼容判定及单日实测原图严格隔离；所有推广链接均配置 `target="_blank" rel="nofollow sponsored noopener"`。
- 全站不包含任何个人订阅链接、账号密码、本地机器绝对路径或未脱敏数据；不提供破解软件、共享 Apple ID 或非官方执行脚本。
- **Copyright © 2026 机场端 JichangD** · `jichangd.homes`
