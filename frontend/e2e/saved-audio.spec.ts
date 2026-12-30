import { expect, test } from '@playwright/test'
import { quietAudio } from './quiet-audio'
import { existsSync } from 'node:fs'
const narrated = existsSync('src/assets/riddles/manifest.json')

test.beforeEach(async ({ page }) => { await quietAudio(page) })

// Run against the public build with imported names, or the local voice preview.

test('V2-CP01 los nombres exportados se reproducen sin red en los cuatro modos', async ({ page, context }) => {
  test.setTimeout(90000)
  await page.addInitScript(() => Object.defineProperty(window, 'speechSynthesis', {
    configurable: true, value: { cancel() {}, getVoices() { return [] }, speak() { throw new Error('No usar voz del dispositivo') } },
  }))
  await page.addInitScript(() => {
    document.addEventListener('play', event => {
      if (event.target instanceof HTMLAudioElement) event.target.muted = true
    }, true)
    document.addEventListener('playing', event => {
      if (event.target instanceof HTMLAudioElement) event.target.dataset.played = 'yes'
    }, true)
  })
  page.on('pageerror', error => { throw error })
  await page.goto('./')
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 45000 })
  await context.setOffline(true)
  await page.reload()
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 20000 })
  for (const mode of ['Descubre', 'Silueta', 'Adivinanzas', 'Detective']) {
    await page.getByRole('button', { name: mode, exact: true }).click()
    const automatic = mode === 'Descubre' || mode === 'Silueta'
    if (automatic) {
      const toggle = page.getByRole('button', { name: 'Escuchar nombres', exact: true })
      if (await toggle.getAttribute('aria-pressed') === 'false') await toggle.click()
    }
    if (mode === 'Adivinanzas') await page.getByRole('button', { name: 'Fácil', exact: true }).click()
    if (mode === 'Detective') {
      await page.getByRole('searchbox').fill('mítico')
      await page.getByText('Especial · mítico', { exact: true }).click()
    }
    if (mode === 'Adivinanzas' && narrated) {
      await expect(page.locator('audio')).toHaveAttribute('src', /\/art\/riddles\/\d{3}-easy\.mp3$/)
    } else await expect(page.locator('audio')).toHaveCount(0)
    await expect(page.getByRole('button', { name: 'Escuchar adivinanza', exact: true })).toHaveCount(0)
    await page.getByRole('button', { name: 'Revelar', exact: true }).click()
    const audio = page.locator('audio')
    await expect(audio).toHaveCount(1)
    await expect(audio).toHaveAttribute('src', /\/art\/names\/\d{3}\.wav$/)
    if (!automatic) await page.getByRole('button', { name: 'Escuchar nombre', exact: true }).click()
    await expect(audio).toHaveAttribute('data-played', 'yes', { timeout: 15000 })
    expect(await audio.evaluate((element: HTMLAudioElement) => element.duration)).toBeGreaterThan(0.1)
    if (automatic) {
      const previous = await audio.elementHandle()
      await page.getByRole('button', { name: 'Escuchar nombres', exact: true }).click()
      await expect(audio).toHaveCount(0)
      expect(await previous!.evaluate(element => element.paused)).toBe(true)
    } else {
      await page.getByRole('button', { name: 'Detener lectura', exact: true }).click()
      expect(await audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(true)
      // WebKit may seek to the WAV's first playable timestamp (10 ms).
      expect(await audio.evaluate((element: HTMLAudioElement) => element.currentTime)).toBeLessThanOrEqual(0.05)
    }
    await page.getByRole('button', { name: '← Menú', exact: true }).click()
    await expect(page.locator('audio')).toHaveCount(0)
  }
  const range = await page.evaluate(async () => {
    const response = await fetch('./art/names/025.wav', { headers: { Range: 'bytes=0-43' } })
    return { status: response.status, bytes: (await response.arrayBuffer()).byteLength, range: response.headers.get('Content-Range') }
  })
  expect(range.status).toBe(206)
  expect(range.bytes).toBe(44)
  expect(range.range).toMatch(/^bytes 0-43\/\d+$/)
})

test.describe('Errores de archivos de voz', () => {
  test.use({ serviceWorkers: 'block' })
  test('V2-CP01 un audio ausente permite continuar la ronda', async ({ page }) => {
    await page.goto('./')
    await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
    await page.getByRole('button', { name: 'Fácil', exact: true }).click()
    await page.getByRole('button', { name: 'Revelar', exact: true }).click()
    // A real missing URL also covers WebKit media requests that bypass route().
    await page.locator('audio').evaluate((element: HTMLAudioElement) => {
      element.src = '/pokelu/art/names/missing.wav'
    })
    await page.getByRole('button', { name: 'Escuchar nombre', exact: true }).click()
    await expect(page.getByRole('status')).toContainText(/No se pudo (cargar|reproducir) el nombre/, { timeout: 10000 })
    await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
    await expect(page.getByRole('button', { name: 'Revelar', exact: true })).toBeVisible()
    if (narrated) await expect(page.locator('audio')).toHaveAttribute('src', /\/art\/riddles\/\d{3}-easy\.mp3$/)
    else await expect(page.locator('audio')).toHaveCount(0)
  })
})
