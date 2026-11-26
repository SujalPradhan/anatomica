import { chromium } from 'playwright'
import { fileURLToPath } from 'node:url'
const out = fileURLToPath(new URL('./shots2/', import.meta.url))
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] })
for (const [s, w, h, n] of [['body', 1000, 760, 'body-9-1000w']]) {
  const c = await b.newContext({ viewport: { width: w, height: h } })
  const p = await c.newPage()
  await p.goto('http://localhost:5181/?subject=' + s)
  await p.waitForSelector('.loading--done', { state: 'attached', timeout: 60000 })
  await p.waitForTimeout(2500)
  await p.screenshot({ path: out + n + '.png', timeout: 120000 })
  await c.close()
}
await b.close()
