import { test, expect } from '@playwright/test'
import { quietAudio } from './quiet-audio'

// Playwright cannot intercept requests owned by a service worker. These contract
// tests must never reach the real provider; offline SW coverage lives separately.
test.use({serviceWorkers:'block'})

test.beforeEach(async ({page,context}) => {
  await context.route('**/detective/guess', route => route.abort())
  await quietAudio(page)
  await page.goto('./')
  await page.getByRole('button', {name:'Detective', exact:true}).click()
})

test('typed clues, rejected candidates, success and offline fallback', async ({page}) => {
  const sent: {clues:string[],candidateIds:number[]}[] = []
  await page.route('**/detective/guess', async route => {
    const headers = {'Access-Control-Allow-Origin':'http://127.0.0.1:4173', 'Access-Control-Allow-Methods':'POST', 'Access-Control-Allow-Headers':'content-type'}
    if (route.request().method() === 'OPTIONS') {
      await route.fulfill({status:204,headers})
      return
    }
    sent.push(route.request().postDataJSON())
    await route.fulfill({headers,json:{pokemonId:sent.length === 1 ? 7 : 8}})
  })
  const region = page.getByRole('region',{name:'Detective con Mistral'})
  await region.getByLabel('Describe tu Pokémon').fill('Es azul y parece una tortuga')
  expect(sent).toHaveLength(0)
  await region.getByRole('button',{name:'Interpretar',exact:true}).click()
  await expect(region.getByText('Squirtle',{exact:true})).toBeVisible()
  await region.getByLabel('Describe tu Pokémon').fill('Tiene una cola grande')
  await region.getByRole('button',{name:'No, prueba otro'}).click()
  await expect(region.getByText('Wartortle',{exact:true})).toBeVisible()
  expect(sent[1].candidateIds).not.toContain(7)
  expect(sent[1].clues).toEqual([...sent[0].clues, 'Tiene una cola grande'])
  await region.getByRole('button',{name:'Sí, ese es'}).click()
  await expect(region.getByText('✦ ✓ ✦ ¡Lo encontramos!')).toBeVisible()
  await region.getByRole('button',{name:'Nueva búsqueda'}).click()
  await page.unroute('**/detective/guess')
  await page.route('**/detective/guess', route => route.abort())
  await region.getByLabel('Describe tu Pokémon').fill('amarillo')
  await region.getByRole('button',{name:'Interpretar',exact:true}).click()
  await expect(region.getByText(/No se pudo conectar/)).toBeVisible()
  await page.getByRole('searchbox').fill('gato')
  await expect(page.getByRole('group',{name:'Sugerencias'})).toBeVisible()
})

test('cancel and changed filters ignore late proposals', async ({page}) => {
  await page.route('**/detective/guess', async route => {
    const headers = {'Access-Control-Allow-Origin':'http://127.0.0.1:4173', 'Access-Control-Allow-Methods':'POST', 'Access-Control-Allow-Headers':'content-type'}
    if (route.request().method() === 'OPTIONS') {
      await route.fulfill({status:204,headers})
      return
    }
    await new Promise(resolve => setTimeout(resolve,500))
    await route.fulfill({headers,json:{pokemonId:7}}).catch(() => {})
  })
  const region = page.getByRole('region',{name:'Detective con Mistral'})
  await region.getByLabel('Describe tu Pokémon').fill('azul')
  await region.getByRole('button',{name:'Interpretar',exact:true}).click()
  await region.getByRole('button',{name:'Cancelar',exact:true}).click()
  await expect(region.getByText('Consulta cancelada.')).toBeVisible()
  await region.getByRole('button',{name:'Interpretar',exact:true}).click()
  await page.getByRole('group',{name:'Color',exact:true}).getByRole('button',{name:'rosa',exact:true}).click()
  await expect(region.getByText('Squirtle',{exact:true})).toHaveCount(0)
  await expect(region.getByRole('button',{name:'Interpretar',exact:true})).toBeEnabled()
})
