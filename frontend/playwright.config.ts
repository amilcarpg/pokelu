import { defineConfig } from '@playwright/test'
import { existsSync } from 'node:fs'

export default defineConfig({
  testDir: './e2e',
  testIgnore: existsSync('src/assets/names/manifest.json') ? [] : 'saved-audio.spec.ts',
  workers: 3,
  projects: (['chromium','firefox','webkit'] as const).map(browserName => ({
    name: browserName, use: { browserName }
  })),
  use: { baseURL: 'http://127.0.0.1:4173/pokelu/' },
  webServer: {
    command: 'npm run preview -- --host 127.0.0.1 --port 4173 --strictPort',
    url: 'http://127.0.0.1:4173/pokelu/'
  }
})
