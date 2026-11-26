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


async function timeline(page, label, ms) {
  const t0 = Date.now()
  let last = ''
  while (Date.now() - t0 < ms) {
    const st = await page.evaluate(() => ({
      url: location.search,
      step: document.querySelector('.step__count')?.textContent ?? '',
      speaking: !!document.querySelector('.step--speaking'),
      prep: !!document.querySelector('.step__prep'),
      played: window.__played.length,
      mode: document.querySelector('.step__mode')?.textContent ?? '',
    }))
    const line = JSON.stringify(st)
    if (line !== last) log(label, Math.round((Date.now() - t0) / 100) / 10 + 's', line)
    last = line
    await page.waitForTimeout(250)
  }
}

let page
if (process.env.FULL) {
page = await newPage()
await page.goto(base + '?subject=body')
await ready(page)
await page.waitForTimeout(1500)
await page.getByRole('tab', { name: 'Guide' }).click()
log('voice toggle aria:', await page.getByRole('button', { name: /Mute voice/ }).count())
await page.getByRole('button', { name: /Take a tour/ }).click()
await timeline(page, 'tour', 60000)
await page.screenshot({ path: `${out}g1-tour-end.png` })

await page.getByRole('button', { name: /Mute voice/ }).click()
log('stored pref:', await page.evaluate(() => localStorage.getItem('anatomica.voice')))
await page.reload()
await ready(page)
log('after reload, muted button present:', await page.getByRole('tab', { name: 'Guide' }).click().then(() => page.getByRole('button', { name: /Turn voice on/ }).count()))
await page.evaluate(() => localStorage.removeItem('anatomica.voice'))

await page.context().close()
}
page = await newPage()
await page.route('**/api/tts', (r) => r.fulfill({ status: 503, json: { error: 'voice disabled' } }))
await page.goto(base + '?subject=body')
await ready(page)
await page.getByRole('tab', { name: 'Guide' }).click()
await page.getByRole('button', { name: /Take a tour/ }).click()
await timeline(page, 'ttsfail', 6000)
await page.getByRole('button', { name: /^Next/ }).click()
await timeline(page, 'ttsfail-next', 4000)
await page.context().close()

page = await newPage()
await page.goto(base + '?subject=body')
await ready(page)
await page.keyboard.press('/')
await page.keyboard.type('heart')
await page.keyboard.press('Enter')
await page.waitForTimeout(1500)
await page.getByRole('button', { name: /Deep dive/ }).click()
await timeline(page, 'dive', 60000)
await page.screenshot({ path: `${out}g2-dive-end.png` })
await browser.close()
