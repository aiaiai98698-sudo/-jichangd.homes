# 机场端 JichangD (`jichangd.homes`) 高级预防性 SEO 与 GEO 全站审计报告

- **审计对象**：`docs/.vitepress/dist/`（静态构建产物，共 **99 个 HTML 文件**，含 98 个有效页面及 `404.html`）与本地预览服务（`http://localhost:4175/`）
- **当前环境状态**：开发保护模式（`indexable: false`），`dist/robots.txt` 为 `Disallow: /`，`dist/sitemap.xml` 为空 `<urlset>`，所有 99 份 HTML 均输出 `<meta name="robots" content="noindex, nofollow">`
- **审计性质**：**只读技术审计（未修改任何业务代码、配置、脚本或 Markdown 页面）**；以下所有结论均基于构建 HTML 扫描、JSON-LD 解析、HTTP 响应检查及 Chrome 无头浏览器 DOM 水合核验。

---

## 1. 核心健康评分表（0–100 分）

| 评估维度 | 权重 | 得分 | 加权得分 | 核心判定与主要依据 |
|---|---:|---:|---:|---|
| 爬虫与抓取可索引性 | 25% | 80 | 20.0 | **PASS 项**：98 个常规页面 Canonical 与 URL 规范唯一、`0` 个空锚点或 `href="#"`、未知路径严格返回 `HTTP 404`、重交互枢纽页 SSR 直出率高（`/clients/` 12,046 字符、`/ai/` 10,783 字符）。**扣分项**：全站存在 **254 处带尾部斜杠的 `/brands/<slug>/` 内链**，与无斜杠 Canonical 冲突；顶部 8 个父导航项为 `<button>` JS 路由跳转。 |
| 搜索风控与合规安全 | 25% | 86 | 21.5 | **PASS 项**：**134 处 SSR 及水合后推广/返佣外链 100% 携带 `rel="nofollow sponsored noopener"`**（`0` 处泄漏）；`0` 个跨站追踪 ID（GA4/百度/AdSense）、`0` 处机器本地路径或旧品牌词残留；34 家品牌页全部展示明确推广披露。**扣分项**：**33 篇标准品牌页共用完全一致的 7 项 `<h2>` 骨架**（模板指纹明显）；Apache `.htaccess` 仍含开发期 `X-Robots-Tag: noindex, nofollow` 且 301 HTTPS/WWW 强制规则处于注释态。 |
| E-E-A-T 与内容深度 | 20% | 74 | 14.8 | **PASS 项**：`0` 处虚假星级评分或伪造评论；实测数据严格标注来源、日期（`2026-08-11`/`2026-08-19`/`2026-10-19`）与局限性；具备独立可信度中心。**扣分项**：**52 个专题/集群内容页中有 20 个页面非空白字符 `< 2,000`（38 个页面汉字 `< 2,000`）**，23 个品牌页汉字在 `1,677–1,999` 之间；全站缺独立作者实体，`datePublished`/`dateModified` 全站同一天。 |
| GEO / AI 语义抓取友好度 | 15% | 88 | 13.2 | **PASS 项**：首屏普遍采用 Answer-First 事实卡与结构化清单；核心价格/指标全部以静态 HTML `<table>` 输出；**84 个含 `FAQPage` 页面 JSON-LD 与 SSR 可见 DOM 一致率 100%（0 项隐藏差异）**；`0` 个实体代词歧义页。**扣分项**：部分二级对比/诊断文章在 700–1,300 汉字区间，长尾实体深度尚不足；部分 FAQ 未采用 `<details>/<summary>` 语义折叠容器。 |
| Schema 与 SERP 表现 | 15% | 72 | 10.8 | **PASS 项**：**99 份页面 `title` 与 `description` 100% 唯一无重复**、`og:*` 基础覆盖完整、全部 JSON-LD 语法解析零错误。**扣分项**：**70 个页面 `BreadcrumbList` 中间层级输出英文目录 slug 且末级 URL 错带尾部斜杠**；68 个 `TechArticle` / 3 个 `WebApplication` / 2 个 `Dataset` 缺少 `author` 且混用 `headline`；**98 个页面头部 Logo `<img src="/logo.svg">` 缺少 `alt` 文本**；`og:image` 使用 `.svg`。 |
| **综合健康总分** | **100%** | — | **80.3 / 100** | 基础技术与风控架构规范，但在 **URL 尾部斜杠统一、结构化面包屑/Schema 严谨度、品牌页模板指纹分化、以及二级集群内容深度** 上存在明确的可优化空间。 |

