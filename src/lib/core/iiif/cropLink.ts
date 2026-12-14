/**
 * A link to one box on a scan, so a reader can cite the exact place and anyone can open it
 * and check. The image server (`iiif.maparchive.vn`) answers IIIF Image API 3.0 level 1:
 * any region `x,y,w,h` at `max`, `w,`, `,h` or `w,h`, with the answer capped in size.
 *
 * Pure: strings in, strings out. The caps match `DEFAULT_LIMITS` in `worker/src/iiifCrop.ts`
 * (and `info.json`'s `maxWidth`, `maxHeight`, `maxArea`); the worker is what enforces them.
 */

export const IIIF_CROP_HOST = 'iiif.maparchive.vn';
export const CROP_LIMITS = { maxWidth: 4000, maxHeight: 4000, maxArea: 2_000_000 } as const;
/** Width of the preview picture the cite panel loads, a separate small request. */
export const PREVIEW_WIDTH = 400;

export interface PixelBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** A sheet's image service, read off its IIIF base: the uuid is the permanent image id. */
export interface VmaImage {
  /** `https://iiif.maparchive.vn/iiif/<uuid>` with any `/v<N>` kept, no trailing slash. */
  base: string;
  /** The image's uuid: it does not change when the sheet's slug is re-minted. */
  imageId: string;
  /** N of `/v<N>` when the sheet was re-tiled (the pixels differ between versions), else null. */
  version: number | null;
}

const BASE =
  /^https:\/\/iiif\.maparchive\.vn\/iiif\/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?:\/v(\d+))?$/i;

/** The image behind an IIIF base URL, or null when it is not one of ours (then no crop link). */
export function parseVmaImage(base: string | null | undefined): VmaImage | null {
  if (!base) return null;
  const clean = base
    .trim()
    .replace(/\/info\.json$/, '')
    .replace(/\/+$/, '');
  const m = BASE.exec(clean);
  if (!m) return null;
  return {
    base: clean.replace(/^https:\/\/iiif\.maparchive\.vn/i, `https://${IIIF_CROP_HOST}`),
    imageId: m[1].toLowerCase(),
    version: m[2] ? Number(m[2]) : null,
  };
}

/**
 * What to ask for: `max` when the box fits under every cap, else the widest `w,` whose answer
 * still does (the server rounds the height to the nearest pixel; so does this).
 */
export function cropSize(box: PixelBox, limits = CROP_LIMITS): string {
  const { w, h } = box;
  if (w * h <= limits.maxArea && w <= limits.maxWidth && h <= limits.maxHeight) return 'max';
  let width = Math.min(limits.maxWidth, Math.floor(Math.sqrt((limits.maxArea * w) / h)));
  const height = (at: number) => Math.max(1, Math.round((h * at) / w));
  while (width > 1 && (width * height(width) > limits.maxArea || height(width) > limits.maxHeight))
    width -= 1;
  return `${width},`;
}

const region = (box: PixelBox) => `${box.x},${box.y},${box.w},${box.h}`;

/** The citation link: this box, as large as the server allows. Null for a host that is not ours. */
export function cropLink(base: string, box: PixelBox): string | null {
  const image = parseVmaImage(base);
  return image ? `${image.base}/${region(box)}/${cropSize(box)}/0/default.jpg` : null;
}

/** The same box small, for the panel's picture. Never asks for more pixels than the box has. */
export function cropPreviewLink(base: string, box: PixelBox, width = PREVIEW_WIDTH): string | null {
  const image = parseVmaImage(base);
  if (!image) return null;
  const size = box.w <= width ? 'max' : `${width},`;
  return `${image.base}/${region(box)}/${size}/0/default.jpg`;
}

/** The box as text for data use: `<image id>[/v<N>] · x,y,w,h`. */
export function boxText(image: VmaImage, box: PixelBox): string {
  const id = image.version ? `${image.imageId}/v${image.version}` : image.imageId;
  return `${id} · ${region(box)}`;
}
