# HANDOFF｜机场端 JichangD 交付与上线切换指南

## 1. 本地预览方式
在项目根目录运行以下命令即可在本地启动静态预览（切记勿提交或推送至公开仓库，除非获得明确授权）：

```bash
npm run preview
# 默认本地预览地址：http://localhost:4173
```

## 2. 授权上线切换步骤（当前未执行）
当您明确授权切换至可索引状态并准备部署到 Apache 或 Cloudflare Pages 时：

1. **生成可索引生产构建：**
   ```bash
   INDEXABLE=true npm run build && INDEXABLE=true npm run verify:seo
   ```
   此时会自动输出：
   - 所有公开页面 `<meta name="robots" content="index, follow">`（`404.html` 仍保持 `noindex, nofollow`）
   - `docs/.vitepress/dist/robots.txt` 允许抓取并指向 `https://jichangd.homes/sitemap.xml`
   - `docs/.vitepress/dist/sitemap.xml` 包含全部 93 条规范 URL 与 `lastmod`
   - `docs/.vitepress/dist/_headers` 移除 `X-Robots-Tag: noindex, nofollow`

2. **Apache 首选部署参考：**
   - 将 `docs/.vitepress/dist/` 部署至服务器 `DocumentRoot`；
   - 使用 `deployment/apache/.htaccess` 与 `deployment/apache/vhost-jichangd.conf`（上线时移除 `.htaccess` 中的 `X-Robots-Tag` 并启用 HTTPS/非 www 301）。

3. **Cloudflare Pages 备用部署参考：**
   - 详见 `deployment/cloudflare/DEPLOY-CLOUDFLARE.md`（构建命令改为 `INDEXABLE=true npm run build`，输出目录 `docs/.vitepress/dist`）。

## 3. 增量维护约定
- 源母档案（7 份 TXT 与两份原始图片目录）未被修改，新增或调整数据时建议先更新外部源档案或 `data/*.json`，再运行 `npm run verify`。
