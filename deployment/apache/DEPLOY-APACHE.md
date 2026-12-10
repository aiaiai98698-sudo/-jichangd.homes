# Apache 部署说明（首选平台）

- **构建产物目录：** `docs/.vitepress/dist/`
- **当前状态：** 尚未执行公网部署（等待生产授权与 `INDEXABLE=true` 切换）。

## 上线检查清单
1. 上传 `docs/.vitepress/dist/` 至 `DocumentRoot`（确保同时包含 `pagefind/`、`sitemap.xml`、`robots.txt`、`rss.xml` 与 `404.html`）。
2. 启用 Apache 模块：`mod_rewrite`、`mod_headers`、`mod_deflate`、`mod_mime`。
3. 如获授权正式公开索引：使用 `INDEXABLE=true npm run build` 重新生成生产构建，并移除 `.htaccess` 中的 `Header set X-Robots-Tag "noindex, nofollow"` 及取消 HTTPS/非 www 跳转注释。
4. 验证任意深层路径刷新、不存在路径返回 HTTP `404`（禁止回写首页 `200`）、`sitemap.xml` 与 `pagefind/pagefind.js` 可访问。
