#!/usr/bin/env node
/**
 * Optional IndexNow submission helper for https://jichangd.homes
 * Safe by default: runs in --dry-run mode unless --live is explicitly passed
 * AND INDEXABLE=true AND INDEXNOW_KEY env + public key file both validate.
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DIST_DIR = path.join(ROOT, 'docs', '.vitepress', 'dist')
const HOST = 'jichangd.homes'
const SITE_URL = `https://${HOST}`
const args = new Set(process.argv.slice(2))
const isLive = args.has('--live')

function extractSitemapUrls(xmlPath) {
  if (!fs.existsSync(xmlPath)) return []
  const xml = fs.readFileSync(xmlPath, 'utf8')
  return Array.from(new Set(Array.from(xml.matchAll(/<loc>([^<]+)<\/loc>/g)).map((m) => m[1])))
}

async function main() {
  const key = (process.env.INDEXNOW_KEY || '').trim()
  const urls = extractSitemapUrls(path.join(DIST_DIR, 'sitemap.xml'))
  const filtered = urls.filter((u) => u.startsWith(`${SITE_URL}/`))

  const payload = {
    host: HOST,
    key: key ? `${key.slice(0, 4)}***` : '<MISSING_INDEXNOW_KEY>',
    keyLocation: key ? `${SITE_URL}/${key}.txt` : `${SITE_URL}/<KEY>.txt`,
    urlCount: filtered.length,
    sampleUrls: filtered.slice(0, 5),
  }

  if (!isLive) {
    console.log('[indexnow] DRY-RUN MODE (no external request sent). Payload preview:')
    console.log(JSON.stringify(payload, null, 2))
    console.log('[indexnow] To submit after live production launch: INDEXABLE=true INDEXNOW_KEY=<your_key> node scripts/indexnow_submit.mjs --live')
    return
  }

  if (process.env.INDEXABLE === 'false') {
    throw new Error('Blocked: refusing live IndexNow submission while INDEXABLE === "false".')
  }
  if (!key || !/^[a-zA-Z0-9-]{8,128}$/.test(key)) {
    throw new Error('Blocked: valid INDEXNOW_KEY environment variable is required.')
  }
  const keyFile = path.join(ROOT, 'docs', 'public', `${key}.txt`)
  if (!fs.existsSync(keyFile) || fs.readFileSync(keyFile, 'utf8').trim() !== key) {
    throw new Error(`Blocked: public key file docs/public/${key}.txt missing or content mismatch.`)
  }
  if (filtered.length === 0) {
    throw new Error('Blocked: dist/sitemap.xml contains 0 canonical URLs (build with INDEXABLE=true first).')
  }

  const res = await fetch('https://api.indexnow.org/indexnow', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({
      host: HOST,
      key,
      keyLocation: `${SITE_URL}/${key}.txt`,
      urlList: filtered,
    }),
  })
  console.log(`[indexnow] HTTP ${res.status} (${res.statusText}) for ${filtered.length} URLs.`)
  if (!res.ok) process.exit(1)
}

main().catch((err) => {
  console.error(`[indexnow] ${err.message}`)
  process.exit(1)
})
