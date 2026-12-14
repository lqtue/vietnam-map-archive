// The Worker half of level 1: read the covering tiles from R2, decode, copy into
// one canvas the size of the region, resize, encode. Never decodes the whole map.
//
// Memory: the canvas is the region at the chosen pyramid level, capped by
// DEFAULT_MAX_CANVAS (4 B per pixel in JS); tiles are decoded one at a time and
// dropped. The JPEG codecs' wasm heaps (decode ~16 MB, encode 64-77 MB) are the
// rest of the budget, and the reason resize is plain JS below.

import decode, { init as initDecode } from '@jsquash/jpeg/decode';
import encode, { init as initEncode } from '@jsquash/jpeg/encode';
// @ts-ignore: wrangler turns a .wasm import into a compiled WebAssembly.Module
import DEC_WASM from '@jsquash/jpeg/codec/dec/mozjpeg_dec.wasm';
// @ts-ignore
import ENC_WASM from '@jsquash/jpeg/codec/enc/mozjpeg_enc.wasm';

import type { CropPlan } from './iiifCrop';

// Baseline, no trellis and no optimised tables: mozjpeg's defaults spend wasm
// memory on coefficient buffers that a few-hundred-kB answer does not need.
const ENCODE_OPTIONS = {
  quality: 85,
  progressive: false,
  optimize_coding: false,
  trellis_multipass: false,
  trellis_opt_zero: false,
  trellis_opt_table: false,
  trellis_loops: 1,
};

let ready: Promise<void> | null = null;
// Test aid: the codecs' linear memories, which grow to a high-water mark and
// never shrink, are the part of the 128 MB isolate budget local runs cannot see.
const memories: WebAssembly.Memory[] = [];
export const wasmBytes = () => memories.reduce((n, m) => n + m.buffer.byteLength, 0);
export const wasmParts = () =>
  memories.map((m) => Math.round(m.buffer.byteLength / 1048576)).join('/');

/** jsquash's own instantiateWasm, plus a note of the instance's memory. */
function tracked(mod: WebAssembly.Module) {
  return {
    instantiateWasm: (imports: WebAssembly.Imports, done: (i: WebAssembly.Instance) => void) => {
      const instance = new WebAssembly.Instance(mod, imports);
      const mem = [...Object.values(instance.exports), ...Object.values(imports.env ?? {})].find(
        (v) => v instanceof WebAssembly.Memory
      ) as WebAssembly.Memory | undefined;
      if (mem) memories.push(mem);
      done(instance);
      return instance.exports;
    },
  };
}

function init(): Promise<void> {
  ready ??= (async () => {
    // Workers have no ImageData; the codecs only read .data/.width/.height.
    if (typeof (globalThis as any).ImageData === 'undefined') {
      (globalThis as any).ImageData = class {
        constructor(
          public data: Uint8ClampedArray,
          public width: number,
          public height: number
        ) {}
        colorSpace = 'srgb';
      };
    }
    await (initDecode as any)(DEC_WASM, tracked(DEC_WASM));
    await (initEncode as any)(ENC_WASM, tracked(ENC_WASM));
  })();
  return ready;
}

export type CropStats = { tiles: number; canvasPx: number; wasmMB?: number; parts?: string };

/**
 * The JPEG for `plan`, or null when a covering tile is not in R2 (the caller
 * then does what it did before: proxy to the source).
 */
