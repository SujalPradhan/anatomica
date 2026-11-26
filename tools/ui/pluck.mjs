import { createRequire } from 'node:module'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { patchManifest, SOURCE } from './fixtures.mjs'

const require = createRequire(import.meta.url)
const { chromium } = require(process.env.PW ?? '/Users/sujal/room-decor/studio/node_modules/playwright')
const out = fileURLToPath(new URL('./shots_levels/', import.meta.url))
fs.mkdirSync(out, { recursive: true })
const dir = fileURLToPath(new URL('../../app/public/models/', import.meta.url))
const base = process.env.BASE ?? 'http://localhost:5179/'

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] })

async function newPage(ctxOpts = { viewport: { width: 1200, height: 760 } }) {
  const ctx = await browser.newContext(ctxOpts)
  const page = await ctx.newPage()
  page.setDefaultTimeout(120000)
  page.on('console', (m) => { if (['error'].includes(m.type())) console.log('console', m.text().slice(0, 200)) })
  page.on('pageerror', (e) => console.log('pageerror', e.message))
  await page.route(/\/models\/(body|head|eye)\.manifest\.json/, async (route) => {
    const subject = route.request().url().match(/models\/(\w+)\.manifest/)[1]
    const src = SOURCE[subject] ?? subject
    const m = patchManifest(subject, JSON.parse(fs.readFileSync(`${dir}${src}.manifest.json`, 'utf8')))
    await route.fulfill({ json: m })
  })
  await page.addInitScript(() => {
    window.__played = []
    const orig = HTMLMediaElement.prototype.play
    HTMLMediaElement.prototype.play = function () { window.__played.push(this.src.slice(0, 20)); return orig.call(this) }
  })
  return page
}

const ready = (page) => page.waitForSelector('.loading--done', { state: 'attached', timeout: 60000 })
const log = (...a) => console.log(...a)

let page = await newPage()
await page.goto(base + '?subject=body')
await ready(page)
await page.waitForTimeout(2000)
await page.keyboard.press('/')
await page.keyboard.type('liver')
await page.keyboard.press('Enter')
await page.waitForTimeout(2500)
const box = await page.locator('canvas').boundingBox()
await page.screenshot({ path: `${out}p1-before.png` })
const cx = box.x + box.width / 2, cy = box.y + box.height / 2
const find = await page.evaluate(() => 0)
// locate the selected part by scanning outlined pixels is brittle; use hover label scan
let hit = [cx, cy]
await page.mouse.move(cx, cy)
await page.waitForTimeout(1500)
log('hover at center:', await page.locator('.hover-label').innerText())
log('liver hit at', hit)
if (hit) {
  await page.mouse.move(hit[0], hit[1])
  await page.mouse.down()
  for (let i = 1; i <= 12; i++) { await page.mouse.move(hit[0] + i * 14, hit[1] - i * 6); await page.waitForTimeout(30) }
  await page.mouse.up()
  await page.waitForTimeout(800)
    await page.screenshot({ path: `${out}p2-after.png` })
  log('put back visible:', await page.getByRole('button', { name: /Put back/ }).count())
  await page.getByRole('button', { name: /Put back/ }).click()
  await page.waitForTimeout(600)
  log('put back after click:', await page.getByRole('button', { name: /Put back/ }).count())
  // orbit elsewhere still works
  await page.mouse.move(cx - 450, cy - 300)
  await page.mouse.down(); await page.mouse.move(cx - 350, cy - 300, { steps: 6 }); await page.mouse.up()
  await page.screenshot({ path: `${out}p3-orbit.png` })
}
await browser.close()
