import { expect, test, type Page } from '@playwright/test';
import { GcpTransformer } from '@allmaps/transform';
import { parseAnnotation } from '@allmaps/annotation';

/**
 * "Copy link to this box" on the 1959 plan: right-click menu, drag, link, and the pixels.
 * Reads the live catalogue and the live image server; writes nothing.
 * CITE_SHOTS=<dir> also saves screenshots of the flow.
 */
const SHEET = '34d4edb2-f7df-4c47-a65a-f6b471400396';
const LINK = /\/iiif\/[0-9a-f-]{36}\/\d+,\d+,\d+,\d+\/(max|\d+,)\/0\/default\.jpg$/;
const SHOTS = process.env.CITE_SHOTS;

async function open(page: Page, hash = '') {
  await page.addInitScript(() => {
    localStorage.setItem('vma-explore-tour-ack-v1', 'true');
    localStorage.setItem('vma-explore-welcome-ack-v2', 'all');
  });
  const info = page.waitForResponse((r) => r.url().includes(`/iiif/${SHEET}/info.json`));
  await page.goto(`/explore?map=${SHEET}${hash}`);
  await info;
  await expect(page.locator('.shell-map canvas').first()).toBeVisible();
  // The camera settles on the sheet, then the hash holds it.
  await expect.poll(() => page.evaluate(() => location.hash), { timeout: 20_000 }).toMatch(/^#@/);
  await page.waitForTimeout(2500);
}

/** The camera in the address: centre and zoom (256 px tiles, north up). */
async function camera(page: Page) {
  const m = /^#@(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)z/.exec(await page.evaluate(() => location.hash))!;
  return { lat: +m[1], lng: +m[2], zoom: +m[3] };
}

async function drag(page: Page, from: [number, number], to: [number, number]) {
  await page.mouse.move(...from);
  await page.mouse.down();
  await page.mouse.move((from[0] + to[0]) / 2, (from[1] + to[1]) / 2, { steps: 4 });
  await page.mouse.move(...to, { steps: 4 });
  await page.mouse.up();
}

const parseBox = (link: string) => {
  const m = /\/(\d+),(\d+),(\d+),(\d+)\/(max|\d+,)\/0\/default\.jpg$/.exec(link)!;
  return { x: +m[1], y: +m[2], w: +m[3], h: +m[4], size: m[5] };
};

/** The sheet's own annotation, read in Node: a second, independent path to the pixels. */
async function reference(page: Page) {
  const res = await page.request.get(`/api/maps/${SHEET}/annotation`);
  expect(res.ok()).toBe(true);
  const map = parseAnnotation(await res.json())[0];
  return { transformer: GcpTransformer.fromGeoreferencedMap(map), gcps: map.gcps };
}

test.describe('desktop', () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test('right-click menu, drag, link: the crop answers, and the box matches the sheet pixels', async ({
    page,
  }) => {
    test.setTimeout(120_000);
    // A view well inside the sheet: a link with no view fits the whole plan, and the
    // corner boxes would then run off the paper, where the app clips them.
    await open(page, '#@10.7765,106.701,15z');
    const { transformer } = await reference(page);
    const view = (await page.locator('.shell-map').boundingBox())!;
    const cam = await camera(page);
    const metresPerPx =
      (40075016.68557849 / 256 / 2 ** cam.zoom) * Math.cos((cam.lat * Math.PI) / 180);
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));

    const report: string[] = [];
    // Three boxes, as fractions of the map: middle, upper left, lower right.
    const boxes: [number, number, number, number][] = [
      [0.3, 0.3, 0.7, 0.65],
      [0.08, 0.08, 0.42, 0.3],
      [0.55, 0.55, 0.92, 0.9],
    ];
    let n = 0;
    for (const [fx0, fy0, fx1, fy1] of boxes) {
      n += 1;
      const cx = view.x + view.width / 2;
      const cy = view.y + view.height / 2;
      const from: [number, number] = [view.x + view.width * fx0, view.y + view.height * fy0];
      const to: [number, number] = [view.x + view.width * fx1, view.y + view.height * fy1];
      await page.mouse.click(cx, cy, { button: 'right' });
      const item = page.getByRole('button', { name: 'Copy link to this box' });
      await expect(item).toBeVisible();
      if (SHOTS && n === 1) await page.screenshot({ path: `${SHOTS}/desktop-1-menu.png` });
      await item.click();
      await expect(page.locator('[data-cite-select]')).toBeVisible();
      await expect(page.getByText('Drag a box on the sheet. Esc cancels.')).toBeVisible();
      if (SHOTS && n === 1) await page.screenshot({ path: `${SHOTS}/desktop-2-select.png` });
      await drag(page, from, to);
      const panel = page.locator('[data-share-pane]');
      await expect(panel).toBeVisible();
      const link = await page.locator('[data-cite-link]').inputValue();
      expect(link).toMatch(LINK);
      expect(link).toContain(`/iiif/${SHEET}/`);
      if (SHOTS && n === 1) {
        await expect(page.locator('[data-cite-preview]')).toHaveJSProperty('complete', true);
        await page.screenshot({ path: `${SHOTS}/desktop-3-panel.png` });
      }

      // The crop answers with an image.
      const crop = await page.request.get(link);
      expect(crop.status()).toBe(200);
      expect(crop.headers()['content-type']).toMatch(/^image\//);
      // The preview picture on the panel loaded.
      await expect
        .poll(() =>
          page.locator('[data-cite-preview]').evaluate((i: HTMLImageElement) => i.naturalWidth)
        )
        .toBeGreaterThan(0);

      // The box as text and the Explore link agree with it.
      const box = parseBox(link);
      expect(await page.locator('[data-cite-text]').inputValue()).toBe(
        `${SHEET} · ${box.x},${box.y},${box.w},${box.h}`
      );
      const citation = await page.locator('[data-cite-citation]').innerText();
      expect(citation).toContain(link);
      expect(citation).toMatch(/Vietnam Map Archive, https?:\/\/[^ ]+\/catalog\/[^ ]+\./);
      expect(citation).toMatch(/Accessed \d{1,2} \w+ \d{4}\.$/);
      const exploreHref = (await page.locator('[data-cite-explore]').getAttribute('href')) ?? '';
      const explore = new URL(exploreHref);
      expect(explore.searchParams.get('map')).toMatch(/^[^,]+/);
      expect(explore.hash).toMatch(/^#@-?[\d.]+,-?[\d.]+,[\d.]+z/);

      // Pixel accuracy: the dragged rectangle on the ground, through the Node transformer.
      const [w, s, e, nn] = (await panel.getAttribute('data-cite-ground'))!.split(',').map(Number);
      const camera = /^#@(-?[\d.]+),(-?[\d.]+),/.exec(explore.hash)!;
      expect(+camera[1]).toBeGreaterThan(s);
      expect(+camera[1]).toBeLessThan(nn);
      expect(+camera[2]).toBeGreaterThan(w);
      expect(+camera[2]).toBeLessThan(e);
      const ring: [number, number][] = [];
      for (let i = 0; i <= 8; i++) {
        const f = i / 8;
        ring.push(
          [w + (e - w) * f, s],
          [e, s + (nn - s) * f],
          [e - (e - w) * f, nn],
          [w, nn - (nn - s) * f]
        );
      }
      const px = ring.map((p) => transformer.transformToResource(p) as [number, number]);
      const expected = {
        x0: Math.floor(Math.min(...px.map((p) => p[0]))),
        y0: Math.floor(Math.min(...px.map((p) => p[1]))),
        x1: Math.ceil(Math.max(...px.map((p) => p[0]))),
        y1: Math.ceil(Math.max(...px.map((p) => p[1]))),
      };
      const err = Math.max(
        Math.abs(box.x - expected.x0),
        Math.abs(box.y - expected.y0),
        Math.abs(box.x + box.w - expected.x1),
        Math.abs(box.y + box.h - expected.y1)
      );
      // Round trip of the box's corners: pixel -> ground -> pixel, in the same transformer.
      let round = 0;
      for (const [x, y] of [
        [box.x, box.y],
        [box.x + box.w, box.y + box.h],
      ] as [number, number][]) {
        const back = transformer.transformToResource(transformer.transformToGeo([x, y])) as [
          number,
          number,
        ];
        round = Math.max(round, Math.hypot(back[0] - x, back[1] - y));
      }
      // The drag's size on the ground agrees with the camera in the address (hash zoom has 2 decimals).
      const dragMetres = (to[0] - from[0]) * metresPerPx;
      const groundMetres = (e - w) * 111_320 * Math.cos((cam.lat * Math.PI) / 180);
      expect(Math.abs(groundMetres / dragMetres - 1)).toBeLessThan(0.03);
      report.push(
        `box ${n}: ${box.x},${box.y},${box.w},${box.h}; app vs node transformer max edge diff ${err} px; round trip ${round.toFixed(3)} px`
      );
      expect(err, `box ${n} edge difference`).toBeLessThanOrEqual(3);
      expect(round).toBeLessThan(0.5);

      // Copy puts the link on the clipboard.
      if (n === 1) {
        await page.context().grantPermissions(['clipboard-read', 'clipboard-write']);
        await panel
          .locator('.field', { has: page.locator('[data-cite-link]') })
          .getByRole('button', { name: 'Copy', exact: true })
          .click();
        await expect(panel.getByRole('button', { name: 'Link copied' })).toBeVisible();
        expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(link);
      }
      await page.keyboard.press('Escape');
      await expect(panel).toBeHidden();
    }

    console.log(report.join('\n'));
    expect(errors).toEqual([]);
  });

  // Three control points, each opened at its own place and zoom 17, so the point sits at the middle of the map.
  for (const index of [2, 5, 8]) {
    test(`a box dragged round control point ${index} holds that point, near its centre`, async ({
      page,
    }) => {
      test.setTimeout(90_000);
      const { gcps, transformer } = await reference(page);
      const gcp = gcps[index];
      await open(page, `#@${gcp.geo[1].toFixed(6)},${gcp.geo[0].toFixed(6)},17z`);
      const view = (await page.locator('.shell-map').boundingBox())!;
      const cx = view.x + view.width / 2;
      const cy = view.y + view.height / 2;
      await page.mouse.click(cx + 200, cy + 200, { button: 'right' });
      await page.getByRole('button', { name: 'Copy link to this box' }).click();
      await drag(page, [cx - 60, cy - 60], [cx + 60, cy + 60]);
      const box = parseBox(await page.locator('[data-cite-link]').inputValue());
      // Where the sheet's own fit puts that ground point (a first-order fit leaves a residual at each control point).
      const [fx, fy] = transformer.transformToResource(gcp.geo) as [number, number];
      const [gx, gy] = gcp.resource;
      const off = Math.hypot(box.x + box.w / 2 - fx, box.y + box.h / 2 - fy);
      console.log(
        `control point ${gx},${gy}: box ${box.x},${box.y},${box.w},${box.h}; centre is ${off.toFixed(1)} px from where the fit puts the point (the fit is ${Math.hypot(fx - gx, fy - gy).toFixed(1)} px off the printed control point)`
      );
      expect(fx).toBeGreaterThanOrEqual(box.x);
      expect(fx).toBeLessThanOrEqual(box.x + box.w);
      expect(fy).toBeGreaterThanOrEqual(box.y);
      expect(fy).toBeLessThanOrEqual(box.y + box.h);
      expect(off / box.w).toBeLessThan(0.06);
    });
  }

  test('Esc cancels the drag; a box off the sheet is refused in plain words', async ({ page }) => {
    // The camera is parked 25 km from the plan, so the loaded sheet is nowhere on screen.
    await open(page, '#@10.60,106.30,14z');
    const view = (await page.locator('.shell-map').boundingBox())!;
    await page.mouse.click(view.x + 300, view.y + 300, { button: 'right' });
    await page.getByRole('button', { name: 'Copy link to this box' }).click();
    await expect(page.locator('[data-cite-select]')).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(page.locator('[data-cite-select]')).toBeHidden();
    await expect(page.locator('[data-share-pane]')).toBeHidden();
    await page.mouse.click(view.x + 300, view.y + 300, { button: 'right' });
    await page.getByRole('button', { name: 'Copy link to this box' }).click();
    await drag(page, [view.x + 100, view.y + 100], [view.x + 300, view.y + 260]);
    await expect(page.getByRole('alert')).toHaveText(
      'That box is outside the sheet. Drag it over the scan.'
    );
  });
});

