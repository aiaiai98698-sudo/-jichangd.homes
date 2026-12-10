#!/usr/bin/env node
import fs from 'node:fs'
import path from 'node:path'
import { execSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const DIST_DIR = path.join(ROOT, 'docs', '.vitepress', 'dist')

console.log('[prelaunch] Step 1/3: Building default production build (indexable: true)...')
execSync('npm run verify && npm run verify:prelaunch', {
  cwd: ROOT,
  stdio: 'inherit',
  env: { ...process.env, INDEXABLE: 'true' },
})

const sm = fs.readFileSync(path.join(DIST_DIR, 'sitemap.xml'), 'utf8')
const locs = Array.from(sm.matchAll(/<loc>([^<]+)<\/loc>/g)).map((m) => m[1])
const uniqueLocs = new Set(locs)
const robots = fs.readFileSync(path.join(DIST_DIR, 'robots.txt'), 'utf8')
const headers = fs.readFileSync(path.join(DIST_DIR, '_headers'), 'utf8')
const htaccess = fs.readFileSync(path.join(DIST_DIR, '.htaccess'), 'utf8')

if (locs.length === 0 || locs.length !== uniqueLocs.size) {
  throw new Error(`Invalid production sitemap count: ${locs.length} vs unique ${uniqueLocs.size}`)
}
if (!robots.includes('Allow: /') || !robots.includes('Sitemap: https://jichangd.homes/sitemap.xml')) {
  throw new Error('Production robots.txt missing Allow or Sitemap')
}
if (headers.includes('X-Robots-Tag: noindex')) {
  throw new Error('Production _headers must not emit X-Robots-Tag: noindex')
}
if (htaccess.includes('X-Robots-Tag') || !htaccess.includes('https://jichangd.homes%{REQUEST_URI}')) {
  throw new Error('Production .htaccess must strip X-Robots-Tag and enable HTTPS/non-www 301')
}
console.log(`[prelaunch] Production candidate verified: ${locs.length} unique Sitemap URLs, clean robots.txt & _headers.`)

console.log('[prelaunch] Step 2/3: Checking INDEXABLE=false staging/preview safeguard...')
execSync('npm run verify', {
  cwd: ROOT,
  stdio: 'inherit',
  env: { ...process.env, INDEXABLE: 'false' },
})
console.log('[prelaunch] Step 3/3: Restoring default production build (indexable: true)...')
execSync('npm run verify && npm run verify:prelaunch', {
  cwd: ROOT,
  stdio: 'inherit',
  env: { ...process.env, INDEXABLE: 'true' },
})
