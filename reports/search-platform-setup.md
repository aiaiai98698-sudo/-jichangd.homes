# 搜索平台验证、Sitemap 提交与 IndexNow 接入清单

> **当前状态：** 本站处于开发保护阶段（`indexable: false`），尚未获准生产部署，且未连接任何外部站长账户。以下为获准正式上线并完成 `INDEXABLE=true` 部署后的人工执行手册。**禁止在开发拦截模式下提前向搜索引擎提交或申请抓取。**

---

## 一、平台所有权验证插槽（本地技术底座已预埋）

[docs/.vitepress/config.ts](file:///docs/.vitepress/config.ts) 已支持通过构建环境变量无侵入注入验证 Meta（仅当环境变量非空时输出，无占位假值）；若采用平台 HTML 验证文件方式，可将其直接放入 `docs/public/` 目录随构建发布：

| 平台 | 官方平台入口 | 支持验证方式（本地已准备） | 当前状态 |
|---|---|---|---|
| **Google Search Console** | `https://search.google.com/search-console` | 推荐 DNS TXT 验证（Domain Resource），或通过环境变量 `GOOGLE_SITE_VERIFICATION` 输出 `<meta name="google-site-verification" ...>` | **待上线与人工验证** |
| **Bing Webmaster Tools** | `https://www.bing.com/webmasters` | 导入 GSC 或设置环境变量 `BING_SITE_VERIFICATION` 输出 `<meta name="msvalidate.01" ...>`（或放置 `BingSiteAuth.xml` 至 `docs/public/`） | **待上线与人工验证** |
| **百度搜索资源平台** | `https://ziyuan.baidu.com/` | 放置官方验证 HTML 文件至 `docs/public/`，或设置环境变量 `BAIDU_SITE_VERIFICATION` 输出 `<meta name="baidu-site-verification" ...>` | **待上线与人工验证**（需核实新域名账号权益） |
| **神马站长平台（UC/夸克）** | `https://zhanzhang.sm.cn/` | 若平台控制台分配 HTML 验证文件可放入 `docs/public/`；或设 `SHENMA_SITE_VERIFICATION` 输出 `<meta name="shenma-site-verification" ...>` | **待核实当前平台开放提交入口** |

---

## 二、正式上线与 Sitemap 提交步骤

1. **构建生产发布产物：**
   ```bash
   INDEXABLE=true npm run build && INDEXABLE=true npm run verify:seo && INDEXABLE=true npm run verify:prelaunch
   ```
   确认输出 `docs/.vitepress/dist/` 中：
   - `robots.txt` 为 `Allow: /` + `Sitemap: https://jichangd.homes/sitemap.xml`
   - `sitemap.xml` 包含 **97 条** 规范 `https://jichangd.homes/...` URL（不含 `/search/` 与 `404`）
   - `_headers` 与 `.htaccess` 均**不含** `X-Robots-Tag: noindex, nofollow`
2. **线上 HTTP 复核（部署后执行）：**
   依次用浏览器与 `curl -I` 检查：
   - `https://jichangd.homes/` 返回 `200`，响应头无 `X-Robots-Tag: noindex`
   - `http://jichangd.homes/` 与 `https://www.jichangd.homes/` 均 `301` 跳转到 `https://jichangd.homes/`
   - `https://jichangd.homes/brands/guangsuyun/` `301` 跳转到 `https://jichangd.homes/brands/guangsuyun`
   - `https://jichangd.homes/robots.txt` 与 `https://jichangd.homes/sitemap.xml` 返回 `200`
   - `https://jichangd.homes/non-existent-check` 返回 `404`
3. **站长平台提交 Sitemap：**
   - **Google Search Console**：提交 `https://jichangd.homes/sitemap.xml`，并用“网址检查”抽测 `/`、`/recommend/`、`/brands/guangsuyun`、`/plans/`。
   - **Bing Webmaster Tools**：提交 `https://jichangd.homes/sitemap.xml`。
   - **百度搜索资源平台**：在控制台确认当前域名可用的 Sitemap/普通收录入口并按配额提交。

---

## 三、IndexNow 增量推送脚本（可选，默认干跑）

项目中已配置好纯静态协议脚本 [scripts/indexnow_submit.mjs](file:///scripts/indexnow_submit.mjs)：
1. 生成一个 32 位十六进制随机 Key，将其保存至 `docs/public/<KEY>.txt`（文件内容仅包含该 Key 本身）并随生产包上线至 `https://jichangd.homes/<KEY>.txt`。
2. 仅在正式上线且确认 Key 文件线上可返回 `200` 后，先预览干跑再按需触发真实通知：
   ```bash
   INDEXABLE=true node scripts/indexnow_submit.mjs        # 默认干跑，不发送外部请求
   INDEXABLE=true INDEXNOW_KEY=<your_key> node scripts/indexnow_submit.mjs --live
   ```
   注意：IndexNow 仅通知支持协议的搜索引擎（如 Bing），不通知 Google；请勿无变动高频轰炸提交。
