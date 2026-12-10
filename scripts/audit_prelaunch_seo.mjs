#!/usr/bin/env node
/**
 * V5.0 Pre-Launch Search Engine Infrastructure Auditor
 * Reads built dist HTML/XML via stdlib DOM/XML inspector + runs simulated multi-UA
 * HTTP crawler probes against an isolated preview server, then emits machine-readable
 * reports under reports/ (kept outside docs/public & dist).
 */
import { execSync, spawn } from 'node:child_process'
import fs from 'node:fs'
import net from 'node:net'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const REPORTS_DIR = path.join(ROOT, 'reports')
const IS_INDEXABLE = process.env.INDEXABLE !== 'false'

function getFreePort() {
  return new Promise((resolve, reject) => {
    const srv = net.createServer()
    srv.listen(0, '127.0.0.1', () => {
      const { port } = srv.address()
      srv.close(() => resolve(port))
    })
    srv.on('error', reject)
  })
}

async function waitForServer(url, timeoutMs = 15000) {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(url)
      if (res.ok) return
    } catch {}
    await new Promise((r) => setTimeout(r, 250))
  }
  throw new Error(`Isolated preview failed to respond on ${url}`)
}

function csvCell(val) {
  const s = String(val ?? '')
  return `"${s.replace(/"/g, '""')}"`
}

