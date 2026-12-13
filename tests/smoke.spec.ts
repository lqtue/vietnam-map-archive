import { expect, test, type Page } from '@playwright/test';

// Opening a map tallies a row through the production map-view API,
// which would pollute the real per-map counts with test traffic. Any test that
// opens a map must call this first. Returns a live counter of blocked inserts.
async function blockMapOpenTally(page: Page): Promise<() => number> {
  let n = 0;
  await page.route('**/api/maps/*/open', (route) => {
    if (route.request().method() === 'POST') n++;
    return route.abort();
  });
  return () => n;
}

// ponytail: read-only smokes against the dev server and the real Supabase
// project. Nothing here writes a row. The two write paths worth covering —
// saving an OCR bbox and submitting a footprint — need a logged-in user and
// would insert into production tables; they want a seeded test project first.

/**
 * Every (editorial) page server-renders now, so the nav and the hero field are
 * painted — and clickable-looking — before their handlers exist. A click in
 * that window is dropped. The root layout sets `data-hydrated` in `onMount`;
 * waiting on it is the difference between a test that fails under parallel
 * load and one that tests the app.
 */
async function hydrated(page: import('@playwright/test').Page) {
  await page.locator('html[data-hydrated]').waitFor({ timeout: 15000 });
}

test('home renders and links into the catalog', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveTitle(/./);
  await expect(page.locator('nav.top-nav a[href="/about"]')).toBeVisible();
  // The bar carries the reading pages directly; the tools sit behind Tools ▾,
  // whose contents are gated behind {#if open} — click to render them.
  await hydrated(page);
  await page.locator('nav.top-nav button', { hasText: 'Maps' }).click();
  await expect(page.locator('nav.top-nav a[href="/catalog"]')).toBeVisible();
  await expect(page.locator('nav.top-nav a[href="/catalog/institutions"]')).toBeVisible();
  await expect(page.locator('nav.top-nav .dropdown-item[href="/explore"]')).toBeVisible();
  await page.locator('nav.top-nav button', { hasText: 'Tools' }).click();
  await expect(page.locator('nav a[href="/explore?mode=story"]').first()).toBeVisible();
  await expect(page.locator('nav a[href="/directory"]').first()).toBeVisible();
});

// The hero field is a handoff, not a search: the reader's first keystroke has
// to survive the jump into the palette. Getting this wrong loses one character
// silently, which reads as a flaky keyboard rather than a bug.
test('the hero field hands its first keystrokes to the palette', async ({ page }) => {
  await page.goto('/');
  // The masthead is painted with the page now — it used to be the hero
  // sequence's last beat — but it is server-rendered, so it is on screen
  // before it is wired. Wait for both.
  const hero = page.locator('.hero-search-input').first();
  await expect(hero).toBeVisible({ timeout: 20000 });
  await hydrated(page);
  await hero.pressSequentially('Catin', { delay: 40 });

  const palette = page.locator('.cp input[role="combobox"]');
  await expect(palette).toHaveValue('Catin');
  // And the field it came from is empty, so coming back shows no ghost.
  await expect(hero).toHaveValue('');

  // A suggestion chip is the same handoff with the word already chosen.
  await page.keyboard.press('Escape');
  await page.locator('.hero-try', { hasText: '1882' }).click();
  await expect(palette).toHaveValue('1882');
});

/**
 * The section is four steps, three with a real screenshot and one (check) text
 * only. Nothing in it mounts a map: a canvas here means OpenLayers is back on
 * the front page for everyone who scrolls past.
 */
test('how-it-works shows four steps, the shots decode, and the link step opens the palette', async ({
  page,
}) => {
  await page.goto('/');
  await hydrated(page);

  const steps = page.locator('#how-it-works .how-step');
  await expect(steps).toHaveCount(4);

  // Lazy images: bring each into view, then check it decoded rather than 404ed.
  const shots = page.locator('#how-it-works .how-shot');
  await expect(shots).toHaveCount(3);
  for (const shot of await shots.all()) {
    await shot.scrollIntoViewIfNeeded();
    await expect
      .poll(() => shot.evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0), {
        timeout: 12000,
      })
      .toBe(true);
  }

  // The copy quotes counts; an unfilled placeholder would print as "{N}".
  await expect(page.locator('#how-it-works')).not.toContainText(/\{[A-Z]\}/);
  await expect(page.locator('#how-it-works canvas')).toHaveCount(0);

  await steps
    .nth(2)
    .getByRole('button', { name: /Search for Khánh Hội/ })
    .click();
  await expect(page.locator('.cp-field input')).toHaveValue('Khánh Hội');
});

