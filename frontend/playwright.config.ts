import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  timeout: 30000,
  use: {
    baseURL: 'http://localhost:5173',
    headless: true,
    screenshot: 'on',
    trace: 'retain-on-failure',
  },
  outputDir: '../artifacts/v2/phase-5/playwright-results',
});
