import { expect, test } from '@playwright/test'
import { quietAudio } from './quiet-audio'

test.beforeEach(async ({ page }) => { await quietAudio(page) })

test('CP12 muestra local con caché preparada', async ({page, browserName, browser}) => {
  test.skip(browserName !== 'chromium', 'Referencia local de escritorio')
  await page.goto('./')
  await page.getByText('Demo lista sin conexión').waitFor()
  await page.reload()
  await page.locator('.menu').waitFor()
  const menuMs = await page.evaluate(() => performance.now())
  await page.getByText('Demo lista sin conexión').waitFor()
  await page.getByText('Descubre').click()
  async function sample(selector:string) {
    return page.evaluate(async selector => {
      const start = performance.now()
      document.querySelector<HTMLButtonElement>(selector)!.click()
      await new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve())))
      return performance.now() - start
    }, selector)
  }
  const reveal:number[] = [], next:number[] = [], filter:number[] = []
  for (let i=0; i<30; i++) {
    reveal.push(await sample('.primary'))
    next.push(await sample('.primary'))
  }
  await page.getByText('Menú').click()
  await page.getByText('Detective').click()
  for (let i=0; i<30; i++) filter.push(await sample('.options button[aria-pressed]'))
  const p95 = (times:number[]) => [...times].sort((a,b) => a-b)[28]
  const p95ms = [reveal,next,filter].map(p95)
  console.log(JSON.stringify({browser:browser.version(),menuMs,p95ms,reveal,next,filter}))
  expect(menuMs).toBeLessThanOrEqual(3000)
  expect(Math.max(...p95ms)).toBeLessThanOrEqual(200)
})
