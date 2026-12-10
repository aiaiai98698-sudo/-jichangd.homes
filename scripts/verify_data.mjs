#!/usr/bin/env node
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DATA_DIR = path.join(ROOT, 'data')

function readJson(name) {
  return JSON.parse(fs.readFileSync(path.join(DATA_DIR, name), 'utf8'))
}

const config = readJson('site-config.json')
const brands = readJson('brands.json')
const plans = readJson('plans.json')
const clients = readJson('clients.json')
const aiTools = readJson('ai-tools.json')
const resources = readJson('resources.json')
const evidence = readJson('evidence.json')
const keywords = readJson('keywords.json')
const qa = readJson('questions-answers.json')

const assertions = [
  [brands.length === 34, `Expected 34 brands, got ${brands.length}`],
  [brands.filter((b) => b.rank <= 15).length === 15, 'Expected 15 featured brands'],
  [config.buildStats.rawPriceRowCount === 231, `Expected 231 raw price rows, got ${config.buildStats.rawPriceRowCount}`],
  [clients.length === 28, `Expected 28 clients, got ${clients.length}`],
  [aiTools.length === 45, `Expected 45 AI tools, got ${aiTools.length}`],
  [resources.length === 48, `Expected 48 free resources, got ${resources.length}`],
  [evidence.length === 23, `Expected 23 evidence images, got ${evidence.length}`],
  [keywords.length === 2268, `Expected 2268 keyword rows, got ${keywords.length}`],
  [qa.length === 567, `Expected 567 raw Q&A rows, got ${qa.length}`],
]

const gsy = brands.find((b) => b.id === 'guangsuyun')
assertions.push([Boolean(gsy), 'Guangsuyun missing'])
assertions.push([gsy?.planCount === 7, `Guangsuyun expected 7 plans, got ${gsy?.planCount}`])
assertions.push([gsy?.couponCode === 'AMM', `Guangsuyun expected coupon AMM, got ${gsy?.couponCode}`])
assertions.push([
  gsy?.affiliateUrl === 'https://sahude.gsyvipaff.com/#/?code=keqgvT5Y',
  `Guangsuyun affiliate mismatch: ${gsy?.affiliateUrl}`,
])

// Check every evidence file and thumbnail actually exist in docs/public
for (const ev of evidence) {
  const rel = ev.imagePath.replace(/^\//, '')
  const full = path.join(ROOT, 'docs', 'public', rel)
  assertions.push([fs.existsSync(full), `Missing public evidence image: ${rel}`])
  if (ev.thumbPath) {
    const thumbRel = ev.thumbPath.replace(/^\//, '')
    assertions.push([fs.existsSync(path.join(ROOT, 'docs', 'public', thumbRel)), `Missing evidence thumbnail: ${thumbRel}`])
  }
}

// Check every brand markdown page exists
for (const b of brands) {
  const mdPath = path.join(ROOT, 'docs', 'brands', `${b.id}.md`)
  assertions.push([fs.existsSync(mdPath), `Missing brand page: docs/brands/${b.id}.md`])
}

// Check zero machine-local home paths in repo files
const forbiddenHomePattern = new RegExp('/User' + 's/')
function scanNoMachinePaths(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name === 'node_modules' || entry.name === 'dist' || entry.name === 'cache' || entry.name.startsWith('.')) continue
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) {
      scanNoMachinePaths(full)
    } else if (/\.(md|ts|vue|json|mjs|py|css|txt|conf|csv)$/.test(entry.name)) {
      const txt = fs.readFileSync(full, 'utf8')
      if (forbiddenHomePattern.test(txt)) {
        assertions.push([false, `Machine-local home path found in ${path.relative(ROOT, full)}`])
      }
    }
  }
}
scanNoMachinePaths(ROOT)

const failures = assertions.filter(([ok]) => !ok).map(([, msg]) => msg)
if (failures.length > 0) {
  console.error('[verify:data] FAILED:\n' + failures.map((f) => ' - ' + f).join('\n'))
  process.exit(1)
}
console.log(`[verify:data] PASS (${assertions.length} checks verified: 34 brands, ${plans.length} plans, 28 clients, 45 AI, 48 resources, 23 evidence images).`)