export async function renderCrop(
  tiles: R2Bucket,
  keyPrefix: string,
  plan: CropPlan
): Promise<{ jpeg: Uint8Array; stats: CropStats } | null> {
  await init();
  const { canvas: c } = plan;
  const canvas = new Uint8ClampedArray(c.w * c.h * 4);

  // Reads in parallel, decodes one at a time (wasm is single-threaded anyway,
  // and this keeps one decoded tile alive instead of all of them).
  const reads = plan.tiles.map(async (t) => {
    const obj = await tiles.get(keyPrefix + t.key);
    return obj ? obj.arrayBuffer() : null;
  });
  for (let i = 0; i < plan.tiles.length; i++) {
    const buf = await reads[i];
    if (!buf) return null;
    const t = plan.tiles[i];
    const img = await decode(buf);
    // Overlap of this tile (in level pixels) with the canvas.
    const x0 = Math.max(t.x, c.x);
    const y0 = Math.max(t.y, c.y);
    const x1 = Math.min(t.x + img.width, c.x + c.w);
    const y1 = Math.min(t.y + img.height, c.y + c.h);
    if (x1 <= x0) continue;
    for (let y = y0; y < y1; y++) {
      const src = ((y - t.y) * img.width + (x0 - t.x)) * 4;
      const dst = ((y - c.y) * c.w + (x0 - c.x)) * 4;
      canvas.set(img.data.subarray(src, src + (x1 - x0) * 4), dst);
    }
  }

  let out: ImageData = new ImageData(canvas, c.w, c.h);
  if (c.w !== plan.out.w || c.h !== plan.out.h) {
    out = new ImageData(
      areaResize(canvas, c.w, c.h, plan.out.w, plan.out.h),
      plan.out.w,
      plan.out.h
    );
  }
  const jpeg = new Uint8Array(await encode(out, ENCODE_OPTIONS));
  return {
    jpeg,
    stats: {
      tiles: plan.tiles.length,
      canvasPx: c.w * c.h,
      wasmMB: wasmBytes() / 1048576,
      parts: wasmParts(),
    },
  };
}

/**
 * Exact area-average resize (each output pixel is the mean of the source box it
 * covers, fractional edges weighted), separable, streaming by source row.
 *
 * It replaces a wasm Lanczos: that codec copies its input into its own heap and
 * held 46 MB for a 2 Mpx canvas and 90 MB for a 4 Mpx one, which with the JPEG
 * codecs is the whole 128 MB of a Worker. This one needs the output plus two
 * rows. The cost is softer detail than Lanczos on a downscale of 2x or more.
 */
export function areaResize(
  src: Uint8ClampedArray,
  sw: number,
  sh: number,
  dw: number,
  dh: number
): Uint8ClampedArray {
  const out = new Uint8ClampedArray(dw * dh * 4);
  const xs = sw / dw;
  const ys = sh / dh;
  const row = new Float32Array(dw * 4);
  const acc = new Float32Array(dw * 4);
  let oy = 0;
  let y0 = 0; // top edge of output row oy, in source rows
  let y1 = ys;
  acc.fill(0);
  for (let y = 0; y < sh && oy < dh; y++) {
    // horizontal pass of source row y
    row.fill(0);
    const base = y * sw * 4;
    for (let ox = 0; ox < dw; ox++) {
      const a = ox * xs;
      const b = a + xs;
      const i0 = Math.floor(a);
      const i1 = Math.min(sw, Math.ceil(b));
      let r = 0,
        g = 0,
        bl = 0,
        wsum = 0;
      for (let i = i0; i < i1; i++) {
        const w = Math.min(i + 1, b) - Math.max(i, a);
        const p = base + i * 4;
        r += src[p] * w;
        g += src[p + 1] * w;
        bl += src[p + 2] * w;
        wsum += w;
      }
      const o = ox * 4;
      row[o] = r / wsum;
      row[o + 1] = g / wsum;
      row[o + 2] = bl / wsum;
    }
    // vertical: this source row covers [y, y+1) and may straddle two output rows
    let top = y;
    while (top < y + 1 && oy < dh) {
      const bottom = Math.min(y + 1, y1);
      const w = bottom - top;
      for (let k = 0; k < acc.length; k++) acc[k] += row[k] * w;
      top = bottom;
      if (bottom >= y1 - 1e-9) {
        const o = oy * dw * 4;
        const inv = 1 / (y1 - y0);
        for (let ox = 0; ox < dw; ox++) {
          const k = ox * 4;
          out[o + k] = acc[k] * inv;
          out[o + k + 1] = acc[k + 1] * inv;
          out[o + k + 2] = acc[k + 2] * inv;
          out[o + k + 3] = 255;
        }
        acc.fill(0);
        oy++;
        y0 = y1;
        y1 = Math.min(sh, (oy + 1) * ys);
      }
    }
  }
  return out;
}
