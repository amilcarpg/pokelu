import { expect, test } from '@playwright/test'
import { quietAudio } from '../e2e/quiet-audio'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'

test.beforeEach(async ({ page }) => { await quietAudio(page) })

test('V3-CP02 archivo local con la red desactivada reproduce las muestras', async ({ page, context }) => {
  await context.setOffline(true)
  await page.goto(pathToFileURL(resolve('../scripts/tmp/voices/riddles/index.html')).href)
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  await expect.poll(() => page.locator('audio').evaluate((element: HTMLAudioElement) =>
    Number.isFinite(element.duration) && element.duration > 0.3 && !element.paused)).toBe(true)
  await page.getByRole('button', { name: 'Intermedia', exact: true }).click()
  await expect(page.locator('#clue')).toContainText('mi caparazón')
  await expect.poll(() => page.locator('audio').evaluate((element: HTMLAudioElement) =>
    Number.isFinite(element.duration) && element.duration > 0.3 && !element.paused)).toBe(true)
})

test('V3-CP02 reproducción real de las tres pistas y cancelación al cambiar', async ({ page }) => {
  page.on('pageerror', error => { throw error })
  await page.addInitScript(() => {
    document.addEventListener('playing', event => {
      if (event.target instanceof HTMLAudioElement) {
        event.target.dataset.played = event.target.getAttribute('src') ?? ''
      }
    }, true)
  })
  await page.goto('./')
  const audio = page.locator('audio')
  for (const [difficulty, file] of [['Fácil', '001-easy.wav'], ['Intermedia', '007-medium.wav'], ['Difícil', '025-hard.wav']]) {
    await page.getByRole('button', { name: difficulty, exact: true }).click()
    await expect(audio).toHaveAttribute('data-played', file)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.duration)).toBeGreaterThan(0.3)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.playbackRate)).toBe(1.25)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.preservesPitch)).toBe(true)
    await expect(page.locator('#clue')).not.toBeEmpty()
    await page.getByRole('button', { name: 'Detener lectura', exact: true }).click()
    expect(await audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(true)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.currentTime)).toBeLessThanOrEqual(0.05)
    await page.getByRole('button', { name: 'Repetir adivinanza', exact: true }).click()
    await expect.poll(() => audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(false)
  }
  const toggle = page.getByRole('button', { name: 'Lectura automática', exact: true })
  await toggle.focus()
  await toggle.press('Space')
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  expect(await audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(true)
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  expect(await audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(true)
  await toggle.click()
  await expect(audio).toHaveAttribute('data-played', '001-easy.wav')
  await expect.poll(() => audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(false)
})

test('V3-CP02 error de audio conserva el texto y permite continuar', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  await page.locator('audio').evaluate((element: HTMLAudioElement) => {
    element.src = 'missing.wav'
  })
  await page.getByRole('button', { name: 'Repetir adivinanza', exact: true }).click()
  await expect(page.getByRole('status')).toContainText('No se pudo reproducir la pista', { timeout: 10000 })
  await expect(page.locator('#clue')).toContainText('Soy verde')
  await page.getByRole('button', { name: 'Intermedia', exact: true }).click()
  await expect(page.locator('#clue')).toContainText('mi caparazón')
})

test('V3-CP02 bloqueo de reproducción ofrece inicio manual', async ({ page }) => {
  await page.addInitScript(() => {
    let attempts = 0
    HTMLMediaElement.prototype.play = function () {
      if (++attempts === 1) return Promise.reject(new DOMException('blocked', 'NotAllowedError'))
      return Promise.resolve()
    }
  })
  await page.goto('./')
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  await expect(page.getByRole('status')).toHaveText('Pulsa Repetir adivinanza para escucharla.')
  await page.getByRole('button', { name: 'Repetir adivinanza', exact: true }).click()
  await expect(page.getByRole('status')).toBeEmpty()
})

test('V3-CP02 cambiar la muestra descarta el error tardío de la lectura anterior', async ({ page }) => {
  await page.addInitScript(() => {
    let attempts = 0
    HTMLMediaElement.prototype.play = function () {
      if (++attempts === 1) return new Promise((_resolve, reject) => {
        Object.assign(window, { rejectPreviousReading: reject })
      })
      return Promise.resolve()
    }
  })
  await page.goto('./')
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  await expect(page.getByRole('status')).toContainText('Cargando')
  await page.getByRole('button', { name: 'Intermedia', exact: true }).click()
  await page.evaluate(() => {
    (window as unknown as { rejectPreviousReading: (error: Error) => void }).rejectPreviousReading(new Error('late failure'))
  })
  await expect(page.getByRole('status')).toBeEmpty()
  await expect(page.locator('#clue')).toContainText('mi caparazón')
})

test('V3-CP02 móvil de 360 px y controles de teclado de al menos 44 px', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 780 })
  await page.goto('./')
  await page.getByRole('button', { name: 'Fácil', exact: true }).focus()
  await page.keyboard.press('Enter')
  await expect(page.locator('#clue')).toContainText('Soy verde')
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  for (const button of await page.getByRole('button').all()) {
    const box = await button.boundingBox()
    expect(box?.width).toBeGreaterThanOrEqual(44)
    expect(box?.height).toBeGreaterThanOrEqual(44)
  }
})