async function probeCrawlers(baseUrl) {
  const userAgents = [
    { label: 'DesktopBrowser', ua: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36' },
    { label: 'Googlebot-Sim', ua: 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)' },
    { label: 'bingbot-Sim', ua: 'Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)' },
    { label: 'Baiduspider-Sim', ua: 'Mozilla/5.0 (compatible; Baiduspider/2.0; +http://www.baidu.com/search/spider.html)' },
    { label: 'yisouspider-Sim', ua: 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5) AppleWebKit/537.36 YisouSpider' },
  ]
  const routes = ['/', '/recommend/', '/brands/guangsuyun', '/plans/', '/robots.txt', '/sitemap.xml', '/rss.xml', '/og-cover.png', '/non-existent-prelaunch-404-check']
  const results = []
  for (const agent of userAgents) {
    for (const route of routes) {
      const res = await fetch(`${baseUrl}${route}`, { headers: { 'User-Agent': agent.ua }, redirect: 'manual' })
      const body = await res.text()
      const expectedStatus = route === '/non-existent-prelaunch-404-check' ? 404 : 200
      const ok = res.status === expectedStatus && (expectedStatus === 404 || body.length > 10)
      results.push({
        agent: agent.label,
        route,
        status: res.status,
        contentType: res.headers.get('content-type') || '',
        bytes: body.length,
        ok,
      })
    }
  }
  return results
}

async function main() {
  fs.mkdirSync(REPORTS_DIR, { recursive: true })

  // 1. Run Python HTMLParser + ElementTree static DOM/XML/Graph audit
  const rawJson = execSync('python3 scripts/prelaunch_dom_inspector.py', {
    cwd: ROOT,
    env: { ...process.env },
    maxBuffer: 20 * 1024 * 1024,
  }).toString('utf8')
  const domData = JSON.parse(rawJson)

  // 2. Run simulated crawler HTTP checks on isolated VitePress preview
  const port = await getFreePort()
  const baseUrl = `http://127.0.0.1:${port}`
  const proc = spawn('npx', ['vitepress', 'preview', 'docs', '--host', '127.0.0.1', '--port', String(port)], {
    cwd: ROOT,
    stdio: 'ignore',
    detached: false,
  })

  let httpProbes = []
  try {
    await waitForServer(baseUrl)
    httpProbes = await probeCrawlers(baseUrl)
  } finally {
    proc.kill('SIGTERM')
  }

  const failedHttp = httpProbes.filter((p) => !p.ok)
  for (const fp of failedHttp) {
    domData.blockers.push({
      severity: 'S',
      route: fp.route,
      code: 'SIMULATED_CRAWLER_HTTP_FAIL',
      detail: `${fp.agent} got HTTP ${fp.status}`,
    })
  }
  domData.severityCounts = {
    S: domData.blockers.filter((b) => b.severity === 'S').length,
    A: domData.blockers.filter((b) => b.severity === 'A').length,
    B: domData.blockers.filter((b) => b.severity === 'B').length,
  }

  // 3. Write machine-readable JSON & CSV reports (when IS_INDEXABLE=false OR true; save validation & CSVs cleanly)
  const validationPayload = {
    generatedAt: '2026-12-10T13:10:00+08:00',
    domain: 'https://jichangd.homes',
    environmentMode: IS_INDEXABLE ? 'production-candidate (INDEXABLE=true)' : 'development-protected (indexable=false)',
    sitemapErrors: domData.sitemapErrors,
    totalHtmlFiles: domData.totalHtmlFiles,
    validRoutesCount: domData.validRoutesCount,
    sitemapUrlsCount: domData.sitemapUrlsCount,
    orphans: domData.orphans,
    unreachable: domData.unreachable,
    maxClickDepth: domData.maxClickDepth,
    severityCounts: domData.severityCounts,
    blockers: domData.blockers,
    simulatedCrawlerProbesCount: httpProbes.length,
    simulatedCrawlerFailures: failedHttp,
    pages: domData.pages,
  }
  fs.writeFileSync(path.join(REPORTS_DIR, 'prelaunch-seo-validation.json'), JSON.stringify(validationPayload, null, 2), 'utf8')

  // URL inventory CSV
  const invLines = [
    ['route', 'category', 'canonical', 'indexPolicy', 'robotsMeta', 'inSitemap', 'clickDepth', 'inDegreeAll', 'inDegreeMain'].map(csvCell).join(','),
    ...domData.pages.map((p) =>
      [p.route, p.category, p.canonical, p.indexPolicy, p.robots, p.inSitemap, p.clickDepth ?? 'N/A', p.inDegreeAll, p.inDegreeMain]
        .map(csvCell)
        .join(',')
    ),
  ]
  fs.writeFileSync(path.join(REPORTS_DIR, 'site-url-inventory.csv'), invLines.join('\n') + '\n', 'utf8')

  // Content depth CSV
  const depthLines = [
    ['route', 'category', 'hanBuilt', 'hanSource', 'minHanPolicy', 'depthStatus', 'h2Count', 'tablesCount', 'detailsCount', 'policyReason'].map(csvCell).join(','),
    ...domData.pages.map((p) =>
      [p.route, p.category, p.hanBuilt, p.hanSource, p.minHanPolicy, p.depthStatus, p.h2Count, p.tablesCount, p.detailsCount, p.policyReason]
        .map(csvCell)
        .join(',')
    ),
  ]
  fs.writeFileSync(path.join(REPORTS_DIR, 'site-content-depth-audit.csv'), depthLines.join('\n') + '\n', 'utf8')

  // Content repair queue JSON (any BELOW_THRESHOLD items, or clean empty queue)
  const repairQueue = domData.pages
    .filter((p) => p.depthStatus !== 'PASS')
    .map((p) => ({ route: p.route, category: p.category, hanBuilt: p.hanBuilt, minHanPolicy: p.minHanPolicy, reason: p.policyReason }))
  fs.writeFileSync(path.join(REPORTS_DIR, 'content-repair-queue.json'), JSON.stringify({ generatedAt: '2026-12-10T13:10:00+08:00', count: repairQueue.length, items: repairQueue }, null, 2), 'utf8')

  const sCount = domData.severityCounts.S
  const aCount = domData.severityCounts.A
  const bCount = domData.severityCounts.B

  console.log(
    `[verify:prelaunch] mode=${IS_INDEXABLE ? 'prod-candidate' : 'dev-protected'} | HTML=${domData.totalHtmlFiles} | Sitemap=${domData.sitemapUrlsCount} | Orphans=${domData.orphans.length} | MaxDepth=${domData.maxClickDepth} | HTTP_Probes=${httpProbes.length} (fail=${failedHttp.length}) | Blockers S=${sCount} A=${aCount} B=${bCount}`
  )

  if (sCount > 0 || aCount > 0 || domData.sitemapErrors.length > 0) {
    console.error('[verify:prelaunch] BLOCKERS DETECTED:', JSON.stringify({ sitemapErrors: domData.sitemapErrors, blockers: domData.blockers.filter((b) => b.severity === 'S' || b.severity === 'A').slice(0, 15) }, null, 2))
    process.exit(1)
  }
}

main().catch((err) => {
  console.error(err)
  process.exit(1)
})
