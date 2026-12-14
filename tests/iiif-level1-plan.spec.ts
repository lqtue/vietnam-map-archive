import { expect, test } from '@playwright/test';
import { DEFAULT_LIMITS, pickScaleFactor, planCrop, pyramidInfoOf } from '../worker/src/iiifCrop';

// 3d065384-…: 7061 x 4365, scale factors 1-16, as `vips dzsave --layout iiif3` wrote it.
const info = pyramidInfoOf({
  width: 7061,
  height: 4365,
  tiles: [{ scaleFactors: [1, 2, 4, 8, 16], width: 256 }],
})!;

const plan = (rest: string) => planCrop(rest, info);
const ok = (rest: string) => {
  const r = plan(rest);
  if (!r || !r.ok) throw new Error(`expected a plan for ${rest}: ${JSON.stringify(r)}`);
  return r.plan;
};

test('a corner crop at full size reads the four tiles that cover it, at the bare key spelling', () => {
  const p = ok('/0,0,300,300/300,300/0/default.jpg');
  expect(p.sf).toBe(1);
  expect(p.out).toEqual({ w: 300, h: 300 });
  expect(p.tiles.map((t) => t.key)).toEqual([
    '/0,0,256,256/256,256/0/default.jpg',
    '/256,0,256,256/256,256/0/default.jpg',
    '/0,256,256,256/256,256/0/default.jpg',
    '/256,256,256,256/256,256/0/default.jpg',
  ]);
});

test('the level is the coarsest one still at least as fine as the answer', () => {
  expect(pickScaleFactor([1, 2, 4, 8, 16], 3.9)).toBe(2);
  expect(pickScaleFactor([1, 2, 4, 8, 16], 4)).toBe(4);
  expect(pickScaleFactor([1, 2, 4, 8, 16], 100)).toBe(16);
  expect(ok('/0,0,2000,2000/800,/0/default.jpg').sf).toBe(2);
});

test('edge tiles use their clipped size in the key', () => {
  const p = ok('/6900,4300,161,65/161,65/0/default.jpg');
  expect(p.tiles.at(-1)!.key).toBe('/6912,4352,149,13/149,13/0/default.jpg');
});

test('full, square and max follow the limits, never upscaling', () => {
  expect(
    ok('/full/max/0/default.jpg').out.w * ok('/full/max/0/default.jpg').out.h
  ).toBeLessThanOrEqual(DEFAULT_LIMITS.maxArea);
  expect(ok('/full/1600,/0/default.jpg').out).toEqual({ w: 1600, h: 989 });
  expect(ok('/square/500,/0/default.jpg').region).toEqual({ x: 1348, y: 0, w: 4365, h: 4365 });
  expect(ok('/0,0,300,300/max/0/default.jpg').out).toEqual({ w: 300, h: 300 });
});

test('over the cap is 400; valid IIIF this service lacks is 501; nonsense is 400', () => {
  const status = (rest: string) => {
    const r = plan(rest);
    return r && !r.ok ? r.status : r ? 200 : null;
  };
  expect(status('/full/1500,1500/0/default.jpg')).toBe(400);
  expect(status('/full/4001,/0/default.jpg')).toBe(400);
  expect(status('/0,0,100,100/200,/0/default.jpg')).toBe(400);
  expect(status('/full/^200,/0/default.jpg')).toBe(501);
  expect(status('/full/^>8xF9/0/default.jpg')).toBe(400);
  expect(status('/pct:10,10,50,50/max/0/default.jpg')).toBe(501);
  expect(status('/full/pct:50/0/default.jpg')).toBe(501);
  expect(status('/full/pct:200/0/default.jpg')).toBe(400);
  expect(status('/full/!100,100/0/default.jpg')).toBe(501);
  expect(status('/0,0,300,300/!400,400/0/default.jpg')).toBe(400);
  expect(status('/full/max/90/default.jpg')).toBe(501);
  expect(status('/full/max/0/gray.jpg')).toBe(501);
  expect(status('/full/max/0/default.png')).toBe(501);
  expect(status('/banana/max/0/default.jpg')).toBe(400);
  expect(status('/full/max/0/default.jpgg')).toBe(400);
  expect(status('/7061,0,10,10/max/0/default.jpg')).toBe(400);
  expect(status('/0,0,0,10/max/0/default.jpg')).toBe(400);
  expect(status('/info.json')).toBeNull();
});