### 核验确认 Clean / PASS 项目清单（客观通过项）

1. **商业推广链接合规（CRITICAL 防线通过）**：经全站 `482` 条外链与 Playwright 水合 DOM 检查，所有 **134 处商业推广/注册链接** 均完整附带 `rel="nofollow sponsored noopener"`（`0` 处遗漏）。其余 `348` 条外链均指向开源项目（`github.com`）、客户端官方入口（`apps.apple.com`、`sing-box.sagernet.org`）、AI 工具官网（`chatgpt.com`、`claude.ai` 等）与联系通道（`t.me`）。
2. **标题、描述与 Canonical 唯一性（PASS）**：`99` 个 HTML 文件中，`title` 重复率为 `0%`，`description` 重复率为 `0%`，非 404 页面 `Canonical` 100% 唯一且指向 `https://jichangd.homes/...`。
3. **404 真实状态码（PASS）**：对预览服务请求不存在路径 `/non-existent-soft-404-test-xyz` 返回真实 `HTTP 404`（未出现 Soft 404 首页重写）。
4. **FAQ Schema 与可见 DOM 一致性（PASS）**：`84` 个输出 `FAQPage` JSON-LD 的页面中，所有问答文本均可在 SSR 静态 `<main>` DOM 中直接检出，**`0` 处隐藏 Schema 欺骗**。
5. **CSR 渲染遮蔽与空壳风险（PASS）**：经 SSR 原始 HTML 与 Chrome 无头浏览器水合 DOM 双重比对，核心交互工具与数据库页面（`/clients/` 12,046 字符、`/ai/` 10,783 字符、`/lab/` 10,643 字符、`/resources/` 10,376 字符、`/compare/` 9,113 字符、`/plans/` 5,634 字符）均完整输出静态文本与 `<table>`。
6. **追踪指纹与敏感信息泄露（PASS）**：全站静态构建产物未发现任何 GA4 (`G-XXXX`)、旧版 UA、百度统计 (`hm.baidu.com`)、AdSense (`ca-pub-`) 代码，亦无机器本地路径、非标准内网 IP 或旧品牌词残留（`192.168.0.0` / `10.0.0.0` 仅出现在代理客户端绕过规则技术文档中）。

---

## 2. 漏洞与降权风险清单

### 🚨 P0（阻断性技术问题 / 极高风控或索引浪费风险）

#### [P0-1] 站内 254 处 `/brands/<slug>/` 尾部斜杠链接与 Canonical / `.html` 构建路径冲突，导致双 URL 返回 HTTP 200 重复收录隐患
- **精确证据**：
  - VitePress 开启 `cleanUrls: true` 后，品牌叶子页构建产物为 `dist/brands/<slug>.html`，其 `<link rel="canonical">` 与生产 Sitemap 均为 **无尾部斜杠** URL（如 `https://jichangd.homes/brands/guangsuyun`）。
  - 然而在全站 SSR 静态 HTML 中，共有 **29 个品牌路由、累计 254 处内部 `<a href>`** 仍携带尾部斜杠（例如首页 `/`、`/lab/`、`/plans/`、`/plans/ranking`、`/plans/yearly`、`/plans/one-time` 中链接至 `/brands/invisible/` 18 次、`/brands/weitu/` 18 次、`/brands/twilight/` 17 次、`/brands/guangsuyun/` 13 次等）。
  - 对本地预览服务实测 `GET /brands/guangsuyun` 与 `GET /brands/guangsuyun/` **均直接返回 `HTTP 200`**；同时 `deployment/apache/.htaccess` 中的规则 `RewriteRule ^(.+?)/?$ $1.html [L]` 也会使带斜杠与不带斜杠两个 URL **同时返回 HTTP 200 且无 301 重定向**。
