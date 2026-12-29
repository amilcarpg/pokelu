import { defineConfig } from '@playwright/test'
import base from './playwright.config'

export default defineConfig({
  ...base,
  testMatch: 'saved-audio.spec.ts',
  testIgnore: [],
  outputDir: 'playwright-report/voice-test-results',
  use: { ...base.use, baseURL: 'http://127.0.0.1:4181/pokelu/' },
  webServer: { command: 'npm run preview:voices', url: 'http://127.0.0.1:4181/pokelu/', reuseExistingServer: true },
})
