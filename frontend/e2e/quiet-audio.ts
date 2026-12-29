import type { Page } from '@playwright/test'

// Keep automated playback tests silent without changing the user's system volume.
export async function quietAudio(page: Page): Promise<void> {
  await page.addInitScript(() => {
    const play = HTMLMediaElement.prototype.play
    HTMLMediaElement.prototype.play = function () {
      this.muted = true
      return play.call(this)
    }
    document.addEventListener('play', event => {
      if (event.target instanceof HTMLMediaElement) event.target.muted = true
    }, true)
  })
}
