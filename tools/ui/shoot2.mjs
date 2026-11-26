import { chromium } from 'playwright'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'

const out = fileURLToPath(new URL('./shots2/', import.meta.url))
fs.mkdirSync(out, { recursive: true })
const base = process.env.BASE ?? 'http://localhost:5181/?subject='
const subjects = (process.env.SUBJECTS ?? 'body,plane').split(',')
const queries = { body: 'heart', plane: 'engine', cell: 'mitochondri', earth: 'core', solar: 'sun' }
const asks = { body: 'What does the heart do?', plane: 'What do the engines do?', cell: 'What does the mitochondrion do?', earth: 'What is the core?', solar: 'Tell me about the sun' }
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })

async function open(ctx, subject, name) {
  const page = await ctx.newPage()
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) console.log(name, m.type(), m.text().slice(0, 200)) })
  page.on('pageerror', (e) => console.log(name, 'pageerror', e.message))
  await page.goto(base + subject)
  await page.waitForSelector('.loading--done', { state: 'attached', timeout: 60000 })
  await page.waitForTimeout(2500)
  return page
}

async function explode(page, v) {
  await page.locator('input[aria-label="Explode amount"]').evaluate((el, val) => {
    const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set
    set.call(el, String(val))
    el.dispatchEvent(new Event('input', { bubbles: true }))
    el.dispatchEvent(new Event('change', { bubbles: true }))
  }, v)
}

for (const subject of subjects) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 })
  const page = await open(ctx, subject, subject)
  await page.screenshot({ path: `${out}${subject}-1-assembled.png` })
  await explode(page, 1)
  await page.waitForTimeout(3500)
  await page.screenshot({ path: `${out}${subject}-2-exploded.png` })
  await explode(page, 0)
  await page.waitForTimeout(2500)
  await page.keyboard.press('/')
  await page.keyboard.type(queries[subject])
  await page.waitForTimeout(400)
  await page.keyboard.press('Enter')
  await page.waitForTimeout(3000)
  await page.screenshot({ path: `${out}${subject}-3-selected.png` })
  await page.getByRole('tab', { name: 'Guide' }).click()
  await page.getByRole('button', { name: /Take a tour/ }).click()
  await page.waitForTimeout(1500)
  await page.screenshot({ path: `${out}${subject}-4-guide-loading.png` })
  await page.waitForSelector('.step__say', { timeout: 15000 })
  for (let i = 0; i < 4; i++) {
    await page.getByRole('button', { name: /^Next/ }).click()
    await page.waitForTimeout(600)
  }
  await page.waitForTimeout(3000)
  await page.screenshot({ path: `${out}${subject}-5-guide-tour.png` })
  await page.locator('.ask input').fill(asks[subject])
  await page.keyboard.press('Enter')
  await page.waitForSelector('.bubble--guide p', { timeout: 15000 })
  await page.waitForTimeout(3000)
  await page.screenshot({ path: `${out}${subject}-6-guide-chat.png` })
  await ctx.close()

  const m = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true })
  const mp = await open(m, subject, subject + '-phone')
  await mp.screenshot({ path: `${out}${subject}-7-phone.png` })
  await mp.getByRole('button', { name: /Guide/ }).first().click()
  await mp.waitForTimeout(600)
  await mp.getByRole('button', { name: /Take a tour/ }).click()
  await mp.waitForSelector('.step__say', { timeout: 15000 })
  await mp.getByRole('button', { name: /^Next/ }).click()
  await mp.waitForTimeout(3500)
  await mp.screenshot({ path: `${out}${subject}-8-phone-guide.png` })
  await m.close()
}
await browser.close()
