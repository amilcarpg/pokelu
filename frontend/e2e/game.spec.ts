import { test, expect } from '@playwright/test'
import { quietAudio } from './quiet-audio'
import catalog from '../../scripts/data/species.json' with { type: 'json' }
import clues from '../../scripts/data/riddles.json' with { type: 'json' }



test.beforeEach(async ({ page }, info) => {
  await quietAudio(page)
  if (info.title.startsWith('CP10')) await page.route('**/art/pokemon/*.webp', route => route.abort())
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
  test('Ronda de 151 en ' + mode, async ({ page }) => {
    await page.getByRole('button',{name:mode,exact:true}).click()
    if (mode === 'Adivinanzas') await page.getByText('Fácil').click()
    await expect(page.getByText(/1 de 151$/)).toBeVisible()
    if (mode === 'Silueta') await expect(page.locator('.portrait')).toHaveCSS('filter','brightness(0)')
    if (mode === 'Adivinanzas') await expect(page.locator('img')).toHaveCount(0)
    await page.getByRole('button',{name: mode === 'Descubre' ? 'Mostrar respuesta' : 'Revelar'}).click()
    await expect(page.locator('.portrait')).toHaveCSS('filter','none')
    const name = await page.locator('.stage h3').innerText()
    const row = catalog.entries.find(item => item.name === name)!
    await expect(page.locator('.portrait')).toHaveAttribute('src','/pokelu/art/pokemon/'+String(row.id).padStart(3,'0')+'.webp')
    await page.getByText('Siguiente').click()
    await expect(page.getByText(/2 de 151$/)).toBeVisible()
    await expect(page.getByText(name,{exact:true})).toHaveCount(0)
    await page.getByText('Menú').click()
    await expect(page.getByRole('button',{name:mode,exact:true})).toBeVisible()
  })
}

test('CP04 cada una de las 453 pistas revela su respuesta en una ronda sin repetir', async ({page}) => {
  test.setTimeout(90000)
  await page.setViewportSize({width:360,height:740})
  await page.getByRole('button',{name:'Adivinanzas',exact:true}).click()
  for (const level of ['Fácil','Intermedia','Difícil']) {
    await page.getByRole('button',{name:level,exact:true}).click()
    const rounds = await page.evaluate(async () => {
      const data = []
      const click = async () => {
        document.querySelector<HTMLButtonElement>('.primary')!.click()
        await Promise.resolve()
      }
      for (let i=0; i<151; i++) {
        if (document.querySelector('.stage img')) throw Error('Imagen visible antes de revelar')
        const clue = document.querySelector('.stage h3')!.textContent!
        await click()
        const answer = document.querySelector('.stage h3')!.textContent!
        const image = document.querySelector('.stage img')!.getAttribute('src')
        const next = document.querySelector('.primary')!.textContent!.trim()
        data.push({clue,answer,image,next})
        await click()
      }
      return data
    })
    expect(new Set(rounds.map(r => r.answer)).size).toBe(151)
    for (const [i, round] of rounds.entries()) {
      const answer = catalog.entries.find(row => row.name === round.answer)!
      const group = clues.entries.find(entry => entry.id === answer.id)!
      expect(round.clue).toBe(group.riddles.find(r => r.difficulty === level)!.text)
      expect(round.image).toBe('/pokelu/art/pokemon/'+String(answer.id).padStart(3,'0')+'.webp')
      expect(round.next).toBe(i===150 ? 'Nueva ronda' : 'Siguiente')
    }
  }
})

test('CP06 y CP07 pistas reversibles', async ({page}) => {
  await page.getByText('Detective').click()
  await page.getByText('azul',{exact:true}).click()
  await page.getByRole('searchbox').fill('tortuga')
  await page.getByText('Animal · tortuga').click()
  await expect(page.getByText('3 candidatos',{exact:true})).toBeVisible()
  await page.getByRole('searchbox').fill('mediano')
  await page.getByText('Tamaño · mediano').click()
  await expect(page.getByText('2 candidatos',{exact:true})).toBeVisible()
  await page.getByRole('button',{name:'Deshacer'}).click()
  await page.getByText('Ver candidatos').click()
  await expect(page.locator('.results strong')).toHaveText(catalog.entries.slice(6,9).map(row=>row.name))
  await page.getByRole('button',{name:'Quitar azul'}).click()
  await page.getByRole('button',{name:'Deshacer'}).click()
  await page.getByText('Limpiar').click()
  await expect(page.getByText('151 candidatos')).toBeVisible()
})

test('CP10 recurso ausente', async ({page}) => {

  await page.getByText('Descubre').click()
  await expect(page.getByRole('alert')).toBeVisible()
  await page.unroute('**/art/pokemon/*.webp')
  await page.getByText('Reintentar').click()
  await expect(page.getByRole('img')).toBeVisible()
})