- **影响机制**：搜索引擎爬虫抓取内链 `/brands/guangsuyun/` 时，会发现返回 200 的页面其 Canonical 指向无斜杠版本，不仅造成 **内部链接权重分散（Link Equity Dilution）** 与 **额外重定向/重复抓取预算浪费**，在严格区分路径的静态托管（如部分 CDN/Cloudflare 规则）中还可能产生冗余 308 跳转甚至 404。
- **修复建议**：
  1. 统一检查并修复生成/读取品牌链接的 Vue 组件（如 `HomeWorkspace.vue`、`PlanDatabase.vue`、`EvidenceLab.vue` 等）及 Markdown 内链，确保所有叶子页（`/brands/<slug>`、`/clients/<slug>`、`/devices/<slug>` 等）**严格使用无尾部斜杠路径**，与 `canonical` 和 `sitemap.xml` 完全一致。
  2. 在 `deployment/apache/.htaccess` 中增加显式 `301` 规范化规则：对非目录的尾部斜杠请求（`/path/` 当 `path.html` 存在时）强制 `301` 重定向至 `/path`。

#### [P0-2] `BreadcrumbList` 结构化数据 70 个页面存在英文目录名与尾部斜杠 URL 失配
- **精确证据**：
  - 在 `docs/.vitepress/config.ts` 第 109–114 行生成的 `BreadcrumbList` JSON-LD 中，全站 **70 个二级/叶子页面** 的第 2 级（中间目录）`name` 直接输出了未本地化的英文路径段：`"brands"`、`"recommend"`、`"devices"`、`"clients"`、`"plans"`、`"diagnostics"`、`"network"`、`"ai"`、`"resources"`、`"compare"`。
  - 同时，第 3 级叶子节点的 `item` URL 强制拼接了尾部斜杠，例如在 `dist/brands/guangsuyun.html` 中：
    - 页面 `<link rel="canonical">` 为 `https://jichangd.homes/brands/guangsuyun`
    - 同页 `BreadcrumbList` 第 3 项为 `{"position": 3, "name": "光速云机场评测...", "item": "https://jichangd.homes/brands/guangsuyun/"}`；第 2 项为 `{"position": 2, "name": "brands", "item": "https://jichangd.homes/brands/"}`。
- **影响机制**：面包屑富媒体摘要（SERP Breadcrumbs）与 Page 实体识别将直接向 Google/Bing 展示无意义英文词 `"brands"`、`"ai"`，且末级节点 `item` URL 与 `canonical` 存在尾部斜杠冲突，违背 Google 结构化数据必须与规范 URL 严格一致的规范。
- **修复建议**：
  - 在 `docs/.vitepress/config.ts` 的 `transformHead` 中引入与 `Layout.vue` 一致的中文目录映射表（如 `brands -> 品牌评测`、`recommend -> 机场推荐` 等），并将最后一级面包屑 `item` 直接设为 `canonical`（不额外追加 `/`）。

#### [P0-3] 生产上线配置交接风险：`robots.txt` / `_headers` / Apache `.htaccess` 当前仍锁定全面屏蔽索引，且 `.htaccess` HTTPS/non-www 301 未启用模板分离
- **精确证据**：
  - 当前 `dist/robots.txt` 为 `User-agent: *\nDisallow: /`，`dist/_headers` 为 `X-Robots-Tag: noindex, nofollow`，99 份 HTML 均为 `noindex, nofollow`（符合当前未授权上线前的开发阶段要求）。
  - 但检查 `deployment/apache/.htaccess` 发现：`Header set X-Robots-Tag "noindex, nofollow"` 是**硬编码文本**（未随 `INDEXABLE=true` 自动切换），且强制 HTTPS 与 `www -> non-www` 301 规则（第 7–9 行）处于 `#` 注释状态；同时本地 `npx vitepress preview` 下响应头未透传 `docs/public/_headers` 中的 `X-Robots-Tag`（依赖 HTML `<meta name="robots">` 生效）。
