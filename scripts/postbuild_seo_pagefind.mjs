#!/usr/bin/env node
import fs from 'node:fs'
import path from 'node:path'
import { execSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DIST_DIR = path.join(ROOT, 'docs', '.vitepress', 'dist')
const DATA_DIR = path.join(ROOT, 'data')
const SITE_URL = 'https://jichangd.homes'
const isIndexable = process.env.INDEXABLE !== 'false'

function collectHtmlUrls(dir, base = '') {
  const urls = []
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === 'assets' || entry.name === 'pagefind' || entry.name === 'images') continue
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) {
      urls.push(...collectHtmlUrls(full, `${base}/${entry.name}`))
    } else if (entry.name.endsWith('.html')) {
      if (entry.name === '404.html') continue
      if (entry.name === 'index.html') {
        urls.push(base === '' ? '/' : `${base}/`)
      } else {
        urls.push(`${base}/${entry.name.replace(/\.html$/, '')}`)
      }
    }
  }
  return urls.sort()
}

// 1. Run Pagefind CLI on dist
console.log('[postbuild] Running Pagefind indexer...')
execSync(
  `npx pagefind --site "${DIST_DIR}" --output-path "${path.join(DIST_DIR, 'pagefind')}" --root-selector ".VPContent" --exclude-selectors ".jd-footer,.VPNav,.VPSidebar,.jd-breadcrumb"`,
  { stdio: 'inherit', cwd: ROOT }
)

// 2. Sync robots.txt, _headers and .htaccess in dist according to INDEXABLE
const robotsTxt = isIndexable
  ? `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`
  : `User-agent: *\nDisallow: /\n`
fs.writeFileSync(path.join(DIST_DIR, 'robots.txt'), robotsTxt, 'utf8')

const headersTxt = isIndexable
  ? `/*\n  X-Frame-Options: SAMEORIGIN\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n\n/robots.txt\n  Cache-Control: public, max-age=300, must-revalidate\n  Content-Type: text/plain; charset=utf-8\n\n/sitemap.xml\n  Cache-Control: public, max-age=0, must-revalidate\n  Content-Type: application/xml; charset=utf-8\n\n/rss.xml\n  Cache-Control: public, max-age=0, must-revalidate\n  Content-Type: application/xml; charset=utf-8\n\n/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n\n/images/*\n  Cache-Control: public, max-age=2592000\n`
  : `/*\n  X-Frame-Options: DENY\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Robots-Tag: noindex, nofollow\n\n/robots.txt\n  Cache-Control: public, max-age=300\n\n/sitemap.xml\n  Cache-Control: no-store\n\n/rss.xml\n  Cache-Control: no-store\n`
fs.writeFileSync(path.join(DIST_DIR, '_headers'), headersTxt, 'utf8')

const htaccessSrc = path.join(
  ROOT,
  'deployment',
  'apache',
  isIndexable ? '.htaccess.production' : '.htaccess'
)
if (fs.existsSync(htaccessSrc)) {
  fs.copyFileSync(htaccessSrc, path.join(DIST_DIR, '.htaccess'))
}

// 3. Write clean sitemap.xml (excluding noindex pages such as /search/, extracting real per-URL lastmod)
const urls = []
for (const u of collectHtmlUrls(DIST_DIR)) {
  if (u.startsWith('/search')) continue
  const fp = u === '/' ? path.join(DIST_DIR, 'index.html') : u.endsWith('/') ? path.join(DIST_DIR, u.slice(1), 'index.html') : path.join(DIST_DIR, `${u.slice(1)}.html`)
  if (!fs.existsSync(fp)) continue
  const html = fs.readFileSync(fp, 'utf8')
  if (isIndexable && /<meta name="robots" content="[^"]*noindex/i.test(html)) continue
  const dm = html.match(/"dateModified":"(\d{4}-\d{2}-\d{2})/)
  urls.push({ url: u, lastmod: dm ? dm[1] : null })
}
const sitemapXml = isIndexable
  ? `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls
      .map((item) => item.lastmod ? `  <url><loc>${SITE_URL}${item.url}</loc><lastmod>${item.lastmod}</lastmod></url>` : `  <url><loc>${SITE_URL}${item.url}</loc></url>`)
      .join('\n')}\n</urlset>\n`
  : `<?xml version="1.0" encoding="UTF-8"?>\n<!-- Development mode (indexable: false): public indexing disabled -->\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n`
fs.writeFileSync(path.join(DIST_DIR, 'sitemap.xml'), sitemapXml, 'utf8')

// 4. Write rss.xml
const brands = JSON.parse(fs.readFileSync(path.join(DATA_DIR, 'brands.json'), 'utf8'))
const rssItems = [
  {
    title: '光速云机场深度评测：七档套餐、IEPL/IPLC与Clash订阅',
    link: `${SITE_URL}/brands/guangsuyun`,
    desc: '光速云品牌背景、七档套餐、AMM优惠码与08-11/08-19测试证据解析。',
  },
  {
    title: '综合机场推荐与选型指南',
    link: `${SITE_URL}/recommend/`,
    desc: '15家重点商业推荐与全平台设备客户端选型路径。',
  },
  ...brands.slice(1, 15).map((b) => ({
    title: `${b.name} 机场品牌档案评测`,
    link: `${SITE_URL}${b.canonicalUrl}`,
    desc: b.researchFocus,
  })),
]
const rssXml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>机场端 JichangD</title>
    <link>${SITE_URL}/</link>
    <description>机场推荐、客户端指南、套餐评测与网络连接研究。</description>
    <language>zh-CN</language>
    <lastBuildDate>Thu, 10 Dec 2026 03:00:00 +0000</lastBuildDate>
${rssItems
  .map(
    (it) => `    <item>
      <title><![CDATA[${it.title}]]></title>
      <link>${it.link}</link>
      <guid>${it.link}</guid>
      <description><![CDATA[${it.desc}]]></description>
    </item>`
  )
  .join('\n')}
  </channel>
</rss>
`
fs.writeFileSync(path.join(DIST_DIR, 'rss.xml'), rssXml, 'utf8')
console.log(`[postbuild] Completed (indexable=${isIndexable}, totalHtmlRoutes=${urls.length}).`)
