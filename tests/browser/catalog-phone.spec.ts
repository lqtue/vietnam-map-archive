import { expect, test, type Page } from '@playwright/test';

// The catalogue on a phone, and the loading cues. The archive list is mocked (60 rows, a stand-in
// scan for every thumbnail), so nothing here depends on production counts, and nothing writes.

const PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==',
  'base64'
);

const rows = Array.from({ length: 60 }, (_, i) => ({
  id: `00000000-0000-4000-8000-${String(i).padStart(12, '0')}`,
  slug: `fixture-sheet-${i}`,
  name:
    i % 3 === 0
      ? `A fixture plan with a title long enough to need two lines, number ${i}`
      : `Fixture sheet ${i}`,
  year: 1880 + i,
  status: 'public',
  georef_done: true,
  region: 'Hồ Chí Minh',
  regions: ['Hồ Chí Minh'],
  holding_institution: 'Bibliothèque nationale de France',
  collection: null,
  series_key: null,
  thumbnail: `https://fixtures.test/iiif/${i}/full/800,/0/default.jpg`,
}));

/** Answer the whole-archive read. `n` counts the reads, from 1: so a test can fail the first and slow the second. */
async function mockArchive(
  page: Page,
  opts: { delayMs?: (n: number) => number; fail?: (n: number) => boolean } = {}
) {
  let reads = 0;
  await page.route('https://fixtures.test/**', (route) =>
    route.fulfill({ body: PNG, contentType: 'image/png' })
  );
  await page.route('**/api/search?**', async (route) => {
    if (!new URL(route.request().url()).searchParams.get('include')?.includes('maps')) {
      return route.fulfill({ json: { maps: [], scout: [], labels: [] } });
    }
    const n = ++reads;
    const wait = opts.delayMs?.(n) ?? 0;
    if (wait) await new Promise((r) => setTimeout(r, wait));
    if (opts.fail?.(n)) return route.fulfill({ status: 500, body: 'fixture failure' });
    await route.fulfill({ json: { maps: rows } });
  });
}

