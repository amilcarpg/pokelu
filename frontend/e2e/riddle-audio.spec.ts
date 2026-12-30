import { expect, test } from '@playwright/test'
import { quietAudio } from './quiet-audio'
import clues from '../../scripts/data/riddles.json' with { type: 'json' }

test.beforeEach(async ({ page }) => { await quietAudio(page) })

test('V3-CP03 Sabina automática a 1.25x en los tres niveles, offline y sin revelar nombres', async ({ page, context }) => {
  test.setTimeout(150000)
  page.on('pageerror', error => { throw error })
  await page.goto('./')
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 60000 })
  await context.setOffline(true)
  await page.reload()
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 30000 })
  for (const [level, suffix] of [['Fácil', 'easy'], ['Intermedia', 'medium'], ['Difícil', 'hard']]) {
    await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
    await page.getByRole('button', { name: level, exact: true }).click()
    const text = await page.locator('.stage h3').innerText()
    const row = clues.entries.find(row => row.riddles.some(clue => clue.text === text))!
    const audio = page.locator('audio')
    await expect(audio).toHaveCount(1)
    await expect(audio).toHaveAttribute('src', '/pokelu/art/riddles/' + String(row.id).padStart(3, '0') + '-' + suffix + '.mp3')
    await expect.poll(() => audio.evaluate((element: HTMLAudioElement) =>
      Number.isFinite(element.duration) && element.duration > 0.3 && !element.paused)).toBe(true)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.playbackRate)).toBe(1.25)
    expect(await audio.evaluate((element: HTMLAudioElement) => element.preservesPitch)).toBe(true)
    await expect(page.getByRole('button', { name: 'Escuchar nombre', exact: true })).toHaveCount(0)
    await page.getByRole('button', { name: 'Detener lectura', exact: true }).click()
    expect(await audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(true)
    await page.getByRole('button', { name: 'Repetir adivinanza', exact: true }).click()
    await expect.poll(() => audio.evaluate((element: HTMLAudioElement) => element.paused)).toBe(false)
    const previous = await audio.elementHandle()
    await page.getByRole('button', { name: 'Revelar', exact: true }).click()
    expect(await previous!.evaluate(element => element.paused)).toBe(true)
    await expect(audio).toHaveAttribute('src', /\/art\/names\/\d{3}\.wav$/)
    await page.getByRole('button', { name: 'Escuchar nombre', exact: true }).click()
    expect(await audio.evaluate((element: HTMLAudioElement) => element.playbackRate)).toBe(1)
    await page.getByRole('button', { name: '← Menú', exact: true }).click()
    await expect(audio).toHaveCount(0)
  }
  const range = await page.evaluate(async () => {
    const response = await fetch('./art/riddles/001-easy.mp3', { headers: { Range: 'bytes=0-31' } })
    return { status: response.status, bytes: (await response.arrayBuffer()).byteLength, contentRange: response.headers.get('Content-Range') }
  })
  expect(range).toMatchObject({ status: 206, bytes: 32 })
  expect(range.contentRange).toMatch(/^bytes 0-31\/\d+$/)
  await page.evaluate(async () => {
    const key = (await caches.keys()).find(key => key.startsWith('pokelu-v1-'))!
    await (await caches.open(key)).put('./art/riddles/001-easy.mp3', new Response('dañado'))
    navigator.serviceWorker.controller!.postMessage('verify')
  })
  await expect(page.getByRole('button', { name: 'Reintentar descarga', exact: true })).toBeVisible({ timeout: 30000 })
  await context.setOffline(false)
  await page.getByRole('button', { name: 'Reintentar descarga', exact: true }).click()
  await expect(page.getByText('Demo lista sin conexión')).toBeVisible({ timeout: 30000 })
  expect(await page.evaluate(async () => {
    const manifest = await (await fetch('./art/riddles/manifest.json')).json()
    const expected = manifest.entries.find((row: {file: string}) => row.file === '001-easy.mp3').sha256
    const data = await (await fetch('./art/riddles/001-easy.mp3')).arrayBuffer()
    const actual = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', data)), byte => byte.toString(16).padStart(2, '0')).join('')
    return actual === expected
  })).toBe(true)
})

test('V3-CP03 silenciar detiene la pista, conserva la preferencia y mantiene los nombres independientes', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 })
  await page.goto('./')
  await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
  await page.getByRole('button', { name: 'Fácil', exact: true }).click()
  const previous = await page.locator('audio').elementHandle()
  const toggle = page.getByRole('button', { name: 'Escuchar adivinanzas', exact: true })
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true)
  for (const name of ['Escuchar adivinanzas', 'Repetir adivinanza', 'Detener lectura', 'Revelar']) {
    const box = await page.getByRole('button', { name, exact: true }).boundingBox()
    expect(box?.width).toBeGreaterThanOrEqual(44)
    expect(box?.height).toBeGreaterThanOrEqual(44)
  }
  await page.screenshot({ path: test.info().outputPath('adivinanza-360.png') })
  await toggle.focus()
  await toggle.press('Space')
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  await expect(page.locator('audio')).toHaveCount(0)
  expect(await previous!.evaluate(element => element.paused)).toBe(true)
  await page.getByRole('button', { name: 'Revelar', exact: true }).click()
  await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
  await expect(page.locator('audio')).toHaveCount(0)
  await page.getByRole('button', { name: '← Menú', exact: true }).click()
  await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
  await page.getByRole('button', { name: 'Difícil', exact: true }).click()
  await expect(toggle).toHaveAttribute('aria-pressed', 'false')
  await expect(page.locator('audio')).toHaveCount(0)
  await toggle.click()
  await expect(page.locator('audio')).toHaveAttribute('src', /-hard\.mp3$/)
  await page.getByRole('button', { name: '← Menú', exact: true }).click()
  await page.getByRole('button', { name: 'Descubre', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Escuchar nombres', exact: true })).toHaveAttribute('aria-pressed', 'true')
})

test.describe('Fallos de narración', () => {
  test.use({ serviceWorkers: 'block' })
  test('V3-CP03 audio ausente conserva la pista y permite seguir', async ({ page }) => {
    await page.goto('./')
    await page.getByRole('button', { name: 'Adivinanzas', exact: true }).click()
    await page.getByRole('button', { name: 'Fácil', exact: true }).click()
    const clue = await page.locator('.stage h3').innerText()
    await page.locator('audio').evaluate((element: HTMLAudioElement) => { element.src = '/pokelu/art/riddles/missing.mp3' })
    await page.getByRole('button', { name: 'Repetir adivinanza', exact: true }).click()
    await expect(page.getByRole('status')).toContainText('No se pudo reproducir la adivinanza', { timeout: 10000 })
    await expect(page.locator('.stage h3')).toHaveText(clue)
    await page.getByRole('button', { name: 'Revelar', exact: true }).click()
    await page.getByRole('button', { name: 'Siguiente', exact: true }).click()
    await expect(page.getByRole('button', { name: 'Revelar', exact: true })).toBeVisible()
  })
})
