import { createRequire } from 'node:module'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { patchManifest, SOURCE } from './fixtures.mjs'
const { chromium } = createRequire(import.meta.url)(process.env.PW ?? '/Users/sujal/room-decor/studio/node_modules/playwright')
const out = fileURLToPath(new URL('./shots_levels/', import.meta.url))
const dir = fileURLToPath(new URL('../../app/public/models/', import.meta.url))
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true })
const page = await ctx.newPage()
page.setDefaultTimeout(120000)
await page.route(/\/models\/(body|head|eye)\.manifest\.json/, async (route) => {
  const subject = route.request().url().match(/models\/(\w+)\.manifest/)[1]
  const m = patchManifest(subject, JSON.parse(fs.readFileSync(`${dir}${SOURCE[subject] ?? subject}.manifest.json`, 'utf8')))
  await route.fulfill({ json: m })
})
await page.goto('http://localhost:5179/?subject=body&path=head,eye')
await page.waitForSelector('.loading--done', { state: 'attached' })
await page.waitForTimeout(2500)
await page.screenshot({ path: `${out}m1-phone-level.png` })
await page.getByRole('button', { name: /Guide/ }).first().click()
await page.waitForTimeout(800)
await page.screenshot({ path: `${out}m2-phone-guide.png` })
await browser.close()
