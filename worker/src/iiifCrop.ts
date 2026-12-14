// IIIF Image API 3.0 level 1, planned over the tile pyramid `vips dzsave` wrote.
//
// Pure arithmetic only (no Workers globals, no wasm), so tests can import it the
// way they import `iiifKeys.ts`. The Worker half, which fetches, decodes and
// stitches, is `iiifCropRender.ts`.
//
// What level 1 asks of a service (https://iiif.io/api/image/3.0/compliance/):
//   region  full, x,y,w,h in pixels, square
//   size    max, w, ,h, w,h            (no upscaling, no pct, no !w,h)
//   rotation 0   quality default   format jpg
// Everything else that is valid IIIF syntax is answered 501 (spec 4.2, 7.3);
// syntax that is not IIIF at all, or a size the service will not produce, is 400.

export type PyramidInfo = {
  width: number;
  height: number;
  tileWidth: number;
  tileHeight: number;
  /** Ascending powers of two, as in info.json `tiles[0].scaleFactors`. */
  scaleFactors: number[];
};

export type Limits = { maxWidth: number; maxHeight: number; maxArea: number };

/**
 * 2 Mpx, not 4: the JPEG encoder's wasm heap measured ~17 B per output pixel
 * (77 MB at 4 Mpx, 64 MB at 2 Mpx incl. growth), which with the decoder and the
 * canvas does not fit a 128 MB isolate at 4 Mpx. Local workerd does not enforce
 * that limit, so confirm on a production-like deploy before raising it.
 */
export const DEFAULT_LIMITS: Limits = { maxWidth: 4000, maxHeight: 4000, maxArea: 2_000_000 };

/**
 * The most pixels one stitched canvas may hold. The canvas is the region at the
 * chosen pyramid level (up to 4x the answer's area), held as RGBA and then copied
 * into the resize codec's wasm memory, so it is the term that decides whether a
 * request fits the Worker's 128 MB. Over it, the planner takes a coarser level
 * and accepts a slightly softer picture rather than a crash.
 */
export const DEFAULT_MAX_CANVAS = 4_000_000;

/** Hard stop on R2 reads per request, far above anything the area cap can reach. */
export const MAX_TILES = 300;

export type CropPlan = {
  /** The region in full-resolution pixels, clipped to the image. */
  region: { x: number; y: number; w: number; h: number };
  /** The size of the answer. */
  out: { w: number; h: number };
  /** Pyramid level used, as a scale factor. */
  sf: number;
  /** The region in that level's pixels: the canvas to build. */
  canvas: { x: number; y: number; w: number; h: number };
  /** Covering tiles; `key` is the bare IIIF path under tiles/{mapId}{version}. */
  tiles: { key: string; x: number; y: number }[];
};

export type PlanResult =
  { ok: true; plan: CropPlan } | { ok: false; status: 400 | 501; message: string };

const bad = (message: string): PlanResult => ({ ok: false, status: 400, message });
const unsupported = (message: string): PlanResult => ({ ok: false, status: 501, message });

/**
 * `rest` is `/{region}/{size}/{rotation}/{quality}.{format}`, version already
 * peeled. Returns null when it is not that shape at all (let the caller 404).
 */
export function splitImageRequest(rest: string) {
  const m = rest.match(/^\/([^/]+)\/([^/]+)\/([^/]+)\/([^/.]+)\.([^/.]+)$/);
  return m ? { region: m[1], size: m[2], rotation: m[3], quality: m[4], format: m[5] } : null;
}

