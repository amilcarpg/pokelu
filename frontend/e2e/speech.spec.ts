import { expect, test, type Page } from '@playwright/test'

async function stubReader(page: Page) {
  await page.addInitScript(() => {
    const state = { spoken: [] as string[], stops: 0 }
    Object.assign(window, { testSpeech: state })
    Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: {
      getVoices: () => [{ lang: 'es-MX', localService: true }],
      speak: (utterance: { text: string }) => state.spoken.push(utterance.text),
      cancel: () => state.stops++,
    } })
    Object.defineProperty(window, 'SpeechSynthesisUtterance', { configurable: true, value: class {
      constructor(public text: string) {}
    } })
    HTMLMediaElement.prototype.play = function () {
      if (this.src.includes('/art/names/')) state.spoken.push(document.querySelector('.stage h3')?.textContent?.trim() ?? '')
      return Promise.resolve()
    }
    HTMLMediaElement.prototype.pause = function () { state.stops++ }
  })
}

for (const mode of ['Descubre', 'Silueta']) {
test('V2-CP01 ' + mode + ' revela con voz y comparte el altavoz silenciado durante la sesión', async ({ page }) => {
  await stubReader(page)
  const state = () => page.evaluate(() => (window as unknown as {
    testSpeech: { spoken: string[], stops: number }
  }).testSpeech)
  await page.goto('./')
  await page.getByRole('button', { name: mode, exact: true }).click()
  const toggle = page.getByRole('button', { name: 'Escuchar nombres', exact: true })
  await expect(toggle).toHaveAttribute('aria-pressed', 'true')
  expect((await state()).spoken).toEqual([])
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  const answer = await page.locator('.stage h3').innerText()
  expect((await state()).spoken).toEqual([answer])
  await expect(page.getByRole('button', { name: 'Escuchar nombre', exact: true })).toHaveCount(0)
  const beforeMute = (await state()).stops
  await toggle.focus()
  await toggle.press('Space')
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  expect((await state()).stops).toBeGreaterThan(beforeMute)
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  await page.getByRole('button', { name: 'Mostrar respuesta', exact: true }).click()
  expect((await state()).spoken).toEqual([answer])
  await page.getByRole('button', { name: '← Menú', exact: true }).click()
  const otherMode = mode === 'Descubre' ? 'Silueta' : 'Descubre'
  await page.getByRole('button', { name: otherMode, exact: true }).click()
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  expect((await state()).spoken).toEqual([answer])
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  await toggle.click()
  await expect(toggle).toHaveAttribute('aria-pressed', 'true')
  expect((await state()).spoken).toEqual([answer])
  await page.getByRole('button', { name: 'Mostrar respuesta', exact: true }).click()
  expect((await state()).spoken).toHaveLength(2)
})
}

test('V2-CP01 lectura explícita sin revelar respuesta, detener al avanzar y salir', async ({ page }) => {
  await stubReader(page)
  const state = () => page.evaluate(() => (window as unknown as {
    testSpeech: { spoken: string[], stops: number }
  }).testSpeech)
  await page.goto('./')
  await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  expect((await state()).spoken).toEqual([])
  await expect(page.getByRole('button', { name: 'Escuchar nombre', exact: true })).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Escuchar adivinanza', exact: true })).toHaveCount(0)
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  const answer = await page.locator('.stage h3').innerText()
  await page.getByRole('button', { name: 'Escuchar nombre', exact: true }).click()
  expect((await state()).spoken).toEqual([answer])
  const beforeStop = (await state()).stops
  await page.getByRole('button', { name: 'Detener lectura', exact: true }).click()
  expect((await state()).stops).toBeGreaterThan(beforeStop)
  const beforeNext = (await state()).stops
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  expect((await state()).stops).toBeGreaterThan(beforeNext)
  await expect(page.getByRole('button', { name: 'Escuchar nombre', exact: true })).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Escuchar adivinanza', exact: true })).toHaveCount(0)
  expect((await state()).spoken).toEqual([answer])
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  await page.getByRole('button', { name: 'Escuchar nombre', exact: true }).click()
  const beforeExit = (await state()).stops
  await page.getByRole('button', { name: '← Menú', exact: true }).click()
  expect((await state()).stops).toBeGreaterThan(beforeExit)
})

test('V2-CP01 ausencia de voz local conserva el juego', async ({ page }) => {
  await page.addInitScript(() => Object.defineProperty(window, 'speechSynthesis', {
    configurable: true, value: { getVoices: () => [], cancel: () => {} },
  }))
  await page.addInitScript(() => { HTMLMediaElement.prototype.play = () => Promise.resolve() })
  await page.goto('./')
  await page.getByRole('button', { name: 'Descubre', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Escuchar nombre', exact: true })).toHaveCount(0)
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  if (await page.locator('audio').count()) {
    await expect(page.locator('audio')).toHaveAttribute('src', /\/art\/names\/\d{3}\.wav$/)
    await expect(page.getByRole('status')).not.toContainText('No hay una voz local en español')
  } else {
    await expect(page.getByRole('status')).toContainText('No hay una voz local en español')
  }
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Revelar', exact: true })).toBeVisible()
})
