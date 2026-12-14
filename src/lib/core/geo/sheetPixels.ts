/**
 * From a rectangle dragged on the map to a box in a sheet's own pixels.
 *
 * A rectangle that is square on the screen is a slightly bent quadrilateral on the scan (the
 * sheet is rotated, and the fit is not always a straight line), so the box is the bounding box
 * of points taken all round its edge, not of its four corners alone.
 */
import type { PixelBox } from '$lib/core/iiif/cropLink';

/** A box smaller than this in either side is not worth citing (about a letter's width). */
export const MIN_BOX_PIXELS = 16;

export type Pair = [number, number];

/** Points on the outline of an extent `[x0, y0, x1, y1]`, `perSide` along each side, in order. */
export function outlinePoints(extent: [number, number, number, number], perSide = 8): Pair[] {
  const [x0, y0, x1, y1] = extent;
  const out: Pair[] = [];
  for (let i = 0; i < perSide; i++) {
    const f = i / perSide;
    out.push([x0 + (x1 - x0) * f, y0]);
    out.push([x1, y0 + (y1 - y0) * f]);
    out.push([x1 - (x1 - x0) * f, y1]);
    out.push([x0, y1 - (y1 - y0) * f]);
  }
  return out;
}

export type PixelBoxResult =
  | {
      ok: true;
      box: PixelBox;
      /** the dragged box ran past the scan's edge and was cut */ cut: boolean;
    }
  | { ok: false; reason: 'off-sheet' | 'too-small' };

/** The integer box that covers `pixels`, cut to a `width` x `height` image. */
export function pixelBoxOf(pixels: Pair[], width: number, height: number): PixelBoxResult {
  const finite = pixels.filter(([x, y]) => Number.isFinite(x) && Number.isFinite(y));
  if (!finite.length) return { ok: false, reason: 'off-sheet' };
  const xs = finite.map(([x]) => x);
  const ys = finite.map(([, y]) => y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const x0 = Math.max(0, Math.floor(minX));
  const y0 = Math.max(0, Math.floor(minY));
  const x1 = Math.min(width, Math.ceil(maxX));
  const y1 = Math.min(height, Math.ceil(maxY));
  if (x1 <= x0 || y1 <= y0) return { ok: false, reason: 'off-sheet' };
  const box = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
  if (box.w < MIN_BOX_PIXELS || box.h < MIN_BOX_PIXELS) return { ok: false, reason: 'too-small' };
  const cut = minX < 0 || minY < 0 || maxX > width || maxY > height;
  return { ok: true, box, cut };
}

/**
 * The pixel box of a map rectangle on one sheet. `toPixel` takes a point of the same kind as the
 * extent (the caller converts to lng/lat inside it if the sheet's transform wants that).
 */
export function pixelBoxOfExtent(
  extent: [number, number, number, number],
  toPixel: (point: Pair) => Pair,
  width: number,
  height: number
): PixelBoxResult {
  let pixels: Pair[];
  try {
    pixels = outlinePoints(extent).map(toPixel);
  } catch {
    return { ok: false, reason: 'off-sheet' };
  }
  return pixelBoxOf(pixels, width, height);
}
