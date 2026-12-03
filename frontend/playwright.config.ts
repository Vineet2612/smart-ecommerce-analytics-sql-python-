import { defineConfig, devices } from '@playwright/test';

// Use an installed browser when the Playwright download is unavailable.
// Leave unset in CI to use the pinned Playwright Chromium build.
const channel = process.env.PLAYWRIGHT_CHANNEL;
if (channel && channel !== 'chrome' && channel !== 'msedge') {
  throw new Error('PLAYWRIGHT_CHANNEL must be chrome or msedge, or left unset.');
}

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 90000,
  expect: { timeout: 15000 },
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: 'list',
  use: { baseURL: 'http://127.0.0.1:5173', trace: 'retain-on-failure' },
  projects: [{
    name: 'chromium',
    use: { ...devices['Desktop Chrome'], ...(channel ? { channel } : {}) },
  }],
  webServer: [{
    command: 'npm run dev -- --port 5173',
    url: 'http://127.0.0.1:5173',
    reuseExistingServer: !process.env.CI,
    timeout: 60000,
  }],
});
