import { expect, test } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { GcpTransformer } from '@allmaps/transform';
import {
  boxText,
  cropLink,
  cropPreviewLink,
  cropSize,
  parseVmaImage,
} from '../src/lib/core/iiif/cropLink';
import {
  MIN_BOX_PIXELS,
  outlinePoints,
  pixelBoxOf,
  pixelBoxOfExtent,
} from '../src/lib/core/geo/sheetPixels';
import { CITE_STYLES, cite, partsHtml, partsText } from '../src/lib/features/explore/citeStyles';
import { citationText, exploreBoxUrl, withCamera } from '../src/lib/features/explore/citeBox';

/** Pure checks for "Copy link to this box": the link, the size cap, the pixels. No browser, no network. */

const ID = '3d065384-bb09-4b8c-b46b-bf006d0c3ba3';
const BASE = `https://iiif.maparchive.vn/iiif/${ID}`;

test('a box under the cap is asked for at max, in the permanent image id and the region grammar', () => {
  const link = cropLink(BASE, { x: 1100, y: 550, w: 300, h: 300 });
  expect(link).toBe(`${BASE}/1100,550,300,300/max/0/default.jpg`);
  expect(link).toMatch(/\/iiif\/[0-9a-f-]{36}\/\d+,\d+,\d+,\d+\/(max|\d+,)\/0\/default\.jpg$/);
});

test('a box over 2,000,000 px is asked for at the widest width whose answer stays under the cap', () => {
  for (const [w, h] of [
    [2000, 1001],
    [7061, 4365],
    [3999, 3999],
    [3000, 300],
    [300, 3900],
  ] as const) {
    const size = cropSize({ x: 0, y: 0, w, h });
    if (w * h <= 2_000_000 && w <= 4000 && h <= 4000) {
      expect(size, `${w}x${h}`).toBe('max');
      continue;
    }
    expect(size, `${w}x${h}`).toMatch(/^\d+,$/);
    const width = parseInt(size, 10);
    const height = Math.max(1, Math.round((h * width) / w));
    expect(width * height, `${w}x${h} -> ${size}`).toBeLessThanOrEqual(2_000_000);
    expect(width, `${w}x${h}`).toBeLessThanOrEqual(4000);
    expect(height, `${w}x${h}`).toBeLessThanOrEqual(4000);
    // "largest": one pixel wider breaks a cap.
    const wider = width + 1;
    const widerHeight = Math.max(1, Math.round((h * wider) / w));
    expect(
      wider * widerHeight > 2_000_000 || wider > 4000 || widerHeight > 4000,
      `${w}x${h} -> ${size} not the widest`
    ).toBe(true);
  }
});

test('the cap edge: exactly 2,000,000 px is max, one more pixel is not', () => {
  expect(cropSize({ x: 0, y: 0, w: 2000, h: 1000 })).toBe('max');
  expect(cropSize({ x: 0, y: 0, w: 2001, h: 1000 })).toMatch(/^\d+,$/);
  expect(cropSize({ x: 0, y: 0, w: 4001, h: 100 })).toMatch(/^4000,$/);
});

test('a version segment of the base is kept, in the link and in the text', () => {
  const versioned = `${BASE}/v2`;
  expect(cropLink(`${versioned}/`, { x: 1, y: 2, w: 30, h: 40 })).toBe(
    `${versioned}/1,2,30,40/max/0/default.jpg`
  );
  const image = parseVmaImage(`${versioned}/info.json`)!;
  expect(image.version).toBe(2);
  expect(boxText(image, { x: 1, y: 2, w: 30, h: 40 })).toBe(`${ID}/v2 · 1,2,30,40`);
  expect(boxText(parseVmaImage(BASE)!, { x: 1, y: 2, w: 30, h: 40 })).toBe(`${ID} · 1,2,30,40`);
});

test('a base that is not ours gets no crop link, and neither does a slug', () => {
  for (const base of [
    'https://gallica.bnf.fr/iiif/ark:/12148/btv1b/f1',
    'https://iiif.maparchive.vn.evil.example/iiif/' + ID,
    'http://iiif.maparchive.vn/iiif/' + ID,
    'https://iiif.maparchive.vn/iiif/dai-hoc-saigon-1959',
    'https://example.org/iiif.maparchive.vn/iiif/' + ID,
    '',
  ]) {
    expect(cropLink(base, { x: 0, y: 0, w: 100, h: 100 }), base).toBeNull();
    expect(cropPreviewLink(base, { x: 0, y: 0, w: 100, h: 100 }), base).toBeNull();
    expect(parseVmaImage(base), base).toBeNull();
  }
  expect(parseVmaImage(null)).toBeNull();
});