test.describe('on a phone', () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test('the search box and the first rows are on the first screen, each with a scan', async ({
    page,
  }) => {
    await mockArchive(page);
    await page.goto('/catalog');
    const search = page.getByRole('searchbox', { name: /Search/ });
    await expect(search).toBeVisible();
    const firstRow = page.locator('.amr tbody tr').first();
    await expect(firstRow).toBeVisible();
    const field = (await search.boundingBox())!;
    const row = (await firstRow.boundingBox())!;
    expect(field.y + field.height).toBeLessThan(844);
    expect(row.y + row.height).toBeLessThan(844);
    expect(row.height).toBeLessThan(80);

    const thumb = firstRow.locator('img').first();
    await expect(thumb).toBeVisible();
    await expect.poll(() => thumb.evaluate((img: HTMLImageElement) => img.naturalWidth)).toBe(1);
    // The scan's box is Browse all's: 48 x 36.
    expect((await firstRow.locator('.pick').boundingBox())!.width).toBe(48);
    // At least three results show before the fold, not one.
    const visible = await page
      .locator('.amr tbody tr')
      .evaluateAll((trs) => trs.filter((tr) => tr.getBoundingClientRect().bottom < 844).length);
    expect(visible).toBeGreaterThanOrEqual(3);
    // The list is /explore's Browse all list: no table header, no card around the rows, the count
    // caption above it and the timeline under the field, in the open.
    await expect(page.locator('.amr.is-phone')).toBeVisible();
    await expect(page.locator('.amr thead')).toBeHidden();
    await expect(page.locator('.ct')).toHaveCount(0);
    await expect(page.locator('.phone-count')).toHaveText(/^\s*60 maps/);
    await expect(page.getByRole('slider', { name: 'From year' })).toBeVisible();
    await expect(page.getByRole('img', { name: 'Maps per decade' })).toBeVisible();
    // The year is in the accent colour, the title is the short name, the place line is muted.
    await expect(firstRow.locator('.col-year')).toHaveText('1880');
    await expect(firstRow.locator('.sub')).toContainText('Hồ Chí Minh');
  });

  test('a tap on a row opens the sheet page, and the title is a real link to it', async ({
    page,
  }) => {
    await mockArchive(page);
    await page.goto('/catalog');
    const firstRow = page.locator('.amr tbody tr').first();
    await expect(firstRow).toBeVisible();
    await expect(firstRow.locator('a.title')).toHaveAttribute('href', '/catalog/fixture-sheet-0');
    // The scan is a picture, not a layer button: there is no map here to add a sheet to.
    await expect(firstRow.locator('button')).toHaveCount(0);
    await page.getByText('Fixture sheet 1', { exact: true }).first().click();
    await expect(page).toHaveURL(/\/catalog\/fixture-sheet-1$/);
  });

  test('the search stays under the header while the list scrolls, and Filters opens the controls', async ({
    page,
  }) => {
    await mockArchive(page);
    await page.goto('/catalog');
    await expect(page.locator('.amr tbody tr').first()).toBeVisible();
    await page.mouse.wheel(0, 1500);
    await page.waitForTimeout(300);
    const search = page.getByRole('searchbox', { name: /Search/ });
    const box = (await search.boundingBox())!;
    expect(box.y).toBeGreaterThanOrEqual(0);
    expect(box.y).toBeLessThan(120);
    // The chart steps aside while the row is stuck, and comes back at the top.
    await expect(page.getByRole('slider', { name: 'From year' })).toBeHidden();
    await page.mouse.wheel(0, -3000);
    await expect(page.getByRole('slider', { name: 'From year' })).toBeVisible();
    await page.mouse.wheel(0, 1500);

    // The filter button is the one /explore wears (`ArchiveFilters` with `phone`), in the same row as the field.
    const filters = page.getByRole('button', { name: /^Filters/ });
    await expect(filters).toHaveAttribute('aria-expanded', 'false');
    const group = page.getByRole('combobox', { name: 'Group by' });
    await expect(group).toBeHidden();
    await filters.click();
    await expect(filters).toHaveAttribute('aria-expanded', 'true');
    // Grouping and list or grid sit inside the panel, beside the facets and the years.
    await expect(group).toBeVisible();
    await expect(
      page.getByRole('tab', { name: 'Grid' }).or(page.getByRole('button', { name: 'Grid' }))
    ).toBeVisible();
    await expect(page.getByRole('spinbutton', { name: 'From' })).toBeVisible();
    // Only one search field, and it is the shared one.
    await expect(page.getByRole('searchbox')).toHaveCount(1);
    await expect(page.locator('.sb-search.is-page')).toHaveCount(0);
  });

  test('skeleton rows and a spinner in the field stand in while the list loads', async ({
    page,
  }) => {
    await mockArchive(page, { delayMs: () => 1500 });
    await page.goto('/catalog');
    const skeleton = page.locator('.cus-skeleton');
    await expect(skeleton).toBeVisible();
    await expect(skeleton).toHaveAttribute('role', 'status');
    await expect(skeleton).toContainText('Loading maps…');
    await expect(page.locator('.field-status .spinner')).toBeVisible();
    // No stale or empty list under it.
    await expect(page.locator('.amr tbody tr')).toHaveCount(0);
    await expect(page.locator('.empty-state')).toHaveCount(0);

    await expect(page.locator('.amr tbody tr').first()).toBeVisible();
    await expect(skeleton).toHaveCount(0);
    await expect(page.locator('.field-status .spinner')).toHaveCount(0);
  });

  test('a failed read offers Retry, which is busy and cannot be pressed twice while it runs', async ({
    page,
  }) => {
    // The first read fails at once; the second is slow, so the busy state can be seen.
    await mockArchive(page, { fail: (n) => n === 1, delayMs: (n) => (n === 2 ? 1200 : 0) });
    await page.goto('/catalog');
    const retry = page.getByRole('button', { name: 'Retry' });
    await expect(retry).toBeVisible();
    await retry.click();
    const busy = page.getByRole('button', { name: 'Retrying…' });
    await expect(busy).toBeDisabled();
    await expect(busy).toHaveAttribute('aria-busy', 'true');
    await expect(page.locator('.amr tbody tr').first()).toBeVisible();
  });
});

