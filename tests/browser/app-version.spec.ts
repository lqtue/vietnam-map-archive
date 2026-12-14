import { expect, test } from '@playwright/test';

// A tab left open across a deploy: once /_app/version.json changes, the next in-app link loads the
// page whole instead of mixing old code with new (svelte.config.js `version.pollInterval`).
test('after a new version is live, the next link click loads the page whole', async ({ page }) => {
  await page.clock.install();
  await page.goto('/catalog');
  await page.evaluate(() => ((window as unknown as { __oldTab: boolean }).__oldTab = true));

  await page.route('**/_app/version.json*', (route) =>
    route.fulfill({ contentType: 'application/json', body: '{"version":"newer"}' })
  );
  await page.clock.runFor(301_000);

  await page.locator('header a[href="/about"], nav a[href="/about"]').first().click();
  await page.waitForURL(/\/about$/);
  await expect
    .poll(() => page.evaluate(() => (window as unknown as { __oldTab?: boolean }).__oldTab))
    .toBeUndefined();
});

test('with no new version, a link click stays in the app', async ({ page }) => {
  await page.goto('/catalog');
  await page.evaluate(() => ((window as unknown as { __oldTab: boolean }).__oldTab = true));
  await page.locator('header a[href="/about"], nav a[href="/about"]').first().click();
  await page.waitForURL(/\/about$/);
  expect(await page.evaluate(() => (window as unknown as { __oldTab?: boolean }).__oldTab)).toBe(
    true
  );
});