test('catalog search returns maps', async ({ page }) => {
  await page.goto('/catalog');
  await page.getByPlaceholder(/Search by title/i).fill('saigon');

  // /catalog fetches the whole archive once (`/api/search?include=maps`) and
  // searches it in the browser (`localSearch`), so no single /api/search
  // response carries "the results for saigon". The first 200 to arrive is the
  // labels-only call, which returns 0 maps and used to fail this test every
  // time. Check what a reader sees instead: the toolbar's tally says N > 0 maps
  // in the archive (it counts the filtered list, and reads "0 in archive" until
  // the fetch lands), and the table under it has a row.
  await expect(page.locator('.v2-count')).toHaveText(/^\s*[1-9][\d,]*\s+in archive/, {
    timeout: 20_000,
  });
  await expect(page.locator('.data-table tbody tr').first()).toBeVisible();
});

test('explore mounts an OpenLayers map', async ({ page }) => {
  await page.goto('/explore');
  // MapShell owns the single OL map; OL always builds a .ol-viewport canvas.
  await expect(page.locator('.shell-map canvas').first()).toBeVisible({ timeout: 20_000 });
});

test('an overlay renders on the map', async ({ page }) => {
  // Deeplinking counts as an open, so keep this one out of the tally too.
  await blockMapOpenTally(page);

  // Pick a georeferenced map from the API rather than hardcoding a UUID.
  // georef takes 'yes' | 'no', not a boolean.
  const res = await page.request.get('/api/search?georef=yes&limit=1');
  expect(res.ok()).toBe(true);
  const { maps } = await res.json();
  test.skip(!maps?.length, 'no georeferenced map in the catalogue');

  // The left rail is two tabs since Sept 2026 and the layer stack lives on the
  // Picked one, so which tab is up decides whether `.lsp-text` exists at all.
  // Arriving with a stack selects Picked — except while the first-run tour is
  // running, which owns the tab so it can point at the pane each step
  // describes, and whose first step is Browse. Ack it the way a returning
  // visitor would have, as the sibling test below does: the subject here is
  // that `?map=` renders an overlay and reaches the stack, not the tour.
  await page.addInitScript(() => localStorage.setItem('vma-explore-tour-ack-v1', 'true'));

  // The overlay comes from the ?map= query param; the #hash only mirrors view state.
  await page.goto(`/explore?map=${maps[0].id}`);
  await expect(page.locator('.shell-map canvas').first()).toBeVisible({ timeout: 20_000 });
  // layersStore is the single source of truth; LayerStackPanel renders it.
  // `.lsp-name` is the sheet's name in a row — it was `.lsp-text` until the
  // panel's rows were restructured (Sept 2026) into a name-and-controls line
  // over an opacity line. `.lsp-row` would pass on an empty `<li>`; the name
  // is what proves the overlay actually reached the store.
  await expect(page.locator('.lsp-name').first()).toBeVisible({ timeout: 20_000 });
  // And the Info rail describes it. The deep link used to add the layer from inside a `$:` block,
  // after the statements that derive the top sheet had run, so the rail said "Add a map layer"
  // until the page was reloaded.
  await expect(page.locator('.if-name').first()).toBeVisible({ timeout: 20_000 });
});

test('a first visit on desktop opens on the featured plan, with no chooser', async ({ page }) => {
  // The phone's cold start, on a desktop too (owner, 13 Dec): no modal asks how to
  // start, one plan is on the map. (The page's comment says that plan writes no ?map=;
  // it does, on the phone too, so the address is not asserted here.)
  await blockMapOpenTally(page);
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.addInitScript(() => localStorage.setItem('vma-explore-tour-ack-v1', 'true'));
  await page.goto('/explore');
  await expect(page.locator('.if-name').first()).toBeVisible({ timeout: 20_000 });
  await expect(page.getByRole('dialog')).toHaveCount(0);
  // The place search is the left rail's, not the sheet panel's; the locate button is the map's.
  await expect(page.locator('aside.sb-rail').first().getByRole('searchbox').first()).toBeVisible();
  await expect(page.getByRole('button', { name: 'Your location' })).toBeVisible();
});