test('the timeline is the two-handle one, and moving a handle narrows the count', async ({
  page,
}) => {
  await mockArchive(page);
  await page.goto('/catalog');
  await expect(page.locator('.ct tbody tr').first()).toBeVisible();
  await expect(page.getByRole('img', { name: 'Maps per decade' })).toBeVisible();
  const from = page.getByRole('slider', { name: 'From year' });
  await expect(from).toBeVisible();
  await expect(page.getByRole('slider', { name: 'To year' })).toBeVisible();
  const count = page.locator('.v2-count');
  await expect(count).toHaveText(/^\s*60 in archive/);
  // Ten years up with PageUp: the earliest decade drops out of the range.
  await from.focus();
  await page.keyboard.press('PageUp');
  await page.keyboard.press('PageUp');
  await expect(count).toHaveText(/^\s*40 in archive/);
});

test('a slow navigation draws the progress line, with words for a screen reader', async ({
  page,
}) => {
  await mockArchive(page);
  await page.route('**/catalog/institutions/__data.json*', async (route) => {
    await new Promise((r) => setTimeout(r, 1500));
    await route.continue();
  });
  await page.goto('/catalog');
  await expect(page.locator('html[data-hydrated="true"]')).toHaveCount(1);
  const bar = page.locator('.nav-progress');
  await expect(bar).toHaveAttribute('role', 'status');
  await expect(bar).not.toHaveClass(/is-on/);
  // The band's own link, a few taps down the page: the nav's is inside a menu.
  await page.locator('.collection-browser summary').click();
  // Held by is one tab of four; the link to every institution sits under its rows.
  await page.locator('.collection-browser').getByRole('tab', { name: 'Held by' }).click();
  await page.locator('.collection-browser a[href="/catalog/institutions"]').click();
  await expect(bar).toHaveClass(/is-on/);
  await expect(bar).toContainText('Loading…');
  await expect(page).toHaveURL(/\/catalog\/institutions$/);
  await expect(bar).not.toHaveClass(/is-on/);
});

test('Browse collections on a phone: four tabs, one group at a time, thumb-sized entries', async ({
  page,
}) => {
  await mockArchive(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/catalog');
  await expect(page.locator('html[data-hydrated="true"]')).toHaveCount(1);
  const browser = page.locator('.collection-browser');
  await browser.locator('summary').click();

  const tabs = browser.getByRole('tab');
  await expect(tabs).toHaveText(['Series', 'Area', 'Region', 'Held by']);
  // Series first; the others are in the page but hidden.
  await expect(tabs.first()).toHaveAttribute('aria-selected', 'true');

  for (const name of ['Series', 'Area', 'Region', 'Held by']) {
    await browser.getByRole('tab', { name }).click();
    await expect(browser.getByRole('tab', { name })).toHaveAttribute('aria-selected', 'true');
    const panel = browser.locator('[role="tabpanel"]:visible');
    await expect(panel).toHaveCount(1);
    const entries = panel.locator('a.coll-row, button.coll-row, a.coll-chip');
    const visible = await entries.evaluateAll((els) =>
      els.filter((el) => (el as HTMLElement).offsetParent !== null)
    );
    expect(visible.length, `${name} has entries`).toBeGreaterThan(0);
    for (const el of await entries.all()) {
      if (!(await el.isVisible())) continue;
      const box = (await el.boundingBox())!;
      expect(box.height, `${name} entry height`).toBeGreaterThanOrEqual(43.5);
      expect(box.width, `${name} entry inside the screen`).toBeLessThanOrEqual(390 - 24 + 1);
      if ((await el.evaluate((e) => e.tagName)) === 'A') {
        expect(await el.getAttribute('href')).toBeTruthy();
      }
    }
    expect((await browser.boundingBox())!.height, `${name} panel height`).toBeLessThanOrEqual(900);
  }
});
