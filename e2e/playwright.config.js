// Playwright E2E config.
// `webServer` boots BOTH apps automatically before tests run:
//  - backend on :8001 with FAKE_VISION=1 and a throwaway DB (no Groq calls, no real data touched)
//  - frontend on :5175 pointed at that backend
import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  timeout: 30_000,
  retries: 0,
  reporter: [['list']],
  use: {
    baseURL: 'http://localhost:5175',
    trace: 'retain-on-failure',      // debugging artifact when something breaks
    screenshot: 'only-on-failure',
  },
  webServer: [
    {
      command: 'python -m uvicorn app.main:app --port 8001',
      cwd: '../receipt-scanner-api',
      url: 'http://localhost:8001/health',
      reuseExistingServer: false,
      env: {
        FAKE_VISION: '1',
        RECEIPTS_DB: 'data/e2e-test.db',
        UPLOADS_DIR: 'data/e2e-uploads',
        JWT_SECRET: 'e2e-test-secret-not-for-production',
        FRONTEND_ORIGIN: 'http://localhost:5175', // CORS must match the E2E frontend port
      },
    },
    {
      command: 'npm run dev -- --port 5175',
      cwd: '../receipt-scanner-frontend',
      url: 'http://localhost:5175',
      reuseExistingServer: false,
      env: { VITE_API_URL: 'http://localhost:8001' },
    },
  ],
})
