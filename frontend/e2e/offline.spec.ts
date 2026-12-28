import { test, expect } from '@playwright/test'

test('CP09 recarga y cuatro modos sin red, detección y reparación de caché', async ({page,context}) => {
  await page.goto('./')
  const ready = page.getByText('Demo lista sin conexión')
  await expect(ready).toBeVisible({timeout:15000})
  await context.setOffline(true)
  await page.reload()
  await expect(ready).toBeVisible()
  for (const mode of ['Descubre','Silueta','Adivinanzas','Detective']) {
    await page.getByText(mode).click()
    if (mode === 'Adivinanzas') await page.getByText('Difícil').click()
    if (mode === 'Detective') {
      await page.getByRole('searchbox').fill('FELINO')
      await page.getByText('Animal · gato').click()
    }
    await page.getByText('Revelar').click()
    await expect.poll(() => page.locator('.portrait').evaluate(el => (el as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
    await page.getByText('Menú').click()
  }
  await page.evaluate(async () => {
    const key = (await caches.keys()).find(key => key.startsWith('pokelu-v1-'))!
    const cache = await caches.open(key)
    await cache.put('./art/1.svg',new Response('dañado'))
    navigator.serviceWorker.controller!.postMessage('verify')
  })
  await expect(page.getByText('Reintentar descarga')).toBeVisible()
  await context.setOffline(false)
  await page.getByText('Reintentar descarga').click()
  await expect(ready).toBeVisible()
  expect(await page.evaluate(async () => (await caches.match('./art/1.svg'))?.text())).toContain('<svg')
})