- **影响机制**：一旦用户后续授权切换到 Apache 生产部署，若遗忘手工修改 `.htaccess`，整站将被 Apache 响应头 `X-Robots-Tag: noindex, nofollow` 静默封杀收录，同时 `http://` 与 `www.jichangd.homes` 会形成 4 套重复镜像站点。
- **修复建议**：
  - 将 `deployment/apache/.htaccess` 也纳入构建/发布脚本的环境切换管控（或拆分为 `.htaccess.dev` 与 `.htaccess.prod` 两份待检文件）：当 `INDEXABLE=true` 构建生产候选包时，校验并生成启用 `HTTPS + non-www 301`、移除 `X-Robots-Tag: noindex` 的生产版 `.htaccess`。

---

### ⚠️ P1（高风险 / 明显影响排名、算法评估或 SERP 点击表现）

#### [P1-1] 33 篇标准机场品牌页存在统一 `<h2>` 模板指纹与收尾固定问答骨架，有触发程序化内容同质化审核风险
- **精确证据**：
  - 全站 `35` 个 `/brands/*` 页面中，除 `/brands/`（目录页）和 `/brands/guangsuyun`（11 节旗舰长评，6,684 汉字）外，**其余 33 篇品牌评测页的 `<h2>` 标题序列 100% 完全一致**：
    `一、Answer-First 核心结论` → `二、套餐价格与计费周期明细` → `三、线路、协议与客户端兼容性核查` → `四、测试证据与局限说明` → `五、核心事实台账与购前核查清单` → `六、常见问题解答（FAQ）` → `七、资料来源与官方入口`。
  - 虽各品牌在前 3 条 FAQ 与主体表格植入了差异化价格及实测说明（使 20 字符滑动窗口跨 20+ 页重合降为 `0`），但每页末均固定出现同构的 `Q4. {品牌}适合哪类用户了解？`、`Q5. {品牌}的线路、协议与客户端资料是什么？`、`Q6. {品牌}和哪些机场可以比较？`，且 **23 篇品牌页汉字数偏低（1,677–1,999 字）**，最短为 `/brands/guangnianti`（`1,677` 汉字）。
- **影响机制**：在 Google Helpful Content / Scaled Content Abuse 评估视角下，33 个商业页面共享完全一致的 7 节目录指纹与标准化 Q4–Q6 结构，容易被判定为批量生成的「结构高度雷同页面」，抑制长尾排名天花板。
- **修复建议**：
  - 对 14 家重点商业品牌（#02–#15）按各自核心差异重写独特二级标题与专题章节（例如为 `roxi` 增设「VIP/SVIP 与 1/3/5 台设备并发冲突拆解」，为 `invisible` 增设「纯专属客户端封闭生态利弊与替换成本」，为 `kuaili` 增设「一次性订阅门槛与月付差异核实」），并将低字数品牌页充实至 `2,500–4,000+` 汉字，替换掉模板化的 Q4–Q6 固定问法。

#### [P1-2] 二级专题与对比集群页未达深度内容基准：52 个专题页中有 38 个低于 2,000 汉字、20 个非空白字符不足 2,000
- **精确证据**：
  - 针对非品牌、非法律/工具页的 **52 个一级/二级专题集群页** 进行 SSR `<main>` 纯文本统计：
    - 非空白总字符 `< 2,000`：**20 个页面**
    - 纯汉字数 `< 2,000`：**38 个页面**（占比 `73.1%`）；仅 `/clients/`（6,116 汉字）、`/resources/`（6,154 汉字）、`/ai/`（7,201 汉字）3 个目录枢纽超 5,000 汉字。
    - 典型薄弱核心专题页实测如下：
      - `/compare/roxi-vs-u1s1`：`681` 汉字（总 `1,219` 字符，仅 2 个 `<h2>`）
      - `/offers/`：`692` 汉字（总 `1,313` 字符，`0` 个 `<h2>`）
      - `/resources/open-source-and-free-tiers`：`700` 汉字（总 `1,154` 字符）
      - `/toolkit/`：`731` 汉字（总 `1,164` 字符）
      - `/ai/connectivity-and-limits`：`733` 汉字（总 `1,081` 字符）
      - `/clients/v2rayn`：`752` 汉字（总 `1,506` 字符）
      - `/compare/guangsuyun-vs-kuaili-vs-invisible`：`793` 汉字（总 `1,241` 字符）
      - `/compare/jilianyun-vs-guangnianti`：`812` 汉字（总 `1,145` 字符）
      - `/network/protocols-vless-trojan-ss-hy2`：`838` 汉字（总 `1,680` 字符）
      - `/ai/coding-tools`：`875` 汉字（总 `1,664` 字符）
      - `/devices/linux`：`898` 汉字（总 `2,368` 字符）
      - `/network/lines-iepl-iplc-bgp`：`972` 汉字（总 `1,396` 字符）
      - `/diagnostics/subscription-failed`：`970` 汉字（总 `1,462` 字符）
