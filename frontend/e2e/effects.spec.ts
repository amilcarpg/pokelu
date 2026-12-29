import { expect, test } from '@playwright/test'
import { quietAudio } from './quiet-audio'

test('V2-CP03 altavoz global independiente de los nombres, teclado y silencio al navegar', async ({ page }) => {
  await page.addInitScript(() => {
    const state = { effects: [] as string[], names: [] as string[], stopped: 0 }
    Object.assign(window, { testEffects: state })
    HTMLMediaElement.prototype.play = function () {
      if (this.src.includes('/art/effects/')) state.effects.push(this.src.split('/').pop()!)
      if (this.src.includes('/art/names/')) state.names.push(this.src)
      return Promise.resolve()
    }
    HTMLMediaElement.prototype.pause = function () {
      if (this.src.includes('/art/effects/')) state.stopped++
    }
  })
  const state = () => page.evaluate(() => (window as unknown as {
    testEffects: { effects: string[], names: string[], stopped: number }
  }).testEffects)
  await page.goto('./')
  const toggle = page.getByRole('button', { name: 'Efectos de sonido', exact: true })
  await expect(toggle).toHaveAttribute('aria-pressed', 'true')
  expect((await state()).effects).toEqual([])
  await toggle.press('Space')
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  await page.getByRole('button', { name: 'Descubre', exact: true }).click()
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  expect((await state()).effects).toEqual([])
  expect((await state()).names).toHaveLength(1)
  await toggle.click()
  expect((await state()).effects).toEqual([])
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  await page.getByRole('button', { name: 'Mostrar respuesta', exact: true }).click()
  expect((await state()).effects).toEqual(['tap.wav', 'reveal.wav'])
  const stopped = (await state()).stopped
  await toggle.click()
  expect((await state()).stopped).toBeGreaterThan(stopped)
  await page.getByRole('button', { name: '← Menú', exact: true }).click()
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  expect((await state()).effects).toEqual(['tap.wav', 'reveal.wav'])
  await page.getByRole('button', { name: 'Silueta', exact: true }).click()
  await page.getByRole('button', { name: 'Escuchar nombres', exact: true }).click()
  await toggle.click()
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  expect((await state()).effects.at(-1)).toBe('reveal.wav')
  expect((await state()).names).toHaveLength(2)
})

test('V2-CP03 los dos efectos se decodifican y se reproducen sin red', async ({ page, context }) => {
  test.setTimeout(90000)
  await quietAudio(page)
  await page.goto('./')
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 45000 })
  await context.setOffline(true)
  await page.reload()
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 20000 })
  await page.getByRole('button', { name: 'Efectos de sonido', exact: true }).click()
  for (const name of ['tap', 'reveal']) {
    const response = await page.evaluate(async name => {
      const source = './art/effects/' + name + '.wav'
      const response = await fetch(source)
      // Exercise the same cached URL and range requests as the real player.
      const audio = new Audio(source)
      audio.muted = true
      await audio.play()
      const result = { status: response.status, seconds: audio.duration, paused: audio.paused }
      audio.pause()
      return result
    }, name)
    expect(response.status).toBe(200)
    expect(response.seconds).toBeGreaterThan(0.05)
    expect(response.paused).toBe(false)
  }
})

test('V2-CP03 efecto fallido muestra aviso y mantiene el juego disponible', async ({ page }) => {
  await page.addInitScript(() => {
    HTMLMediaElement.prototype.play = function () {
      return this.src.includes('/art/effects/') ? Promise.reject(new Error('Missing effect')) : Promise.resolve()
    }
  })
  await page.goto('./')
  await page.getByRole('button', { name: 'Descubre', exact: true }).click()
  await expect(page.getByText('No se pudo reproducir el efecto. Puedes seguir jugando.')).toBeVisible()
  await page.getByRole('button', { name: 'Efectos de sonido', exact: true }).click()
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Siguiente', exact: true })).toBeVisible()
})
