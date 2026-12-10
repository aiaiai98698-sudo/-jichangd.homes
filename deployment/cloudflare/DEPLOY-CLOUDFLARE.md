# Cloudflare Pages 备用部署说明

- **构建命令：** `npm run build`（生产公开上线授权后改为 `INDEXABLE=true npm run build`）
- **构建输出目录：** `docs/.vitepress/dist`
- **Node 版本：** `NODE_VERSION=22`（要求 `>= 20`）
- **响应头配置：** `docs/public/_headers`（由构建脚本按 `INDEXABLE` 状态同步管理）
- **待部署验证：** 尚未连接远程 Cloudflare Pages 项目，上线前需验证预览分支的 `noindex` 保护、404 状态码与 Pagefind 静态资源 MIME。