- **影响机制**：用户明确要求将一级与二级专题群集升级为高信息密度深度内容，而当前多个核心高意图页面（如 `v2rayN`、`IEPL/IPLC 协议`、`订阅导入失败`、`横向对比`、`AI 编程工具`）正文尚停留在 700–1,000 汉字提纲级体量，难以支撑行业核心词与 GEO 多维上下文引用。
- **修复建议**：
  - 优先补全上述 20 个 `<2,000` 字符二级集群页的深度工程正文：增加具体配置文件示例/错误码对照表、实测口径拆解、跨品牌场景决策树与多角度对比表，使支柱级枢纽达 `5,000–10,000+` 汉字、二级对比与技术深文达 `3,000–6,000+` 汉字。

#### [P1-3] 全站 68 份 `TechArticle` / `Dataset` / `WebApplication` Schema 缺少 `author` 且混用属性，全部 97 份页面时间字段僵化同日
- **精确证据**：
  - 解析全站 JSON-LD 统计结果：`author` 字段出现次数为 **`0`**；仅有 `publisher: Organization`。
  - `/compare/`、`/compatibility/`、`/diagnostics/`（`@type: WebApplication`）与 `/lab/`、`/evidence/`（`@type: Dataset`）全部混入了 `Article` 专属属性 `headline`，同时缺失各自推荐核心属性（如 `WebApplication` 的 `applicationCategory` / `operatingSystem`，`Dataset` 的 `creator` / `license`）。
  - 全站 97 个非 404/首页页面的 `datePublished` 与 `dateModified`（以及生产态 `sitemap.xml` 的 `<lastmod>`）全部为统一固定值 `2026-12-10T00:00:00.000Z` / `2026-12-10`。
- **影响机制**：在 Google 评测/技术指南的 E-E-A-T 评估体系中，缺少明确的编辑/研究团队署名（如 `Person` 或 `Organization` editorial team + `url: https://jichangd.homes/editorial-policy/`）及真实的差异化更新时间戳，会削弱内容鲜活度信号与可信归属度；`Dataset`/`WebApplication` 混用 `headline` 亦可能引发 Schema 验证警告。
- **修复建议**：
  1. 在 `config.ts` 中按 `schemaType` 分类输出规范字段：为 `TechArticle` 补充 `author`（指向真实公开的 `机场端研究与编辑团队` 实体及 `/about/` URL）与 `mainEntityOfPage`；为 `WebApplication` 补充 `applicationCategory: "UtilitiesApplication"`、`operatingSystem: "All"` 并移除 `headline`；为 `Dataset` 补充 `creator`、`license` 注释与版本说明并移除 `headline`。
  2. 为 `brands/*.md` 与专题页记录真实的原始资料日期与末次修订日期，取代全站单一硬编码日期。

#### [P1-4] 顶部 8 个主导航入口渲染为 `<button>` 依赖 JS 跳转，且核心 `<img src="/logo.svg">` 缺失 `alt` 属性（98 页）
- **精确证据**：
  - 检查 `VPNavBarMenu` DOM 结构：8 个顶级栏目按钮（`机场推荐`、`设备中心`、`客户端`、`品牌评测`、`套餐价格`、`连接诊断`、`网络知识`、`工具资源`）均输出为 `<button type="button" class="button">`，依靠 `Layout.vue` 中的 `handleTopNavClick` JS 事件拦截调用 `router.go(dest)`；尽管其下隐藏的 `.VPMenu` 下拉面板中在 SSR HTML 内共包含了 `51` 个原生 `<a>` 链接（指向 `/recommend/` 等各专题首项），但顶层导航按钮本身无 `href`。
  - 在 98 个非 404 页面顶栏中，渲染为 `<img class="VPImage logo" src="/logo.svg" alt data-v-8426fc1a>`（`alt` 值为空）。