function parseRegion(
  s: string,
  W: number,
  H: number
): { x: number; y: number; w: number; h: number } | PlanResult {
  if (s === 'full') return { x: 0, y: 0, w: W, h: H };
  if (s === 'square') {
    const side = Math.min(W, H);
    return { x: Math.floor((W - side) / 2), y: Math.floor((H - side) / 2), w: side, h: side };
  }
  if (s.startsWith('pct:')) {
    return /^pct:\d+(\.\d+)?(,\d+(\.\d+)?){3}$/.test(s)
      ? unsupported('Percentage regions are not supported (level 1)')
      : bad('Malformed region');
  }
  const m = s.match(/^(\d+),(\d+),(\d+),(\d+)$/);
  if (!m) return bad('Malformed region');
  const [x, y, w, h] = m.slice(1).map(Number);
  if (w === 0 || h === 0) return bad('Region has zero size');
  if (x >= W || y >= H) return bad('Region is outside the image');
  // 4.1: a region past the edge is cropped, not padded.
  return { x, y, w: Math.min(w, W - x), h: Math.min(h, H - y) };
}

/** The largest pyramid level at least as fine as the answer needs. */
export function pickScaleFactor(scaleFactors: number[], need: number): number {
  let sf = scaleFactors[0] ?? 1;
  for (const f of scaleFactors) if (f <= need + 1e-9) sf = f;
  return sf;
}

