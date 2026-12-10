#!/usr/bin/env node
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DIST_DIR = path.join(ROOT, 'docs', '.vitepress', 'dist')
const isIndexable = process.env.INDEXABLE !== 'false'

function walkHtml(dir) {
  const out = []
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === 'assets' || e.name === 'pagefind' || e.name === 'images') continue
    const full = path.join(dir, e.name)
    if (e.isDirectory()) out.push(...walkHtml(full))
    else if (e.name.endsWith('.html')) out.push(full)
  }
  return out
}

const htmlFiles = walkHtml(DIST_DIR)
const errors = []
const titles = new Map()

const forbiddenLegacyDomains = ['jichangsou', 'jichangrong', 'jichangcha', 'jichangpai', 'jichanga']

for (const file of htmlFiles) {
  const rel = path.relative(DIST_DIR, file)
  const html = fs.readFileSync(file, 'utf8')
  const is404 = rel === '404.html'

  // Check title & description
  const titleM = html.match(/<title>([^<]+)<\/title>/)
  if (!titleM) errors.push(`${rel}: missing <title>`)
  else {
    const t = titleM[1]
    if (!is404) {
      if (titles.has(t)) errors.push(`${rel}: duplicate <title> with ${titles.get(t)} (${t})`)
      titles.set(t, rel)
    }
  }

  if (!/<meta name="description" content="[^"]+">/.test(html)) {
    errors.push(`${rel}: missing meta description`)
  }

  // Canonical
  const canonM = html.match(/<link rel="canonical" href="([^"]+)">/)
  if (!canonM) errors.push(`${rel}: missing canonical link`)
  else if (!canonM[1].startsWith('https://jichangd.homes/')) {
    errors.push(`${rel}: invalid canonical domain ${canonM[1]}`)
  }

  // Robots indexable verification (respect per-page noindex e.g. /search/)
  const isSearchNoindex = rel.startsWith('search/')
  const robM = html.match(/<meta name="robots" content="([^"]+)">/)
  if (!robM) {
    errors.push(`${rel}: missing robots meta`)
  } else {
    const expected = !isIndexable || is404 || isSearchNoindex ? 'noindex, nofollow' : 'index, follow'
    if (robM[1] !== expected) {
      errors.push(`${rel}: expected robots "${expected}", got "${robM[1]}"`)
    }
  }

  // Logo alt check (must not emit empty alt on /logo.svg)
  if (/<img[^>]*src="\/logo\.svg"[^>]*\salt(?:=["']["']|\s|>)/.test(html)) {
    errors.push(`${rel}: /logo.svg missing descriptive alt text`)
  }

  // BreadcrumbList validation: no raw English directory names & last item === canonical
  if (!is404 && canonM) {
    const bcMatches = Array.from(html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g))
    for (const m of bcMatches) {
      try {
        const obj = JSON.parse(m[1])
        if (obj['@type'] === 'BreadcrumbList' && Array.isArray(obj.itemListElement)) {
          const items = obj.itemListElement
          for (const el of items) {
            if (/^[a-z0-9-]+$/.test(el.name || '')) {
              errors.push(`${rel}: BreadcrumbList contains raw English slug "${el.name}"`)
            }
          }
          const last = items[items.length - 1]
          if (last && last.item !== canonM[1]) {
            errors.push(`${rel}: BreadcrumbList last item (${last.item}) != canonical (${canonM[1]})`)
          }
        }
      } catch (e) {
        errors.push(`${rel}: invalid JSON-LD (${e.message})`)
      }
    }
  }

  // Check legacy domains never leaked
  for (const leg of forbiddenLegacyDomains) {
    if (html.toLowerCase().includes(leg)) {
      errors.push(`${rel}: contains forbidden legacy string "${leg}"`)
    }
  }

  // Extract main content area to verify H1, duplicate H2, and unparsed **
  const mainM = html.match(/<main[^>]*>([\s\S]*?)<\/main>/) || html.match(/<div class="vp-doc[^"]*">([\s\S]*?)<\/div>/)
  if (mainM) {
    const mainHtml = mainM[1]
    const h1Count = (mainHtml.match(/<h1\b/g) || []).length
    if (h1Count !== 1 && !is404) {
      errors.push(`${rel}: expected 1 <h1> in main, got ${h1Count}`)
    }
    const h2Texts = Array.from(mainHtml.matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/g)).map((m) =>
      m[1].replace(/<[^>]+>/g, '').trim()
    )
    const seenH2 = new Set()
    for (const h of h2Texts) {
      if (seenH2.has(h)) errors.push(`${rel}: duplicate <h2> "${h}"`)
      seenH2.add(h)
    }
    // Check unparsed ** in visible text outside script/style
    const plainText = mainHtml
      .replace(/<script[\s\S]*?<\/script>/g, '')
      .replace(/<style[\s\S]*?<\/style>/g, '')
      .replace(/<[^>]+>/g, ' ')
    if (/\*\*[^*\n]{2,40}\*\*/.test(plainText)) {
      errors.push(`${rel}: contains unparsed markdown **bold**`)
    }

    // Check internal href targets exist AND no trailing-slash leaf links
    const hrefs = Array.from(mainHtml.matchAll(/href="(\/[^"#?]*)(?:#[^"]*)?"/g)).map((m) => m[1])
    for (const href of hrefs) {
      if (href === '/') continue
      const clean = href.replace(/^\//, '').replace(/\/$/, '')
      const c1 = path.join(DIST_DIR, clean, 'index.html')
      const c2 = path.join(DIST_DIR, `${clean}.html`)
      const c3 = path.join(DIST_DIR, clean)
      if (!fs.existsSync(c1) && !fs.existsSync(c2) && !fs.existsSync(c3)) {
        errors.push(`${rel}: broken internal link "${href}"`)
      } else if (href.endsWith('/') && fs.existsSync(c2) && !fs.existsSync(c1)) {
        errors.push(`${rel}: trailing-slash link "${href}" mismatches leaf canonical "/${clean}"`)
      }
    }
  }
}

// Check required generated root assets
for (const reqFile of ['robots.txt', 'sitemap.xml', 'rss.xml', '404.html', '.htaccess', 'pagefind/pagefind.js', 'logo.svg', 'favicon.svg', 'og-cover.svg', 'og-cover.png']) {
  if (!fs.existsSync(path.join(DIST_DIR, reqFile))) {
    errors.push(`Missing required dist asset: ${reqFile}`)
  }
}

if (errors.length > 0) {
  console.error(`[verify:seo] FAILED (${errors.length} issues):\n` + errors.slice(0, 30).map((e) => ' - ' + e).join('\n'))
  process.exit(1)
}
console.log(`[verify:seo] PASS (${htmlFiles.length} HTML pages audited; indexable=${isIndexable}; 0 errors).`)
