import type { Page } from '@playwright/test'

// Keep automated playback tests silent without changing the user's system volume.
export async function quietAudio(page: Page): Promise<void> {
  await page.addInitScript(() => {
    document.addEventListener('play', event => {
      if (event.target instanceof HTMLMediaElement) event.target.muted = true
    }, true)
  })
}