test('picking a map writes ?map= and tallies the open', async ({ page }) => {
  // /explore used to be one opaque URL, so analytics could not attribute which
  // map anyone opened. syncMapParam() + recordMapOpen() fix that — assert both.

  // Aborting the request still proves the call was made without altering the
  // production tally. The write contract is checked in the local write suite.
  const tallied = await blockMapOpenTally(page);

  // The first-run tour's driver.js overlay swallows clicks on the browse rows,
  // so ack it up front the way a returning visitor would have. So is the start:
  // a first visit now opens on the featured plan (below), which would sit on the
  // stack under this test's pick; a reader who once chose "all" starts with none.
  await page.addInitScript(() => {
    localStorage.setItem('vma-explore-tour-ack-v1', 'true');
    localStorage.setItem('vma-explore-welcome-ack-v2', 'all');
  });
  await page.goto('/explore');

  // The browse rows are `ArchiveMapRows` — the catalog table with four columns
  // dropped (Sept 2026), so a row is a `<tr>`, not the `<button>` it was.
  // `:visible`, because "Maps of this place" (Dec 2026) sits above the list as a
  // closed <details> on desktop, and its rows come first in the DOM.
  const row = page.locator('.ebp .amr tbody tr:visible').first();
  await expect(row).toBeVisible({ timeout: 20_000 });
  await row.click();

  // A slug, not a uuid (mig 088). Asserted as *not* 36 hex-and-hyphen characters
  // rather than merely "something is there", because the way this regresses is
  // silent and specific: a list query that forgets the `slug` column makes
  // `mapRef` fall back to the uuid, and the link still works — /explore opens
  // the right sheet, nothing errors, and the address bar quietly goes back to
  // being the opaque string this whole route exists to replace.
  await expect(page).toHaveURL(/[?&]map=[a-z0-9]+(?:-[a-z0-9]+)*(?:[&#]|$)/);
  await expect(page).not.toHaveURL(/[?&]map=[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}/);
  await expect.poll(tallied, { timeout: 10_000 }).toBe(1);

  // Tapping the same row again removes the overlay, which must drop the param
  // rather than leave a stale id behind. Removal is not an open — no new tally.
  await row.click();
  await expect(page).not.toHaveURL(/[?&]map=/);
  expect(tallied()).toBe(1);
});

test('the IIIF tool pages mount their ImageShell', async ({ page }) => {
  // `/scan` bare is not in this list any more: it has no default mode since the
  // viewer merged into /catalog/[id], and a request without one is redirected.
  for (const route of [
    '/scan?mode=inspect',
    '/scan?mode=shapes',
    '/scan?mode=prepare',
    '/scan?mode=text',
  ]) {
    await page.goto(route);
    await expect(page.locator('.tool-page')).toBeVisible();

    // tool-page.css is a global chunk now, not seven scoped copies. These two
    // declarations exist nowhere else, so they fail if the sheet stops loading.
    const styles = await page.evaluate(() => ({
      toolPage: getComputedStyle(document.querySelector('.tool-page')!).position,
      panel: getComputedStyle(document.querySelector('.panel')!).display,
    }));
    expect(styles, `${route} lost tool-page.css`).toEqual({
      toolPage: 'fixed',
      panel: 'flex',
    });
  }
});

test('the old /scan mode names still open the mode they became', async ({ page }) => {
  // The aliases in `$lib/core/scanModes.ts`, not redirects: these spellings are
  // in bookmarks and in the links /admin?tab=status prints. A mode that resolves
  // to nothing now leaves /scan for /catalog, so a broken alias would take a
  // contributor to the catalogue instead of the tool they asked for.
  for (const [alias, title] of [
    ['triage', 'Prepare'],
    ['prepare', 'Prepare'],
    ['text', 'Text'],
    ['trace', 'Shapes'],
    ['shapes', 'Shapes'],
    ['review', 'Shapes'],
  ]) {
    await page.goto(`/scan?mode=${alias}`);
    await expect(page).toHaveTitle(new RegExp(`^${title} — Vietnam Map Archive$`));
  }
});

test('auth-gated and legacy routes redirect', async ({ page }) => {
  await page.goto('/profile');
  await expect(page).toHaveURL(/\/login\?next=%2Fprofile$/);

  // Compared as strings, not regexes: half these targets carry a `?`, which a
  // RegExp reads as "the previous character is optional" — `/explore?mode=…`
  // would quietly match nothing and the assertion would never fail honestly.
  for (const [from, to] of [
    ['/view', '/explore'],
    ['/annotate', '/explore?mode=studio'],
    ['/studio', '/explore?mode=studio'],
    ['/create', '/explore?mode=story'],
    ['/contribute/label', '/scan?mode=prepare'],
    ['/contribute/digitalize', '/scan?mode=prepare'],
    ['/contribute/trace', '/scan?mode=shapes'],
    ['/contribute/review', '/scan?mode=shapes&tab=validate'],
    ['/image', '/catalog'],
    // /scan stopped being a public address in Sept 2026: the read-only viewer
    // it offered is /catalog/[id], which has the same tiles plus the record.
    ['/scan', '/catalog'],
    ['/scan?mode=nonsense', '/catalog'],
    ['/explore?mode=nonsense', '/explore'],
    ['/admin?tab=nonsense', '/admin?tab=status'],
    ['/admin/bulk', '/admin?tab=bulk'],
    ['/admin/status', '/admin?tab=status'],
    ['/place/rue-catinat', '/catalog/place/rue-catinat'],
  ]) {
    await page.goto(from);
    const landed = new URL(page.url());
    expect(landed.pathname + landed.search).toBe(to);
  }
});

/**
 * The sheet a retired link named has to survive the retirement.
 *
 * `/scan?map=<id>` was how /explore, the /catalog drawer and every bookmark
 * reached a scan. It redirects to that sheet's own page, which carries the
 * scan now — dropping the id and landing everyone on /catalog would turn one
 * broken habit into a hundred wrong pages. A `map` that is not a uuid is not
 * pasted into a path.
 */
test('a retired /scan link keeps the sheet it named', async ({ page }) => {
  // Synthetic references on purpose: the redirect is a URL rewrite in
  // `hooks.server.ts` and knows nothing about the row, so pinning it to a real
  // sheet would make this fail the day that sheet is unpublished — a data
  // change masquerading as a routing bug. Only the landing path is asserted.
  for (const ref of ['00000000-0000-4000-8000-000000000000', 'plan-de-saigon-1799']) {
    await page.goto(`/scan?map=${ref}`);
    expect(new URL(page.url()).pathname).toBe(`/catalog/${ref}`);
  }

  // `?map=` is a stranger's query string and whatever passes is pasted into a
  // path, so anything that is neither a uuid nor a slug is dropped instead.
  for (const junk of ['..%2Fadmin', 'Not A Slug', '']) {
    await page.goto(`/scan?map=${junk}`);
    expect(new URL(page.url()).pathname, junk).toBe('/catalog');
  }
});

// `?mode=annotate` is the name the tool shipped under and is still live in
// share links and bookmarks. The dispatcher aliases it to `studio` rather than
// redirecting, so the failure it guards against is silent: an unknown mode
// falls through to browse, and an old link would open the archive instead of
// the tool with no error anywhere.
test('an old ?mode=annotate link still opens the studio', async ({ page }) => {
  for (const mode of ['studio', 'annotate']) {
    await page.goto(`/explore?mode=${mode}`);
    await expect(page).toHaveTitle(/^Studio —/);
  }
});

test('sign-in carries ?next= into the OAuth redirect', async ({ page }) => {
  // Stop at the provider's authorize URL: nothing is signed in and nothing is written.
  let redirectTo = '';
  await page.route('**/auth/v1/authorize**', (route) => {
    redirectTo = new URL(route.request().url()).searchParams.get('redirect_to') ?? '';
    return route.abort();
  });
  await page.goto('/login?next=%2Fexplore%3Fmode%3Dstudio');
  await hydrated(page);
  await page.locator('.auth-btn').click();
  await expect.poll(() => redirectTo).not.toBe('');
  const url = new URL(redirectTo);
  expect(url.pathname).toBe('/auth/callback');
  expect(url.searchParams.get('next')).toBe('/explore?mode=studio');
});

test('a failed catalog load says so, and Retry recovers', async ({ page }) => {
  let fail = true;
  await page.route('**/api/search?include=maps**', (route) =>
    fail ? route.fulfill({ status: 500, body: 'boom' }) : route.continue()
  );
  await page.goto('/catalog');
  await hydrated(page);
  const alert = page.locator('.empty-state.error[role="alert"]');
  await expect(alert).toBeVisible();
  await expect(page.getByText('Nothing matches.')).toHaveCount(0);
  fail = false;
  await alert.getByRole('button', { name: 'Retry' }).click();
  await expect(alert).toHaveCount(0);
});

test('a failed georef queue is an error, not "every map is georeferenced"', async ({ page }) => {
  await page.route('**/rest/v1/maps**', (route) => route.fulfill({ status: 500, body: '{}' }));
  await page.goto('/contribute/georef');
  await hydrated(page);
  await expect(page.locator('.empty-state.error[role="alert"]')).toBeVisible();
  await expect(page.getByText('Every map is georeferenced')).toHaveCount(0);
});

test('an unknown address gets the site error page, with the nav and a way home', async ({
  page,
}) => {
  for (const [path, title] of [
    ['/no-such-page', 'Page not found'],
    ['/vi/no-such-page', 'Không tìm thấy trang'],
    ['/catalog/no-such-sheet-0000', /./],
  ] as const) {
    const res = await page.goto(path);
    expect(res?.status(), path).toBe(404);
    await expect(page.locator('h1.hero-title'), path).toHaveText(title);
    await expect(page.locator('nav.top-nav'), path).toBeVisible();
    await expect(page.locator('main a[href="/"]'), path).toBeVisible();
    await expect(page.locator('main a[href="/catalog"]'), path).toBeVisible();
  }
});
