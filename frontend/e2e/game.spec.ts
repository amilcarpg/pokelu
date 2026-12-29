import { test, expect } from '@playwright/test'
import demo from '../src/demo.json' with { type: 'json' }
import clues from '../src/demo-riddles.json' with { type: 'json' }



test.beforeEach(async ({ page }, info) => {
  if (info.title.startsWith('CP10')) await page.route('**/art/*.svg', route => route.abort())
  page.on('pageerror', error => { throw error })
  await page.goto('./')
})

test('CP11 menú adaptable', async ({ page }, info) => {
  for (const width of [1280,768,390,360]) {
    await page.setViewportSize({width, height:800})
    await expect(page.locator('.menu').getByRole('button')).toHaveCount(4)
    await page.evaluate(() => document.fonts.ready)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
    if (info.project.name === 'chromium') await page.screenshot({path:'test-results/menu'+width+'.png'})
  }
})

for (const mode of ['Descubre','Silueta','Adivinanzas']) {
  test('Ronda completa de ' + mode, async ({ page }) => {
    await page.getByText(mode).click()
    if (mode === 'Adivinanzas') await page.getByText('Fácil').click()
    const seen = new Set()
    for (let i = 0; i < 3; i++) {
      await expect(page.getByText(/^(Mimo|Brisa|Pipo)$/)).toHaveCount(0)
      if (mode === 'Silueta') await expect(page.locator('.portrait')).toHaveCSS('filter','brightness(0)')
      if (mode === 'Adivinanzas') await expect(page.locator('img')).toHaveCount(0)
      await page.getByRole('button',{name: mode === 'Descubre' ? 'Mostrar respuesta' : 'Revelar'}).click()
      await expect(page.locator('.portrait')).toHaveCSS('filter','none')
      seen.add(await page.locator('h3').innerText())
      await page.getByText(i === 2 ? 'Nueva ronda' : 'Siguiente').click()
    }
    expect(seen.size).toBe(3)
    await page.getByText('Menú').click()
    await expect(page.getByText(mode)).toBeVisible()
  })
}

test('CP04 cada pista revela la respuesta correcta en los tres niveles', async ({page}) => {
  await page.setViewportSize({width:360,height:740})
  await page.getByText('Adivinanzas').click()
  for (const level of ['Fácil','Intermedia','Difícil']) {
    await page.getByRole('button',{name:level,exact:true}).click()
    const seen = new Set<number>()
    for (let i=0; i<demo.entries.length; i++) {
      const text = await page.locator('.stage h3').innerText()
      const group = clues.entries.find(row => row.riddles.some(c => c.difficulty === level && c.text === text))
      const answer = demo.entries.find(row => row.id === group?.id)!
      expect(answer).toBeDefined()
      expect(seen.has(answer.id)).toBe(false)
      seen.add(answer.id)
      await expect(page.locator('.stage img')).toHaveCount(0)
      await expect(page.locator('.stage')).not.toContainText(answer.name)
      await page.getByText('Revelar').click()
      await expect(page.locator('.stage h3')).toHaveText(answer.name)
      await expect(page.getByRole('img',{name:answer.name})).toHaveAttribute('src','/pokelu/'+answer.image)
      await expect(page.locator('.answered')).toHaveText(text)
      await page.getByText(i+1 === demo.entries.length ? 'Nueva ronda' : 'Siguiente').click()
    }
  }
})

test('CP06 y CP07 pistas reversibles', async ({page}) => {
  await page.getByText('Detective').click()
  await page.getByText('azul',{exact:true}).click()
  await page.getByRole('searchbox').fill('PÁJARO')
  await page.getByText('Animal · ave').click()
  await expect(page.getByText('0 candidatos')).toBeVisible()
  await page.getByRole('button',{name:'Deshacer'}).click()
  await page.getByText('Revelar').click()
  await expect(page.getByText('Brisa')).toBeVisible()
  await page.getByRole('button',{name:'Quitar azul'}).click()
  await page.getByRole('button',{name:'Deshacer'}).click()
  await page.getByText('Limpiar').click()
  await expect(page.getByText('3 candidatos')).toBeVisible()
})

test('CP10 recurso ausente', async ({page}) => {

  await page.getByText('Descubre').click()
  await expect(page.getByRole('alert')).toBeVisible()
  await page.unroute('**/art/*.svg')
  await page.getByText('Reintentar').click()
  await expect(page.getByRole('img')).toBeVisible()
})
