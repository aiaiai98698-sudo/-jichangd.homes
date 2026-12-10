# Cloudflare Pages 部署说明

- **构建命令：** `npm run build`（仓库现已默认启用 `indexable: true` 公开收录配置）
- **构建输出目录：** `docs/.vitepress/dist`
- **Node 版本：** `NODE_VERSION=22`（要求 `>= 20`）
- **响应头配置：** `docs/public/_headers`（生产默认含安全头、静态缓存与 `robots.txt`/`sitemap.xml` 规则，无 `X-Robots-Tag: noindex`）
- **Preview 测试保护（可选）：** 如在预览分支或非主站域名构建时需暂时关闭收录，可在对应 Preview 环境设置环境变量 `INDEXABLE=false`。
