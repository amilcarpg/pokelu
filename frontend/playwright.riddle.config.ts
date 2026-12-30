import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './riddle-e2e',
  outputDir: '../scripts/tmp/riddle-test-results',
  workers: 3,
  projects: (['chromium', 'firefox', 'webkit'] as const).map(browserName => ({
    name: browserName, use: { browserName },
  })),
  use: { baseURL: 'http://127.0.0.1:4182/' },
  webServer: {
    command: 'python -m http.server 4182 --bind 127.0.0.1 --directory ../scripts/tmp/voices/riddles',
    url: 'http://127.0.0.1:4182/',
  },
})
