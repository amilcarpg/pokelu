import { test, expect } from '@playwright/test'

test('CP11 filtros táctiles, teclado y movimiento reducido', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('./')
  await page.getByText('Detective').click()
  const filters = page.getByRole('group', {name:'Filtros'}).getByRole('button')
  await expect(filters).toHaveCount(8)
  await expect(page.locator('section').first()).toHaveCSS('animation-name','none')
  for (const width of [360,390,768,1280]) {
    await page.setViewportSize({width,height:740})
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    expect(await page.locator('section button').evaluateAll(buttons =>
      buttons.every(b => b.clientHeight >= 44 && b.clientWidth >= 44 ||
        (b.getBoundingClientRect().height >= 44 && b.getBoundingClientRect().width >= 44))
    )).toBe(true)
  }
  await page.setViewportSize({width:360,height:740})
  for (const button of await filters.all()) {
    await button.focus()
    await page.keyboard.press('Enter')
    await expect(button).toHaveAttribute('aria-pressed','true')
    await expect(page.locator('.options button').first()).toBeVisible()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(360)
  }
  await page.getByText('Ver candidatos').click()
  await expect(page.locator('.results img')).toHaveCount(151)
  await page.getByText('Menú').click()
  await expect(page.getByRole('button',{name:'Detective'})).toBeFocused()
})

test('CP06 y CP07 seleccionar sugerencias sin aplicar búsquedas automáticamente', async ({page,context}) => {
  await page.goto('./')
  await page.getByText('Demo lista sin conexión').waitFor()
  await context.setOffline(true)
  await page.getByText('Detective').click()
  const input = page.getByRole('searchbox')
  await input.fill('paja')
  await expect(page.getByText('Animal · ave')).toBeVisible()
  await input.fill('volador')
  await expect(page.locator('.options button')).toHaveCount(2)
  await expect(page.getByText('151 candidatos')).toBeVisible()
  await page.getByText('Rasgos · alas').click()
  await expect(page.getByText('20 candidatos',{exact:true})).toBeVisible()
  await input.fill('desconocido')
  await expect(page.getByText('20 candidatos',{exact:true})).toBeVisible()
  await page.getByRole('button',{name:'Borrar búsqueda'}).click()
  await page.getByText('Ver candidatos').click()
  await expect(page.locator('.results img')).toHaveCount(20)
  await page.getByRole('button',{name:'Limpiar'}).click()
  await expect(page.getByText('151 candidatos')).toBeVisible()
  await page.getByRole('button',{name:'Deshacer'}).click()
  await expect(page.getByText('20 candidatos',{exact:true})).toBeVisible()
})
