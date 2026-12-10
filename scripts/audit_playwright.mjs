#!/usr/bin/env node
import net from 'node:net'
import path from 'node:path'
import { spawn } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')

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
  throw new Error(`Preview server failed to respond within ${timeoutMs}ms`)
}

async function main() {
  const port = await getFreePort()
  const baseUrl = `http://127.0.0.1:${port}`
  console.log(`[playwright] Starting isolated VitePress preview on ${baseUrl}...`)

  const proc = spawn('npx', ['vitepress', 'preview', 'docs', '--host', '127.0.0.1', '--port', String(port)], {
    cwd: ROOT,
    stdio: 'ignore',
    detached: false,
  })

  const errors = []
  let browser
  try {
    await waitForServer(baseUrl)
    try {
      browser = await chromium.launch({ headless: true })
    } catch {
      browser = await chromium.launch({ headless: true, channel: 'chrome' })
    }
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
    const page = await context.newPage()

    let ignoreNext404Console = false
    page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        if (ignoreNext404Console && msg.text().includes('404')) return
        errors.push(`console.error: ${msg.text()}`)
      }
    })

    // 1. Check multi-viewport layout & zero horizontal overflow on key pages
    const viewports = [
      { name: '375', width: 375, height: 812 },
      { name: '390', width: 390, height: 844 },
      { name: '768', width: 768, height: 1024 },
      { name: '1280', width: 1280, height: 800 },
      { name: '1440', width: 1440, height: 900 },
    ]
    const routes = ['/', '/brands/', '/brands/guangsuyun', '/recommend/iepl-iplc', '/devices/windows', '/clients/', '/compatibility/', '/diagnostics/', '/compare/', '/compare/guangsuyun-vs-twilight', '/lab/', '/search/']

    for (const vp of viewports) {
      await page.setViewportSize({ width: vp.width, height: vp.height })
      for (const route of routes) {
        await page.goto(`${baseUrl}${route}`, { waitUntil: 'networkidle' })
        const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
        if (overflow > 2) {
          errors.push(`Horizontal overflow (${overflow}px) at ${vp.name}px on ${route}`)
        }
      }
    }

    // 2. Interactive checks at 1440px
    await page.setViewportSize({ width: 1440, height: 900 })
    await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' })
    await page.getByRole('tab', { name: /macOS/i }).click()
    const railText = await page.locator('.jd-rail-detail-title').innerText()
    if (!railText.includes('macOS')) errors.push('Home device rail switch to macOS failed')

    // Check Guangsuyun fixed 4 plans on home
    const fixedCards = await page.locator('.jd-fixed-plan-row').count()
    if (fixedCards !== 4) errors.push(`Expected 4 fixed Guangsuyun plans on home, got ${fixedCards}`)

    // Check top-level navbar click navigates to Level-1 pillar (/recommend/)
    await page.locator('.VPNavBarMenuGroup > .button', { hasText: '机场推荐' }).click()
    await page.waitForURL('**/recommend/', { timeout: 5000 })

    // 3. Compatibility workbench check
    await page.goto(`${baseUrl}/compatibility/`, { waitUntil: 'networkidle' })
    await page.selectOption('#compat-brand', 'invisible')
    const compatText = await page.locator('.jd-verdict-box').innerText()
    if (!compatText.includes('不支持第三方订阅')) errors.push('Compatibility workbench check for 隐形人 failed')

    // 4. Diagnostics wizard check
    await page.goto(`${baseUrl}/diagnostics/`, { waitUntil: 'networkidle' })
    await page.getByRole('button', { name: /下一步/ }).click()
    await page.getByRole('button', { name: /生成分步检查步骤/ }).click()
    const checkCards = await page.locator('.jd-chk-card').count()
    if (checkCards < 3) errors.push(`Diagnostics wizard expected >=3 check cards, got ${checkCards}`)

    // 5. Compare calculator check
    await page.goto(`${baseUrl}/compare/`, { waitUntil: 'networkidle' })
    const calcTxt = await page.locator('.jd-calc-result').innerText()
    if (!calcTxt.includes('¥0.149')) errors.push(`Compare calculator expected ¥0.149/GB for Guangsuyun 极速版, got: ${calcTxt}`)

    // 6. Pagefind search verification across all 11 required test terms
    await page.goto(`${baseUrl}/search/`, { waitUntil: 'networkidle' })
    await page.waitForSelector('.jd-engine-status:has-text("Pagefind")', { timeout: 10000 })
    const testTerms = ['光速云', 'Roxi', '99元年付', 'Clash', 'Shadowrocket', 'Windows', 'ChatGPT', '免费SEO工具', 'IEPL', '订阅失败', '节点超时']
    for (const term of testTerms) {
      await page.fill('.jd-search-input', term)
      await page.click('button:has-text("搜索全站")')
      await page.waitForSelector('.jd-hit-card', { timeout: 5000 })
      const hitCount = await page.locator('.jd-hit-card').count()
      if (hitCount < 1) {
        errors.push(`Pagefind search returned 0 hits for required query: "${term}"`)
      }
    }
    // Verify native Pagefind category filter tab on /search/
    await page.fill('.jd-search-input', '光速云')
    await page.locator('.jd-cat-btn', { hasText: '机场品牌' }).click()
    await page.waitForSelector('.jd-hit-card', { timeout: 5000 })
    const filteredHits = await page.locator('.jd-hit-card').count()
    if (filteredHits < 1) {
      errors.push('Pagefind category filter "机场品牌" returned 0 hits for 光速云')
    }

    // 7. 404 check
    ignoreNext404Console = true
    const res404 = await page.goto(`${baseUrl}/non-existent-test-page-xyz/`, { waitUntil: 'networkidle' })
    if (res404 && res404.status() !== 404) {
      errors.push(`Expected HTTP 404 for unknown route, got ${res404.status()}`)
    }

    if (errors.length > 0) {
      console.error(`[playwright] FAILED (${errors.length} issues):\n` + errors.map((e) => ' - ' + e).join('\n'))
      process.exitCode = 1
    } else {
      console.log(`[playwright] PASS (5 viewports x 10 routes, 0 console errors, 0 overflow, 11 Pagefind queries & all 4 workbenches verified on ${baseUrl}).`)
    }
  } finally {
    if (browser) await browser.close()
    proc.kill('SIGTERM')
  }
}

main()
