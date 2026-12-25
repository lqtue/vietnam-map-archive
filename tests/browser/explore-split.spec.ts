import { expect, test, type Page } from '@playwright/test';

/**
 * Split view on desktop: one year bar per half, the right bar's ‹ reachable, and Swap sides
 * changes the order in the address. Reads the live catalogue; writes nothing.
 * SPLIT_SHOTS=<dir> also saves screenshots.
 */
const SHOTS = process.env.SPLIT_SHOTS;
const SPLIT = '/explore?map=1959-do-thanh-sai-gon,1923-saigon-cholon&view=split';

async function open(page: Page) {
  await page.addInitScript(() => {
    localStorage.setItem('vma-explore-tour-ack-v1', 'true');
    localStorage.setItem('vma-explore-welcome-ack-v2', 'all');
  });
  await page.goto(SPLIT);
  await expect(page.locator('.dual-container.dual-active')).toBeVisible();
  await expect(page.getByRole('group', { name: 'Sheet on the map' })).toHaveCount(2);
  // The camera settles on the sheets before the bars are measured.
  await page.waitForTimeout(2500);
}

test.describe('split view, desktop', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test('one year bar per half, not overlapping; the right ‹ is clickable; swap sides swaps the URL', async ({
    page,
  }) => {
    test.setTimeout(120_000);
    await open(page);

    // Left bar first, by its x position.
    const bars = page.getByRole('group', { name: 'Sheet on the map' });
    const [a, b] = await Promise.all([bars.nth(0).boundingBox(), bars.nth(1).boundingBox()]);
    expect(a && b).toBeTruthy();
    const [left, right] = a!.x <= b!.x ? [bars.nth(0), bars.nth(1)] : [bars.nth(1), bars.nth(0)];
    const lb = (await left.boundingBox())!;
    const rb = (await right.boundingBox())!;
    const apart = lb.x + lb.width <= rb.x || rb.x + rb.width <= lb.x;
    const stacked = lb.y + lb.height <= rb.y || rb.y + rb.height <= lb.y;
    expect(apart || stacked, 'the two year bars overlap').toBe(true);
    // Each bar sits in its own half of the screen.
    expect(lb.x + lb.width / 2).toBeLessThan(640);
    expect(rb.x + rb.width / 2).toBeGreaterThan(640);

    // The right bar's ‹ can be reached and clicked (no covering element).
    const earlier = right.getByRole('button', { name: /Previous year/ });
    await expect(earlier).toBeEnabled();
    await earlier.click({ trial: true });
    if (SHOTS) await page.screenshot({ path: `${SHOTS}/desktop-split.png` });

    // Swap sides: the address order flips.
    const before = new URL(page.url()).searchParams.get('map');
    expect(before).toBe('1959-do-thanh-sai-gon,1923-saigon-cholon');
    await page.getByRole('button', { name: 'Swap sides' }).click();
    await expect
      .poll(() => new URL(page.url()).searchParams.get('map'), { timeout: 10_000 })
      .toBe('1923-saigon-cholon,1959-do-thanh-sai-gon');
    expect(new URL(page.url()).searchParams.get('view')).toBe('split');
  });
});

test.describe('split view rules, desktop', () => {
  test.use({ viewport: { width: 1280, height: 800 } });
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      localStorage.setItem('vma-explore-tour-ack-v1', 'true');
      localStorage.setItem('vma-explore-welcome-ack-v2', 'all');
    });
  });
  const mapParam = (page: Page) => new URL(page.url()).searchParams.get('map');

  test('three sheets in a split link: the top two stay, the third goes', async ({ page }) => {
    test.setTimeout(120_000);
    await page.goto(
      '/explore?map=1959-do-thanh-sai-gon,1923-saigon-cholon,1898-saigon-plan&view=split'
    );
    await expect(page.locator('.dual-container.dual-active')).toBeVisible();
    await expect
      .poll(() => mapParam(page), { timeout: 20_000 })
      .toBe('1959-do-thanh-sai-gon,1923-saigon-cholon');
  });

  test('the right bar shows the name, not a few letters', async ({ page }) => {
    test.setTimeout(120_000);
    await open(page);
    const bars = page.getByRole('group', { name: 'Sheet on the map' });
    const boxes = await Promise.all([bars.nth(0).boundingBox(), bars.nth(1).boundingBox()]);
    const right = boxes[0]!.x > boxes[1]!.x ? bars.nth(0) : bars.nth(1);
    const title = right.locator('.title');
    const cut = await title.evaluate((el) => el.scrollHeight > el.clientHeight + 1);
    expect(cut, 'the right bar clips "Saigon - Cholon"').toBe(false);
  });

  test('a map picked in split replaces the side last used (right by default)', async ({ page }) => {
    test.setTimeout(120_000);
    await open(page);
    await page.getByRole('tab', { name: 'All' }).click();
    await page.getByRole('searchbox', { name: /Search maps/ }).fill('Saigon Plan 1898');
    const add = page
      .getByRole('button', { name: 'Add Plan cadastral de la ville de Saïgon to the map' })
      .first();
    await expect(add).toBeVisible({ timeout: 20_000 });
    await add.click();
    await expect
      .poll(() => mapParam(page), { timeout: 20_000 })
      .toBe('1959-do-thanh-sai-gon,1898-saigon-plan');
  });
});

test.describe('opacity button, phone', () => {
  test.use({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });

  test('a tap says which map it faded', async ({ page }) => {
    test.setTimeout(120_000);
    await page.addInitScript(() => {
      localStorage.setItem('vma-explore-tour-ack-v1', 'true');
      localStorage.setItem('vma-explore-welcome-ack-v2', 'all');
    });
    await page.goto('/explore?map=1959-do-thanh-sai-gon');
    const btn = page.locator('.opacity-btn');
    await expect(btn).toBeVisible({ timeout: 30_000 });
    await expect(btn).not.toHaveAttribute('aria-disabled', 'true', { timeout: 30_000 });
    await btn.click();
    await expect(page.getByRole('status').filter({ hasText: /1959 .* · 75%/ })).toBeVisible();
  });

  test('no button in split', async ({ page }) => {
    test.setTimeout(120_000);
    await page.goto('/explore?map=1959-do-thanh-sai-gon,1923-saigon-cholon&view=split');
    await expect(page.locator('.dual-container.dual-active')).toBeVisible({ timeout: 30_000 });
    await expect(page.locator('.opacity-btn')).toHaveCount(0);
  });
});