test('the preview is a separate, small request that never asks for more pixels than the box has', () => {
  expect(cropPreviewLink(BASE, { x: 0, y: 0, w: 1200, h: 600 })).toBe(
    `${BASE}/0,0,1200,600/400,/0/default.jpg`
  );
  expect(cropPreviewLink(BASE, { x: 0, y: 0, w: 120, h: 60 })).toBe(
    `${BASE}/0,0,120,60/max/0/default.jpg`
  );
});

test('a box is cut to the image, and refused when it is off the sheet or too small', () => {
  const W = 7061;
  const H = 4365;
  const ok = pixelBoxOf(
    [
      [-50, 100],
      [300, 100],
      [300, 400],
      [-50, 400],
    ],
    W,
    H
  );
  expect(ok).toEqual({ ok: true, box: { x: 0, y: 100, w: 300, h: 300 }, cut: true });
  const inside = pixelBoxOf(
    [
      [10.2, 20.2],
      [110.4, 20.2],
      [110.4, 90.8],
      [10.2, 90.8],
    ],
    W,
    H
  );
  expect(inside).toEqual({ ok: true, box: { x: 10, y: 20, w: 101, h: 71 }, cut: false });
  const past = pixelBoxOf(
    [
      [W - 10, H - 10],
      [W + 500, H + 500],
    ],
    W,
    H
  );
  expect(past.ok).toBe(false);
  expect(
    pixelBoxOf(
      [
        [W + 10, 10],
        [W + 600, 400],
      ],
      W,
      H
    )
  ).toEqual({ ok: false, reason: 'off-sheet' });
  expect(
    pixelBoxOf(
      [
        [5, 5],
        [5 + MIN_BOX_PIXELS - 2, 400],
      ],
      W,
      H
    )
  ).toEqual({ ok: false, reason: 'too-small' });
  expect(pixelBoxOf([[Number.NaN, 5]], W, H)).toEqual({ ok: false, reason: 'off-sheet' });
});

test('outline points walk the four sides, a fixed number each', () => {
  const pts = outlinePoints([0, 0, 8, 4], 4);
  expect(pts).toHaveLength(16);
  expect(pts[0]).toEqual([0, 0]);
  for (const [x, y] of pts) {
    expect(x >= 0 && x <= 8 && y >= 0 && y <= 4).toBe(true);
    expect(x === 0 || x === 8 || y === 0 || y === 4).toBe(true);
  }
});

// ---- Pixels <-> ground, on the real control points of the 1959 plan ----

const fixture = JSON.parse(readFileSync('tests/fixtures/cite-box-1959-gcps.json', 'utf8')) as {
  width: number;
  height: number;
  gcps: { resource: [number, number]; geo: [number, number] }[];
};
const transformer = new GcpTransformer(fixture.gcps, 'polynomial');
const toPixel = (lngLat: [number, number]) =>
  transformer.transformToResource(lngLat) as [number, number];
const toLonLat = (px: [number, number]) => transformer.transformToGeo(px) as [number, number];

test('pixel -> ground -> pixel returns the same pixel to under half a pixel (the backward fit is its own least-squares fit, not an exact inverse)', () => {
  let worst = 0;
  for (const px of [
    [100, 100],
    [7000, 5000],
    [13900, 10700],
    [2500.5, 8000.25],
    [12522, 5709],
  ] as [number, number][]) {
    const back = toPixel(toLonLat(px));
    worst = Math.max(worst, Math.hypot(back[0] - px[0], back[1] - px[1]));
  }
  expect(worst).toBeLessThan(0.5);
});

