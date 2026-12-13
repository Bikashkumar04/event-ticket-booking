import { defineConfig } from '@playwright/test'

const port = process.env.E2E_PORT || '5173'
const baseURL = `http://localhost:${port}`

export default defineConfig({
  testDir: './tests',
  workers: 1,
  reporter: [['list'], ['junit', { outputFile: '../.runtime/browser-junit.xml' }]],
  use: {
    baseURL,
    channel: process.env.BROWSER_CHANNEL || undefined,
    viewport: { width: 1440, height: 1000 },
  },
  webServer: {
    command: `npm run dev -- --strictPort --port ${port}`,
    url: baseURL,
    reuseExistingServer: true,
  },
})
