import { test, expect } from '@playwright/test';
import {
  FEATURED_ID,
  IIIF_ORIGIN,
  annotationAddress,
  exploreHeadHints,
} from '../src/lib/features/explore/exploreFeatured';

const hints = (href: string) => exploreHeadHints(new URL(href));

test('the plain address asks for the featured plan: its annotation and its info.json', () => {
  const html = hints('https://maparchive.vn/explore');
  expect(html).toContain(`href="${annotationAddress(FEATURED_ID)}"`);
  expect(html).toContain(`href="${IIIF_ORIGIN}/iiif/${FEATURED_ID}/info.json"`);
  expect(html.match(/rel="preload" as="fetch" crossorigin="anonymous"/g)).toHaveLength(2);
  expect(hints('https://maparchive.vn/explore?mode=browse')).toBe(html);
});

test('a link that names its own sheet, story, survey or editor gets no featured-plan hints', () => {
  for (const q of [
    '?map=do-thanh-sai-gon',
    '?story=abc',
    '?series=l7014',
    '?mode=studio',
    '?mode=story',
  ])
    expect(hints(`https://maparchive.vn/explore${q}`)).toBe('');
});

test('on localhost the annotation is the local one, as annotationUrlForSource rewrites it', () => {
  expect(hints('http://localhost:5173/explore')).toContain(
    `href="http://localhost:5173/api/maps/${FEATURED_ID}/annotation"`
  );
});