test('a box dragged on the ground comes back as the box that covers it, and its corners fall back inside the drag', () => {
  // A 400 m x 300 m patch round the second control point, in degrees at Saigon's latitude.
  const [lng0, lat0] = fixture.gcps[1].geo;
  const dLng = 400 / 111_320 / Math.cos((lat0 * Math.PI) / 180);
  const dLat = 300 / 110_574;
  const extent: [number, number, number, number] = [
    lng0 - dLng / 2,
    lat0 - dLat / 2,
    lng0 + dLng / 2,
    lat0 + dLat / 2,
  ];
  const found = pixelBoxOfExtent(extent, toPixel, fixture.width, fixture.height);
  expect(found.ok).toBe(true);
  if (!found.ok) return;
  const { box } = found;
  // Every outline point lands inside the box (cut to integers).
  for (const p of outlinePoints(extent)) {
    const [x, y] = toPixel(p);
    expect(x).toBeGreaterThanOrEqual(box.x - 1);
    expect(x).toBeLessThanOrEqual(box.x + box.w + 1);
    expect(y).toBeGreaterThanOrEqual(box.y - 1);
    expect(y).toBeLessThanOrEqual(box.y + box.h + 1);
  }
  // Round trip: the box's own corners, sent to the ground and back, return to the corners.
  for (const [x, y] of [
    [box.x, box.y],
    [box.x + box.w, box.y],
    [box.x + box.w, box.y + box.h],
    [box.x, box.y + box.h],
  ] as [number, number][]) {
    const back = toPixel(toLonLat([x, y]));
    expect(Math.hypot(back[0] - x, back[1] - y)).toBeLessThan(0.5);
  }
  // The box is at the scale of the plan: a few hundred metres is hundreds of pixels, not thousands.
  expect(box.w).toBeGreaterThan(100);
  expect(box.w).toBeLessThan(3000);
});

test('a box on open ground far off the sheet is refused as off the sheet', () => {
  const found = pixelBoxOfExtent([0, 0, 0.01, 0.01], toPixel, fixture.width, fixture.height);
  expect(found).toEqual({ ok: false, reason: 'off-sheet' });
});

// ---- The "open this place" address ----

test('the Explore link puts the cited sheet first, centres the camera on the box, keeps the basemap', () => {
  const url = exploreBoxUrl(
    'https://maparchive.vn/explore?map=old-one,saigon-1959&view=split&at=106.7,10.7#@10.77,106.69,13z&base=g-satellite',
    ['saigon-1959', '34d4edb2-f7df-4c47-a65a-f6b471400396'],
    { lng: 106.70123456, lat: 10.76543219 },
    17.456
  );
  const u = new URL(url);
  expect(u.searchParams.get('map')).toBe('saigon-1959,old-one');
  expect(u.searchParams.get('view')).toBe('split');
  expect(u.searchParams.has('at')).toBe(false);
  expect(u.hash).toBe('#@10.76543,106.70123,17.46z&base=g-satellite');
  expect(withCamera('', { lng: 1, lat: 2 }, 3)).toBe('#@2.00000,1.00000,3.00z');
});

test.describe('citationText', () => {
  const words = {
    detail: 'detail',
    heldBy: 'Original held by',
    via: 'Vietnam Map Archive',
    accessed: 'Accessed',
  };
  const box = { x: 1100, y: 550, w: 300, h: 300 };
  const link = 'https://iiif.maparchive.vn/iiif/abc/1100,550,300,300/max/0/default.jpg';
  const day = new Date(Date.UTC(2026, 11, 14, 12));

  test('full record', () => {
    const c = citationText(
      {
        name: 'Đô thành Sài Gòn',
        year: 1959,
        creator: 'Nha Địa-Dư Quốc-Gia',
        holder: 'AGS Library',
        slug: '1959-do-thanh-sai-gon',
        sheetId: 'abc',
      },
      box,
      link,
      'https://maparchive.vn/',
      day,
      words
    );
    expect(c).toBe(
      'Nha Địa-Dư Quốc-Gia. Đô thành Sài Gòn (1959), detail 1100,550,300,300. Original held by AGS Library. ' +
        'Vietnam Map Archive, https://maparchive.vn/catalog/1959-do-thanh-sai-gon. ' +
        `${link}. Accessed 14 December 2026.`
    );
  });

  test('missing parts are left out, date label wins, uuid when no slug', () => {
    const c = citationText(
      { name: 'Plan', year: 1882, yearLabel: 'c. 1882', sheetId: 'abc' },
      box,
      link,
      'https://maparchive.vn',
      day,
      words
    );
    expect(c.startsWith('Plan (c. 1882), detail')).toBe(true);
    expect(c).not.toContain('held by');
    expect(c).toContain('/catalog/abc.');
  });
});