- **影响机制**：顶级导航点击高度依赖 JS 事件监听，若极简爬虫或辅助阅读器不执行下拉面板隐藏链接或点击事件，主干权重流向一级频道首页的权重信号会弱于原生 `<a href="/recommend/">`；空 `alt` 在无障碍与图片语义审计中属于明显瑕疵。
- **修复建议**：
  - 在 `docs/.vitepress/config.ts` 将 `themeConfig.logo` 由字符串改为 `{ src: '/logo.svg', alt: '机场端 JichangD' }`。
  - 若保留顶栏点击直达一级专栏能力，建议将一级菜单父标题渲染或增强为标准 `<a href="/recommend/">` 语义链接（或将下拉菜单首项高显为常规可见锚点）。

---

### 🟡 P2（中等/细节级 SEO 与体验优化建议）

#### [P2-1] `og:image` 采用 `.svg` 格式，社交平台与部分 AI 摘要抓图器兼容性受限
- **精确证据**：`docs/.vitepress/config.ts` 第 36 行固定输出 `<meta property="og:image" content="https://jichangd.homes/og-cover.svg">`，`docs/public/` 下无 `.png`/`.jpg`/`.webp` 封面图。
- **影响机制**：Telegram、X (Twitter)、Facebook、微信及部分搜索引擎富媒体抓图器默认忽略或拒绝渲染 `image/svg+xml` 类型的 `og:image`，导致分享卡片无缩略图。
- **修复建议**：将 `og-cover.svg` 同步导出为 `1200x630` 像素的 `og-cover.png`（或 `.jpg`）并更新全站 `og:image` 指向位图地址。

#### [P2-2] 9 个核心专题页 `title` 长度超出 60 字符、4 个页面 `description` 超出 50–160 字符推荐区间
- **精确证据**：
  - 超长 `title`（含 `｜机场端 JichangD` 后缀共 `9` 页超 60 字符）：最长为 `/devices/`（**83 字符**）、`/devices/openwrt`（**77 字符**）、`/ai/coding-tools`（**73 字符**）、`/devices/ios`（**71 字符**）、`/devices/windows`（**67 字符**）、`/devices/macos`（**66 字符**）、`/devices/linux`（**65 字符**）、`/ai/assistants-comparison`（**64 字符**）、`/compare/roxi-vs-u1s1`（**64 字符**）。
  - 异常 `description`：`4` 页偏离常规 SERP 展示窗口——`/brands/globalcloud`（**163 字符**，存在截断风险）、`/terms/`（30 字符）、`/editorial-policy/`（32 字符）、`/privacy/`（47 字符）、`/404`（21 字符）。
- **修复建议**：精简 9 个专题页 Frontmatter `title`（扣除 13 字符后缀后控制在 25–42 个汉字/字符以内），将 `/brands/globalcloud` 描述收束至 140 字符内，并将 3 个可索引政策页描述补足至 70–120 字符。

#### [P2-3] 信任中心与评测说明页内容偏薄（158–477 汉字）及 `/search/` 静态骨架仅 159 汉字
- **精确证据**：`/contact/`（158 汉字）、`/search/`（159 汉字）、`/changelog/`（212 汉字）、`/privacy/`（225 汉字）、`/editorial-policy/`（283 汉字）、`/about/`（284 汉字）、`/terms/`（316 汉字）、`/disclosure/`（363 汉字）、`/reviews/`（403 汉字）、`/methodology/`（477 汉字）。
- **影响机制**：虽法律/搜索功能页不主攻流量，但 Google 质量评分指南（QRG）在评估 YMYL/商业评测站的透明度与 E-E-A-T 时，会审视 `/methodology/`（评测方法论）、`/disclosure/`（商业利益披露）与 `/editorial-policy/` 的具体可执行细节（而非简短声明）。
- **修复建议**：充实 `/methodology/`、`/editorial-policy/`、`/disclosure/` 与 `/reviews/` 页面内容至 1,200–2,000+ 汉字（补充数据核验流程实例、冲突裁定案例、实测截图校验标准与纠错响应机制）；保持 `/search/` 在生产态配置 `noindex`（目前 `postbuild` 已将其从 `sitemap.xml` 排除，建议同步在页面 `frontmatter` 显式声明 `noindex`）。

