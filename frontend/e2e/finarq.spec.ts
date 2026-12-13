import { expect, test } from '@playwright/test';

test('FINARQ Obsidian V2 managed browser E2E across desktop, tablet, and mobile viewports', async ({ page }) => {
  test.setTimeout(90000);
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto('/');
  await expect(page).toHaveTitle(/FINARQ/i);
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/01-login-desktop.png', fullPage: true });

  // Login using verified test tenant
  const emailInput = page.locator('input[type="email"], input[name="email"]').first();
  if (await emailInput.isVisible().catch(() => false)) {
    await emailInput.fill('tenant_a@financial.org');
    await page.locator('input[type="password"]').first().fill('Password123!');
    await page.getByRole('button', { name: /sign in|log in|submit/i }).first().click();
    await page.waitForSelector('[data-testid="theme-toggle"]', { timeout: 10000 });
  }

  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/02-overview-dark-desktop.png', fullPage: true });

  // Toggle to Light theme and back to Dark
  const themeToggle = page.getByTestId('theme-toggle');
  await themeToggle.click();
  await expect(page.locator('html')).toHaveClass(/light/);
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/03-overview-light-desktop.png', fullPage: true });
  await themeToggle.click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  // Navigate through V2 Obsidian tabs
  await page.getByTestId('nav-research_studio').click();
  await expect(page.getByTestId('research-studio-view')).toBeVisible();
  await page.getByTestId('research-query-input').fill('Verify Apple FY2025 revenue and net income');
  await page.getByTestId('run-research-btn').click();
  await expect(page.getByText('Execution Plan')).toBeVisible({ timeout: 15000 });
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/04-research-studio-desktop.png', fullPage: true });

  await page.getByTestId('nav-datasources').click();
  await expect(page.getByTestId('mcp-connectors-view')).toBeVisible();
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/05-mcp-connectors-desktop.png', fullPage: true });

  await page.getByTestId('nav-llmops').click();
  await expect(page.getByTestId('llmops-view')).toBeVisible();
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/06-llmops-desktop.png', fullPage: true });

  // Tablet viewport
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.getByTestId('nav-dashboard').click();
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/07-overview-tablet.png', fullPage: true });

  // Mobile viewport
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: '../artifacts/v2/frontend/screenshots/08-overview-mobile.png', fullPage: true });
});