export function planCrop(
  rest: string,
  info: PyramidInfo,
  limits: Limits = DEFAULT_LIMITS,
  maxCanvas: number = DEFAULT_MAX_CANVAS
): PlanResult | null {
  const p = splitImageRequest(rest);
  if (!p) return null;
  const { width: W, height: H } = info;

  const rotation = p.rotation;
  if (!/^!?\d+(\.\d+)?$/.test(rotation)) return bad('Malformed rotation');
  if (rotation !== '0') return unsupported('Only rotation 0 is supported (level 1)');
  if (!/^[a-z]+$/.test(p.quality)) return bad('Malformed quality');
  if (p.quality !== 'default') {
    return ['color', 'gray', 'bitonal'].includes(p.quality)
      ? unsupported('Only the default quality is supported (level 1)')
      : bad('Unknown quality');
  }
  if (p.format !== 'jpg') {
    return ['png', 'tif', 'gif', 'jp2', 'pdf', 'webp'].includes(p.format)
      ? unsupported('Only jpg is supported (level 1)')
      : bad('Unknown format');
  }

  const r = parseRegion(p.region, W, H);
  if ('ok' in r) return r;

  // ── size ────────────────────────────────────────────────────────────────
  let ow: number;
  let oh: number;
  const s = p.size;
  if (s.startsWith('^')) {
    // A well-formed `^` size is valid IIIF that level 1 lacks (501); anything
    // else after the caret is a syntax error (400), 4.2.
    return /^\^(max|\d*,\d*|\d+,\d+|!\d+,\d+|pct:\d+(\.\d+)?)$/.test(s) && s !== '^,'
      ? unsupported('Upscaling is not supported (level 1)')
      : bad('Malformed size');
  }
  if (s.startsWith('pct:')) {
    // 4.2: pct:n must not exceed 100 without `^`, and that is a syntax error (400);
    // pct:50 is valid IIIF that only level 2 services answer.
    const n = Number(s.slice(4));
    if (!(n > 0) || Number.isNaN(n)) return bad('Malformed size');
    return n > 100
      ? bad('Size is larger than the region (no upscaling)')
      : unsupported('Percentage sizes are not supported (level 1)');
  }
  if (s.startsWith('!')) {
    const m = s.match(/^!(\d+),(\d+)$/);
    if (!m || Number(m[1]) === 0 || Number(m[2]) === 0) return bad('Malformed size');
    // Without `^` a box larger than the region on both axes asks for an upscale (400).
    return Number(m[1]) > r.w && Number(m[2]) > r.h
      ? bad('Size is larger than the region (no upscaling)')
      : unsupported('Confined sizes are not supported (level 1)');
  }
  if (s === 'max') {
    // 4.2: max is the largest size the service offers for the region, and
    // maxWidth / maxHeight / maxArea are exactly such an offer. Never upscaled.
    const f = Math.min(
      1,
      limits.maxWidth / r.w,
      limits.maxHeight / r.h,
      Math.sqrt(limits.maxArea / (r.w * r.h))
    );
    ow = f === 1 ? r.w : Math.max(1, Math.floor(r.w * f));
    oh = f === 1 ? r.h : Math.max(1, Math.floor(r.h * f));
  } else {
    const m = s.match(/^(\d*),(\d*)$/);
    if (!m || (m[1] === '' && m[2] === '')) return bad('Malformed size');
    const w = m[1] === '' ? null : Number(m[1]);
    const h = m[2] === '' ? null : Number(m[2]);
    if (w === 0 || h === 0) return bad('Size has zero width or height');
    if (w !== null && h !== null) {
      ow = w;
      oh = h;
    } else if (w !== null) {
      ow = w;
      oh = Math.max(1, Math.round((r.h * w) / r.w));
    } else {
      oh = h!;
      ow = Math.max(1, Math.round((r.w * h!) / r.h));
    }
    // 4.2: without `^` an answer larger than the region is an error, not an upscale.
    if (ow > r.w || oh > r.h) return bad('Size is larger than the region (no upscaling)');
  }
  if (ow > limits.maxWidth || oh > limits.maxHeight || ow * oh > limits.maxArea) {
    return bad(
      `Size ${ow}x${oh} exceeds the service limits ` +
        `(maxWidth ${limits.maxWidth}, maxHeight ${limits.maxHeight}, maxArea ${limits.maxArea})`
    );
  }

  // ── which pyramid level, which tiles ────────────────────────────────────
  let sf = pickScaleFactor(info.scaleFactors, Math.min(r.w / ow, r.h / oh));
  for (const f of info.scaleFactors) {
    if (f > sf && (r.w / sf) * (r.h / sf) > maxCanvas) sf = f;
  }
  const levelW = Math.ceil(W / sf);
  const levelH = Math.ceil(H / sf);
  const cx0 = Math.floor(r.x / sf);
  const cy0 = Math.floor(r.y / sf);
  const cx1 = Math.min(levelW, Math.ceil((r.x + r.w) / sf));
  const cy1 = Math.min(levelH, Math.ceil((r.y + r.h) / sf));

  const stepX = info.tileWidth * sf;
  const stepY = info.tileHeight * sf;
  const tiles: CropPlan['tiles'] = [];
  for (let ty = Math.floor(r.y / stepY) * stepY; ty < r.y + r.h; ty += stepY) {
    for (let tx = Math.floor(r.x / stepX) * stepX; tx < r.x + r.w; tx += stepX) {
      // The key spelling dzsave wrote, see `widthOnlySizeToExplicit`.
      const tw = Math.min(stepX, W - tx);
      const th = Math.min(stepY, H - ty);
      tiles.push({
        key: `/${tx},${ty},${tw},${th}/${Math.ceil(tw / sf)},${Math.ceil(th / sf)}/0/default.jpg`,
        x: tx / sf,
        y: ty / sf,
      });
    }
  }
  if (tiles.length > MAX_TILES) return bad('Request needs too many tiles');

  return {
    ok: true,
    plan: {
      region: r,
      out: { w: ow, h: oh },
      sf,
      canvas: { x: cx0, y: cy0, w: cx1 - cx0, h: cy1 - cy0 },
      tiles,
    },
  };
}

/** Read what the planner needs out of a dzsave info.json. */
export function pyramidInfoOf(info: any): PyramidInfo | null {
  const t = info?.tiles?.[0];
  if (
    !(info?.width > 0) ||
    !(info?.height > 0) ||
    !(t?.width > 0) ||
    !Array.isArray(t.scaleFactors) ||
    !t.scaleFactors.length
  )
    return null;
  return {
    width: info.width,
    height: info.height,
    tileWidth: t.width,
    tileHeight: t.height ?? t.width,
    scaleFactors: [...t.scaleFactors].sort((a: number, b: number) => a - b),
  };
}