#### [P2-4] 商业站外普通权威参考外链（348 条）与 FAQ 原生折叠交互优化空间
- **精确证据**：`348` 条非返佣外链（含 GitHub、Apple App Store、AI 官网等）未加 `nofollow` 属合理传递权威引用；但在 `FAQPage` 对应交互上，除 33 个标准品牌页在证据部分使用 `<details>` 外，多数问答仅采用 `<h3>` 标题呈现。
- **修复建议**：在非品牌长篇专题的 FAQ 区块可选用 `<details>/<summary>`（默认展开或按需折叠但保留静态 DOM 文本），提升移动端扫描阅读效率与答案视觉切分。

---

## 3. 终极改造行动 SOP（按 ROI 从高到低排序）

1. **ROI #1｜统一全站无尾部斜杠内链与 `BreadcrumbList` 中文实体映射（预计耗时：1–2 小时，直接消除 P0-1 & P0-2）**
   - 全局替换 Vue 组件与 Markdown 中 254 处 `/brands/<slug>/` 为 `/brands/<slug>`；在 `docs/.vitepress/config.ts` 中为 `BreadcrumbList` 补充中文目录字典并修正末级 `item` URL 为 `canonical`；同步在 `deployment/apache/.htaccess` 加入非目录路径尾部斜杠 `301` 规范化规则。
2. **ROI #2｜修正全站 Schema 类型属性、补全 `author` 实体与 Logo `alt`、生成 PNG 版 `og:image`（预计耗时：1–2 小时，消除 P1-3、P1-4、P2-1、P2-2）**
   - 在 `config.ts` 区分 `TechArticle` / `WebApplication` / `Dataset` 输出属性并注入编辑团队 `author` 实体；修改 `themeConfig.logo` 为 `{ src: '/logo.svg', alt: '机场端 JichangD' }`；导出 `og-cover.png`（1200×630）；压缩 9 个超长 `title` 至 60 字符内并微调 4 处 `description`。
3. **ROI #3｜消除 33 篇品牌页 `<h2>` 模板指纹并按梯队深化重点商业品牌正文（预计耗时：半天–1 天，显著降低 P1-1 风控风险）**
   - 打破 33 家品牌统一的 7 节 `<h2>` 编号结构与 Q4–Q6 固定问法，首先为 #02–#15 重点品牌定制差异化章节标题与深度决策分析（提升至 3,000–5,000+ 汉字），补充真实多维度使用限制分析。
4. **ROI #4｜扩容 20 个 `<2,000` 字符的二级专题与对比集群页至深度工程标准（预计耗时：1–2 天，解决 P1-2 与提升 GEO 引用率）**
   - 优先补齐 `/compare/*`（4 篇）、`/network/*`（4 篇）、`/diagnostics/*`（3 篇）、`/ai/*`（3 篇）、`/clients/v2rayn`、`/devices/linux` 与 `/offers/` 的实操细节、配置排查表、协议对比矩阵与场景决策逻辑，全面迈入 3,000–8,000+ 汉字深度体系。
5. **ROI #5｜建立「开发 vs 生产」双环境部署包校验与 `.htaccess` 自动切换机制（预计耗时：30 分钟，锁死 P0-3 上线安全阀）**
   - 将 `deployment/apache/.htaccess` 纳入 `postbuild_seo_pagefind.mjs` 或独立生产发布脚本校验链：确保 `INDEXABLE=false` 下严格禁收，而在未来获准执行 `INDEXABLE=true` 正式上线时，自动输出「已移除 `noindex`、已开启 `HTTPS + non-www 301`、已开启尾部斜杠 `301`、包含真实 `lastmod` 与 `/search/` `noindex` 隔离」的生产部署包。