test.describe('citation styles', () => {
  const words = {
    detail: 'detail',
    heldBy: 'Original held by',
    via: 'Vietnam Map Archive',
    accessed: 'Accessed',
  };
  const full = {
    name: 'Đô thành Sài Gòn',
    year: 1959,
    creator: 'Nha Địa-Dư Quốc-Gia',
    holder: 'AGS Library',
    slug: '1959-do-thanh-sai-gon',
    sheetId: 'abc',
  };
  const bare = { name: 'Plan', sheetId: 'abc' };
  const link = 'https://iiif.maparchive.vn/iiif/abc/1100,550,300,300/max/0/default.jpg';
  const page = 'https://maparchive.vn/catalog/1959-do-thanh-sai-gon';
  const base = {
    origin: 'https://maparchive.vn',
    accessed: new Date(2026, 8, 4, 12),
    words,
    locale: 'en',
  };
  const whole = (style: (typeof CITE_STYLES)[number]['id'], src: typeof full | typeof bare) =>
    partsText(cite(style, { ...base, src, box: null }));

  test('the whole sheet, every part known', () => {
    expect(whole('plain', full)).toBe(
      `Nha Địa-Dư Quốc-Gia. Đô thành Sài Gòn (1959). Original held by AGS Library. Vietnam Map Archive, ${page}. Accessed 4 September 2026.`
    );
    expect(whole('chicago', full)).toBe(
      `Nha Địa-Dư Quốc-Gia. Đô thành Sài Gòn. Map. 1959. AGS Library. Vietnam Map Archive. Accessed September 4, 2026. ${page}.`
    );
    expect(whole('apa', full)).toBe(
      `Nha Địa-Dư Quốc-Gia. (1959). Đô thành Sài Gòn [Map]. AGS Library; Vietnam Map Archive. ${page}`
    );
    expect(whole('mla', full)).toBe(
      `Nha Địa-Dư Quốc-Gia. Đô thành Sài Gòn. 1959. AGS Library. Vietnam Map Archive, ${page}. Accessed 4 Sept. 2026.`
    );
    expect(whole('harvard', full)).toBe(
      `Nha Địa-Dư Quốc-Gia (1959) Đô thành Sài Gòn [Map]. AGS Library. Available at: ${page} (Accessed: 4 September 2026).`
    );
    expect(whole('bibtex', full)).toContain('  author = {{Nha Địa-Dư Quốc-Gia}},\n');
    expect(whole('ris', full)).toMatch(/^TY {2}- MAP\nAU {2}- Nha .*\nER {2}- $/s);
  });

  test('missing parts leave no gap, no double stop and no guess', () => {
    expect(whole('apa', bare)).toBe(
      'Plan [Map]. (n.d.). Vietnam Map Archive. https://maparchive.vn/catalog/abc'
    );
    expect(whole('harvard', bare)).toMatch(/^Plan \(n\.d\.\) \[Map\]\. Available at/);
    for (const { id } of CITE_STYLES) {
      const text = whole(id, bare);
      expect(text, id).not.toMatch(/undefined|null|\.\.| {2}(?![-\w])|\{\}/);
    }
    expect(whole('bibtex', bare)).not.toMatch(/author|year|note/);
  });

  test('a box puts its crop link in every style, and keeps the sheet page', () => {
    for (const { id } of CITE_STYLES) {
      const text = partsText(
        cite(id, { ...base, src: full, box: { box: { x: 1100, y: 550, w: 300, h: 300 }, link } })
      );
      expect(text, id).toContain(link);
      expect(text, id).toContain(page);
    }
  });

  test('titles are italic in the rich copy, and a name cannot break HTML or BibTeX', () => {
    const src = { ...bare, name: 'Sài Gòn <b> & 50%_{x}' };
    const parts = cite('apa', { ...base, src, box: null });
    expect(partsHtml(parts)).toContain('<i>Sài Gòn &lt;b&gt; &amp; 50%_{x}</i>');
    expect(partsText(cite('bibtex', { ...base, src, box: null }))).toContain(
      'title = {{Sài Gòn <b> \\& 50\\%\\_\\{x\\}}}'
    );
  });
});
