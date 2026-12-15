import { expect, test } from '@playwright/test';

/**
 * A `?map=` link with no camera must take the reader to the sheet. It stayed on the opening view when the map
 * wrote that view into the hash while the sheet was still loading. Reads the live catalogue; writes nothing.
 */
test('a sheet link with no camera moves to the sheet', async ({ page }) => {
  await page.route('**/*', (r) =>
    ['GET', 'HEAD', 'OPTIONS'].includes(r.request().method()) ? r.continue() : r.abort()
  );
  await page.goto('/explore?map=srepok-est-e'); // north-east Cambodia, far from the opening view
  await expect
    .poll(() => page.evaluate(() => Number(/^#@([\d.]+),/.exec(location.hash)?.[1] ?? 0)), {
      timeout: 30_000,
    })
    .toBeGreaterThan(12.5);
});
