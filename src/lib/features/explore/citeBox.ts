/**
 * The address that opens Explore on a cited box: the current share link, the cited sheet on
 * top, the camera centred on the box. Pure (no `$app`), so a test can run it.
 */

/** `#@<lat>,<lng>,<zoom>z`, keeping any `&base=` the link already carries. */
export function withCamera(
  hash: string,
  centre: { lng: number; lat: number },
  zoom: number
): string {
  const raw = hash.replace(/^#/, '');
  const rest = raw.startsWith('@') ? raw.replace(/^@[^&]*/, '') : raw ? `&${raw}` : '';
  const camera = `@${centre.lat.toFixed(5)},${centre.lng.toFixed(5)},${zoom.toFixed(2)}z`;
  return `#${camera}${rest}`;
}

/**
 * `href` with the cited sheet first in `?map=` and the camera on the box. `sheetRefs[0]` is what
 * gets written (the slug, its readable address); the others are its other spellings (the uuid),
 * dropped from the rest of the stack, which stays so the link shows what the reader saw.
 */
export function exploreBoxUrl(
  href: string,
  sheetRefs: string[],
  centre: { lng: number; lat: number },
  zoom: number
): string {
  const url = new URL(href);
  const others = (url.searchParams.get('map') ?? '')
    .split(',')
    .filter((ref) => ref && !sheetRefs.includes(ref));
  url.searchParams.set('map', [sheetRefs[0], ...others].slice(0, 4).join(','));
  url.search = url.search.replace(/%2C/gi, ',');
  url.searchParams.delete('at');
  url.hash = withCamera(url.hash, centre, zoom);
  return url.href;
}