test.describe('phone', () => {
  test.use({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });

  test('Share, then A box on it, starts the drag and ends in the panel', async ({ page }) => {
    test.setTimeout(120_000);
    await open(page);
    await page.getByRole('button', { name: /Tap to see quick actions/ }).click();
    await page.getByRole('button', { name: 'Share', exact: true }).click();
    const choice = page.getByRole('button', { name: 'A box on it' });
    await expect(choice).toBeVisible();
    // A pane of the quick menu: the whole map is cited already, and the foot bar is the way back.
    const whole = page.locator('[data-share-pane]');
    await expect(whole.getByRole('button', { name: 'Close' })).toHaveCount(0);
    await expect(whole.locator('[data-cite-link]')).toHaveValue(
      /\/catalog\/1959-do-thanh-sai-gon$/
    );
    await page.locator('[data-cite-style]').selectOption('bibtex');
    await expect(whole.locator('[data-cite-citation]')).toContainText(
      '@misc{1959-do-thanh-sai-gon'
    );
    await page.locator('[data-cite-style]').selectOption('plain');
    await page.getByRole('button', { name: 'Tap to go back to quick actions' }).click();
    await expect(whole).toHaveCount(0);
    await page.getByRole('button', { name: 'Share', exact: true }).click();
    if (SHOTS) await page.screenshot({ path: `${SHOTS}/phone-1-share-menu.png` });
    await choice.click();
    await expect(page.locator('[data-cite-select]')).toBeVisible();
    await expect(page.getByText('Drag a box on the sheet.', { exact: true })).toBeVisible();
    if (SHOTS) await page.screenshot({ path: `${SHOTS}/phone-2-select.png` });
    const view = (await page.locator('.shell-map').boundingBox())!;
    const cx = view.x + view.width / 2;
    const cy = view.y + view.height / 2 - 60;
    await drag(page, [cx - 100, cy - 80], [cx + 100, cy + 80]);
    const panel = page.locator('[data-share-pane]');
    await expect(panel).toBeVisible();
    const link = await page.locator('[data-cite-link]').inputValue();
    expect(link).toMatch(LINK);
    expect((await page.request.get(link)).status()).toBe(200);
    await expect
      .poll(() =>
        page.locator('[data-cite-preview]').evaluate((i: HTMLImageElement) => i.naturalWidth)
      )
      .toBeGreaterThan(0);
    if (SHOTS) await page.screenshot({ path: `${SHOTS}/phone-3-panel.png` });
  });
});
