import { test, expect } from '@playwright/test'
import { quietAudio } from './quiet-audio'

test.beforeEach(async ({ page }) => { await quietAudio(page) })

test('CP09 recarga y cuatro modos sin red, detección y reparación de caché', async ({page,context}) => {
  test.setTimeout(90000)
  await page.goto('./')
  const ready = page.getByText('Demo lista sin conexión')
  await expect(ready).toBeVisible({timeout:45000})
  await context.setOffline(true)
  await page.reload()
  await expect(ready).toBeVisible({timeout:20000})
  for (const mode of ['Descubre','Silueta','Adivinanzas','Detective']) {
    await page.getByRole('button',{name:mode,exact:true}).click()
    if (mode === 'Adivinanzas') await page.getByText('Difícil').click()
    if (mode === 'Detective') {
      await page.getByRole('searchbox').fill('MÍTICO')
      await page.getByText('Especial · mítico').click()
    }
    await page.getByText('Revelar').click()
    await expect.poll(() => page.locator('.portrait').evaluate(el => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    await page.getByText('Menú').click()
  }
  await page.evaluate(async () => {
    const key = (await caches.keys()).find(key => key.startsWith('pokelu-v1-'))!
    const cache = await caches.open(key)
    await cache.put('./art/pokemon/151.webp',new Response('dañado'))
    navigator.serviceWorker.controller!.postMessage('verify')
  })
  await expect(page.getByText('Reintentar descarga')).toBeVisible({timeout:20000})
  await context.setOffline(false)
  await page.getByText('Reintentar descarga').click()
  await expect(ready).toBeVisible({timeout:20000})
  expect(await page.evaluate(async () => (await caches.match('./art/pokemon/151.webp'))?.text())).toContain('RIFF')
})
