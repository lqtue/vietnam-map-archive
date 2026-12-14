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
