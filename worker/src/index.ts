interface Env {
  TILES: R2Bucket;
  /**
   * `"1"` turns on IIIF Image API level 1: crops, squares and arbitrary sizes
   * stitched from the stored tile pyramid, `profile: level1` in info.json.
   * Unset (the default, and what wrangler.toml ships) leaves every response as
   * it was. Not set anywhere in the repo; local runs pass `--var IIIF_LEVEL1:1`.
   */
  IIIF_LEVEL1?: string;
  /** Test only: skip the edge cache so repeated timings measure the work. */
  IIIF_CROP_NOCACHE?: string;
  /** Test only: add X-VMA-Tiles / X-VMA-Canvas-Px headers to crop answers. */
  IIIF_CROP_DEBUG?: string;
  /** Test only: override the canvas pixel cap. */
  IIIF_CROP_CANVAS?: string;
  /** Test only: override maxArea (default 4,000,000). */
  IIIF_CROP_MAXAREA?: string;
}

import type { FullSizeDir } from './iiifKeys';
import { DEFAULT_LIMITS, planCrop, pyramidInfoOf } from './iiifCrop';
import { renderCrop } from './iiifCropRender';
import {
  explicitFullSizeToWidthOnly,
  fullMaxToSize,
  fullSizeOf,
  iiifR2Key,
  parseFullSizeDirs,
  sizesNotMistakenForLevels,
  splitIiifPath,
  wholeRegionToFull,
  widthOnlySizeToExplicit,
} from './iiifKeys';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
  // PMTiles is read entirely by byte range, so the browser must be allowed to
  // send Range and to read back Content-Range / Content-Length.
  'Access-Control-Allow-Headers': 'Content-Type, Range',
  'Access-Control-Expose-Headers': 'Content-Length, Content-Range, ETag',
};

function safeResponse(response: Response): Response {
  const headers = new Headers(response.headers);
  headers.set('X-Content-Type-Options', 'nosniff');
  headers.set('Content-Security-Policy', "default-src 'none'; sandbox");
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

/**
 * Serve a whole R2 object with Range support.
 *
 * The basemap is one ~37 MB PMTiles archive; a client never wants all of it, it
 * seeks a directory and then a tile. Without 206 support the library would pull
 * the entire file on the first request.
 */
async function serveRange(env: Env, key: string, request: Request): Promise<Response> {
  const range = request.headers.get('Range');
  const m = range?.match(/^bytes=(\d+)-(\d*)$/);

  const obj = m
    ? await env.TILES.get(key, {
        range: m[2] ? { offset: +m[1], length: +m[2] - +m[1] + 1 } : { offset: +m[1] },
      })
    : await env.TILES.get(key);

  if (!obj) return new Response('Not found', { status: 404, headers: CORS_HEADERS });

  const headers: Record<string, string> = {
    'Content-Type': 'application/octet-stream',
    'Cache-Control': 'public, max-age=86400',
    'Accept-Ranges': 'bytes',
    ETag: obj.httpEtag,
    ...CORS_HEADERS,
  };

  if (m && obj.range && 'offset' in obj.range) {
    const start = obj.range.offset ?? 0;
    const length = obj.range.length ?? obj.size - start;
    headers['Content-Range'] = `bytes ${start}-${start + length - 1}/${obj.size}`;
    return new Response(request.method === 'HEAD' ? null : obj.body, { status: 206, headers });
  }

  headers['Content-Length'] = String(obj.size);
  return new Response(request.method === 'HEAD' ? null : obj.body, { status: 200, headers });
}

/**
 * What `full/` actually holds for this map, widest last.
 *
 * One R2 Class A op, and only on a cache miss. It buys the two things the old
 * synthesised `sizes` array could not: an advertisement that is true, and a
 * `full/max` that resolves. info.json is already `s-maxage=3600` at the colo
 * and tiles are `immutable`, so the list runs once per colo per hour rather
 * than once per view.
 *
 * `null` means the list itself failed — the caller falls back to the old
 * behaviour rather than erroring the request. `[]` means it succeeded and there
 * is nothing under `full/`, which is an answer, not a failure.
 */
async function listFullSizeDirs(
  env: Env,
  mapId: string,
  version: string
): Promise<FullSizeDir[] | null> {
  try {
    const listed = await env.TILES.list({
      prefix: `${iiifR2Key(mapId, version, '/full')}/`,
      delimiter: '/',
    });
    // No pagination: `full/` holds a handful of directories (dzsave's single
    // top-level tile plus tile_map.sh's three thumbnails), far under one page.
    return parseFullSizeDirs(listed.delimitedPrefixes ?? []);
  } catch {
    return null;
  }
}

const limitsOf = (env: Env) => {
  const maxArea = Number(env.IIIF_CROP_MAXAREA) || DEFAULT_LIMITS.maxArea;
  return { ...DEFAULT_LIMITS, maxArea };
};

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response('Method not allowed', { status: 405 });
    }

    const url = new URL(request.url);

    // /basemap/{file}.pmtiles — the OpenStreetMap basemap, self-hosted so the
    // app depends on no third-party tile server. Range requests only.
    //
    // Not edge-cached: cache.put() rejects a 206, and every read here is a
    // range read. Putting this file behind an R2 custom domain would let
    // Cloudflare's CDN serve the ranges itself — see docs/guides/admin-tooling.md.
    const basemap = url.pathname.match(/^\/basemap\/([A-Za-z0-9._-]+)$/);
    if (basemap) return safeResponse(await serveRange(env, `basemap/${basemap[1]}`, request));

    // /iiif/{mapId}[/v{N}]/info.json
    // /iiif/{mapId}[/v{N}]/{region}/{size}/{rotation}/{quality}.{format}
    //
    // The version segment is optional and peeled off here, so every rewrite
    // below sees the same `rest` it saw before versions existed. Without the
    // peel the old regex still produces the right key by accident, but
    // `widthOnlySizeToExplicit` and `wholeRegionToFull` — both anchored on the
    // region — stop matching, which sends every tile of a re-tiled map to the
    // proxy instead of to the copy we just made.
    // RFC 3986 2.3: %2D is the same character as `-`. The IIIF validator
    // percent-encodes every character of the identifier and expects it to
    // resolve, so with level 1 on the id segment's unreserved escapes are undone
    // first. Flag off, the path goes to splitIiifPath exactly as it came.
    const pathname =
      env.IIIF_LEVEL1 === '1'
        ? url.pathname.replace(/^\/iiif\/[^/]+/, (m) => m.replace(/%2[Dd]/g, '-'))
        : url.pathname;
    const parts = splitIiifPath(pathname);
    if (!parts) {
      // Level 1: a well-formed image id followed by a path that splitIiifPath
      // refuses on purpose (a backslash, a second escape layer, a dot segment) is
      // a bad request (400, 4.x / 7.3), not a missing image. The validator's
      // random-string tests send exactly that. Flag off: 404, as before.
      if (env.IIIF_LEVEL1 === '1' && /^\/iiif\/[0-9a-f-]{36}(-\d{8})?\/./i.test(pathname)) {
        return new Response(JSON.stringify({ error: 'Bad request' }), {
          status: 400,
          headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
        });
      }
      return new Response('Not found', { status: 404, headers: CORS_HEADERS });
    }

    const { mapId, version, rest } = parts;
    const key = iiifR2Key(mapId, version, rest);

    // Level 1 asks for baseUriRedirect: the bare image URI sends a client to
    // its info.json with a 303. Flag-on only; flag-off the bare URI is what it was.
    if (env.IIIF_LEVEL1 === '1' && (rest === '' || rest === '/')) {
      return new Response(null, {
        status: 303,
        headers: { Location: `${url.origin}/iiif/${mapId}${version}/info.json`, ...CORS_HEADERS },
      });
    }

    // ── Edge cache ────────────────────────────────────────────────────────
    // A Worker response is not cached unless we cache it, so before this every
    // tile request — including one for a tile another visitor had already
    // fetched through the same colo — went to R2 storage: measured 310-950ms
    // TTFB from HKG, no cf-cache-status header at all, 7.1s for 12 sequential
    // tiles. A derivative of a scanned map never changes, so it belongs in the
    // colo's cache; the `immutable` header we already send only ever reached
    // the one browser that asked.
    //
    // info.json is cached too. The rewrite it goes through is a pure function
    // of the request URL — the `id` it injects is that URL minus /info.json —
    // so a cache keyed on the URL cannot serve a wrong answer. It is worth
    // caching because it is head-of-line: the renderer needs the image's
    // dimensions before it can ask for a single tile, so its latency is added
    // to every map view rather than overlapped with anything.
    //
    // Its s-maxage is an hour rather than a year because a re-tiled map can
    // change size. After running tile_map.sh again on a map that is already
    // live, either wait the hour or purge that URL from the dashboard.
    //
    // HEAD is excluded because cache.match keys on GET.
    //
    // The key is the URL without its query string. No IIIF request carries
    // one, so a query only ever split one image into many cache entries — and
    // anyone could skip the cache by adding `?1`, `?2`, … to every tile.
    const cacheable = request.method === 'GET' && env.IIIF_CROP_NOCACHE !== '1';
    const cache = caches.default;
    const cacheUrl = new URL(url.href);
    cacheUrl.search = '';
    const cacheKey = new Request(cacheUrl.href, { method: 'GET' });

    if (cacheable) {
      const hit = await cache.match(cacheKey);
      if (hit) return safeResponse(hit);
    }

    const response = safeResponse(
      await this.serveIiif(request, env, url, mapId, version, rest, key)
    );

    // Only success: a 404 here means the tile is missing from R2 *and* the
    // origin refused it, and both of those can stop being true.
    if (cacheable && response.ok) {
      ctx.waitUntil(cache.put(cacheKey, response.clone()));
    }
    return response;
  },

  async serveCrop(
    env: Env,
    mapId: string,
    version: string,
    rest: string
  ): Promise<Response | null> {
    const infoObj = await env.TILES.get(iiifR2Key(mapId, version, '/info.json'));
    if (!infoObj) return null;
    let pyramid;
    try {
      pyramid = pyramidInfoOf(JSON.parse(await infoObj.text()));
    } catch {
      return null;
    }
    if (!pyramid) return null;
    const planned = planCrop(
      rest,
      pyramid,
      limitsOf(env),
      Number(env.IIIF_CROP_CANVAS) || undefined
    );
    if (!planned) {
      // Not `{region}/{size}/{rotation}/{quality}.{format}` at all, on an image
      // we do hold: a syntax error (400), not a missing image. (A raw backslash in
      // the URL reaches the Worker as an extra `/`, which lands here.)
      return new Response(JSON.stringify({ error: 'Malformed IIIF request' }), {
        status: 400,
        headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
      });
    }
    if (!planned.ok) {
      return new Response(JSON.stringify({ error: planned.message }), {
        status: planned.status,
        headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
      });
    }
    const out = await renderCrop(env.TILES, iiifR2Key(mapId, version, ''), planned.plan);
    if (!out) return null;
    const debug: Record<string, string> =
      env.IIIF_CROP_DEBUG === '1'
        ? {
            'X-VMA-Tiles': String(out.stats.tiles),
            'X-VMA-Canvas-Px': String(out.stats.canvasPx),
            'X-VMA-Wasm-MB': `${(out.stats.wasmMB ?? 0).toFixed(1)} (${out.stats.parts})`,
          }
        : {};
    return new Response(out.jpeg, {
      headers: {
        'Content-Type': 'image/jpeg',
        'Cache-Control': 'public, max-age=31536000, immutable',
        ...debug,
        ...CORS_HEADERS,
      },
    });
  },

  async serveIiif(
    request: Request,
    env: Env,
    url: URL,
    mapId: string,
    version: string,
    rest: string,
    key: string
  ): Promise<Response> {
    // ── R2 cache hit ──────────────────────────────────────────────────────
    // Every candidate below is the same request spelled the way something
    // actually wrote it to the bucket. `get` re-attaches the version prefix, so
    // each rewrite keeps working on the bare path it was written against.
    const get = (path: string) => env.TILES.get(iiifR2Key(mapId, version, path));

    // Level 1: `full/400,461` asks for 400 x 461 exactly (3.0, 4.2), distorting
    // the aspect if need be. The `w,h` -> `w,` alias below exists because
    // info.json advertises derived heights, so it must answer only a height that
    // is the derivative's own (within a pixel of the image's aspect); any other
    // goes to the crop path. Flag off: the alias is unconditional, as before.
    const aliasKeepsAspect = async (path: string, knownInfo?: any): Promise<boolean> => {
      if (env.IIIF_LEVEL1 !== '1') return true;
      const m = path.match(/^\/full\/(\d+),(\d+)\//);
      if (!m) return false;
      try {
        const info = knownInfo ?? JSON.parse(await (await get('/info.json'))!.text());
        return Math.abs(Number(m[2]) - Math.round((info.height * Number(m[1])) / info.width)) <= 1;
      } catch {
        return false;
      }
    };

    // There used to be a `?force_proxy` switch here that skipped both caches
    // and R2 and went straight to the source library. Any visitor could use
    // it, on every tile, against libraries that rate-limit us. To see what a
    // source serves, read `sources/<mapId>` from R2 and ask it directly.
    let obj = await env.TILES.get(key);
    // The mirrored copy under the spelling dzsave used. See
    // `widthOnlySizeToExplicit`: without this, a width-only request misses R2
    // for every map in the bucket and either proxies to the origin or 404s.
    const explicit = widthOnlySizeToExplicit(rest);
    if (!obj && explicit) {
      obj = await get(explicit);
    }
    // The whole-image overview, which dzsave files under `full/`. Costs one
    // extra read of a small JSON, and only on a miss — but it is the request
    // the renderer makes before it can draw anything, so without it a map
    // with a complete tile pyramid still comes up blank.
    //
    // It looks up the *normalised* spelling, not the request: `full/` keys
    // carry an explicit `w,h` like every other derivative, so the overview
    // asked for width-only — `/0,0,2652,3753/166,/` — resolved to `full/166,`
    // and missed. The two rewrites have to compose, because the one request
    // that needs both is the first one the renderer makes.
    if (!obj && /^\/0,0,\d+,\d+\//.test(rest)) {
      const infoObj = await get('/info.json');
      if (infoObj) {
        try {
          const info = JSON.parse(await infoObj.text());
          const full = wholeRegionToFull(explicit ?? rest, info.width, info.height);
          if (full) {
            obj = await get(full);
            // …and `full/` has a second spelling of its own, see below.
            const widthOnly = obj ? null : explicitFullSizeToWidthOnly(full);
            if (widthOnly && (await aliasKeepsAspect(full, info))) obj = await get(widthOnly);
          }
        } catch {
          // A malformed info.json is the proxy path's problem, not ours.
        }
      }
    }
    // A `full/w,h` whose directory is really named `w,`. `info.json` now
    // advertises every `full/` derivative in the `w,h` syntax the spec asks
    // the `sizes` array to use, but three of the four directories a map
    // carries were written by `vips thumbnail` under a width-only name. This
    // is what keeps the advertisement honest: a client that requests a size
    // off the list gets the picture rather than the proxy.
    if (!obj) {
      const widthOnly = explicitFullSizeToWidthOnly(rest);
      if (widthOnly && (await aliasKeepsAspect(rest))) obj = await get(widthOnly);
    }
    // `full/max` — the one request level0 requires, and the one nothing ever
    // wrote a key for. It resolves to the widest derivative in the bucket,
    // which is the same one `maxWidth` in info.json declares.
    // With level 1 on, `max` means "as large as the limits allow" (4.2) and the
    // crop path below answers it, so the 800 px derivative must not pre-empt it.
    if (!obj && env.IIIF_LEVEL1 !== '1' && /^\/full\/max\//.test(rest)) {
      const dirs = await listFullSizeDirs(env, mapId, version);
      const widest = dirs?.[dirs.length - 1];
      const path = widest ? fullMaxToSize(rest, widest.name) : null;
      if (path) {
        obj = await get(path);
        // v2 clients ask for native.jpg; dzsave writes only default.jpg.
        if (!obj && path.endsWith('/native.jpg')) {
          obj = await get(path.replace(/\/native\.jpg$/, '/default.jpg'));
        }
      }
    }

    const serviceUrl = new URL(url.href);
    serviceUrl.search = '';
    const infoServiceUrl = serviceUrl.href.replace(/\/info\.json$/, '');

    const level1 = env.IIIF_LEVEL1 === '1';

    if (obj) {
      if (key.endsWith('info.json')) {
        let text = await obj.text();
        try {
          const info = JSON.parse(text);
          // All R2 info.jsons from dzsave are v3
          info['id'] = infoServiceUrl;
          info['@context'] = 'http://iiif.io/api/image/3/context.json';
          info['type'] = 'ImageService3';
          info['protocol'] = 'http://iiif.io/api/image';
          // level0, said out loud. This service renders nothing: it maps a IIIF
          // path onto an R2 key and serves only what `vips dzsave` wrote, so an
          // arbitrary region at an arbitrary scale, a `pct:` size, a rotation,
          // a `gray` quality and a `.png` format all 404. It claimed level2 for
          // a year, which was contained only because our own client
          // (`src/lib/core/iiif/level0.ts`) reconstructs dzsave's naming rules
          // and never reads this field.
          info['profile'] = level1 ? 'level1' : 'level0';
          // vips dzsave iiif3 omits tile height and the sizes array; OL's IIIFInfo
          // parser produces stretched/seamy output without them.
          if (Array.isArray(info.tiles)) {
            for (const t of info.tiles) {
              if (t && typeof t.width === 'number' && t.height == null) t.height = t.width;
            }
          }
          // `sizes`, read out of the bucket rather than invented. The old array
          // was synthesised from `scaleFactors` and every entry of it 404d —
          // `scaleFactors` describes the *tile* pyramid, and nothing writes a
          // whole-image derivative at each of those factors.
          const dirs = await listFullSizeDirs(env, mapId, version);
          const sizes = (dirs ?? [])
            .map((d) => fullSizeOf(d, info.width, info.height))
            .filter((size): size is { width: number; height: number } => size !== null);
          if (sizes.length) {
            const listed = sizesNotMistakenForLevels(
              sizes,
              info.width,
              info.tiles?.[0]?.scaleFactors ?? []
            );
            if (listed.length) info.sizes = listed;
            else delete info.sizes;
            // `maxWidth` is what makes `full/max` well defined for a service
            // that holds no full-resolution derivative — 3.0 lets a service cap
            // what `max` means. It is declared only when it is at least as wide
            // as a tile, because clients read it as a cap on *every* request,
            // not just on `full/`: @allmaps/iiif-parser throws outright when a
            // requested width exceeds it, so a map whose only `full/`
            // derivative is narrower than 256 would stop rendering altogether.
            const widest = sizes[sizes.length - 1].width;
            const tileWidth = Array.isArray(info.tiles)
              ? Math.max(
                  0,
                  ...info.tiles.map((t: any) => (typeof t?.width === 'number' ? t.width : 0))
                )
              : 0;
            if (!level1 && widest >= tileWidth) info.maxWidth = widest;
          } else if (
            dirs === null &&
            !Array.isArray(info.sizes) &&
            typeof info.width === 'number' &&
            typeof info.height === 'number' &&
            info.tiles?.[0]?.scaleFactors
          ) {
            // The list failed. Degrade to what this did before rather than
            // failing a request that is head-of-line for every map view.
            const factors: number[] = info.tiles[0].scaleFactors;
            info.sizes = factors.map((f: number) => ({
              width: Math.ceil(info.width / f),
              height: Math.ceil(info.height / f),
            }));
          }
          if (level1) {
            // Said out loud, as the spec asks (5.2): what the crop path will
            // not produce. `max` is clamped to these.
            const lim = limitsOf(env);
            info.maxWidth = lim.maxWidth;
            info.maxHeight = lim.maxHeight;
            info.maxArea = lim.maxArea;
          }
          text = JSON.stringify(info);
        } catch (e) {
          text = text.replace(/"id"\s*:\s*"[^"]*"/, `"id": "${infoServiceUrl}"`);
        }
        // jsonldMediaType (level 1): ld+json with the context profile when the
        // client asks for it, plain json otherwise. Flag-off: always plain.
        const ld = level1 && /application\/ld\+json/.test(request.headers.get('Accept') ?? '');
        return new Response(text, {
          headers: {
            'Content-Type': ld
              ? 'application/ld+json;profile="http://iiif.io/api/image/3/context.json"'
              : 'application/json',
            ...(level1 ? { Vary: 'Accept' } : {}),
            // max-age for the browser, s-maxage for the colo. The old
            // max-age=0 meant the edge would not hold this at all.
            'Cache-Control': 'public, max-age=60, s-maxage=3600',
            ...CORS_HEADERS,
          },
        });
      }
      return new Response(obj.body, {
        headers: {
          'Content-Type': 'image/jpeg',
          'Cache-Control': 'public, max-age=31536000, immutable',
          ...CORS_HEADERS,
        },
      });
    }

    // ── Level 1: stitch the answer from the tile pyramid ──────────────────
    // Reached only for what level 0 could not answer. Maps with no pyramid in
    // R2 (info.json absent or not dzsave's) fall through to the proxy, as before.
    if (level1 && !rest.endsWith('.json')) {
      const crop = await this.serveCrop(env, mapId, version, rest);
      if (crop) return crop;
    }

    // ── R2 miss: proxy to original IIIF source ────────────────────────────
    const sourceObj = await env.TILES.get(`sources/${mapId}`);
    if (!sourceObj) {
      return new Response(JSON.stringify({ error: 'Source not found', mapId }), {
        status: 404,
        headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
      });
    }

    const sourceBase = (await sourceObj.text()).trim().replace(/\/+$/, '');
    const cleanRest = rest.replace(/^\/+/, '');
    const originalUrl = `${sourceBase}/${cleanRest}`;

    let proxyRes: Response;
    try {
      proxyRes = await fetch(originalUrl, { headers: { Accept: 'image/jpeg,image/png,*/*' } });
    } catch (e: any) {
      return new Response(JSON.stringify({ error: 'Proxy fetch failed', message: e?.message }), {
        status: 502,
        headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
      });
    }

    const contentType = proxyRes.headers.get('Content-Type') ?? 'image/jpeg';
    const mediaType = contentType.split(';', 1)[0].trim().toLowerCase();
    const jsonResource = rest.endsWith('.json');
    if (
      jsonResource
        ? mediaType !== 'application/json' && !mediaType.endsWith('+json')
        : !['image/jpeg', 'image/png', 'image/webp', 'image/avif'].includes(mediaType)
    ) {
      await proxyRes.body?.cancel();
      return new Response('Unsupported upstream content', { status: 502, headers: CORS_HEADERS });
    }

    // ── Metadata Splicing (info.json / manifest.json) ────────────────────────
    if (contentType.includes('json') || rest.endsWith('.json') || rest.endsWith('info.json')) {
      let text = await proxyRes.text();

      if (rest.endsWith('info.json')) {
        try {
          const info = JSON.parse(text);
          const isV3 = text.includes('ImageService3') || !info['@context'];
          if (isV3) {
            info['id'] = infoServiceUrl;
            info['@context'] = 'http://iiif.io/api/image/3/context.json';
            info['type'] = 'ImageService3';
            info['protocol'] = 'http://iiif.io/api/image';
            // Pass on what the source says it can do. This used to overwrite
            // it with `level2` + `mirroring` for every source, which claimed
            // features the source may not have. A source that says nothing
            // gets level0, the one level every IIIF image service meets.
            if (typeof info['profile'] !== 'string') info['profile'] = 'level0';
          } else {
            // Proxied v2 source (e.g. Gallica) — preserve version, just rewrite @id
            info['@id'] = infoServiceUrl;
          }
          text = JSON.stringify(info);
        } catch (e) {
          text = text.replaceAll(sourceBase, infoServiceUrl);
        }
      } else {
        text = text.replaceAll(sourceBase, infoServiceUrl);
      }

      return new Response(text, {
        // An hour in the browser and at the colo. Upstream here is Gallica or
        // archive.org, both of which rate-limit, so a shared cache in front of
        // them is worth more than a private one.
        headers: {
          'Content-Type': 'application/json',
          'Cache-Control': 'public, max-age=3600, s-maxage=3600',
          ...CORS_HEADERS,
        },
      });
    }

    // ── Non-OK tile response: try reciprocal quality suffix before giving up ──
    // default.jpg (IIIF v3) ↔ native.jpg (IIIF v2 / Gallica)
    if (!proxyRes.ok) {
      let altUrl: string | null = null;
      if (rest.endsWith('/default.jpg')) {
        altUrl = originalUrl.replace(/\/default\.jpg$/, '/native.jpg');
      } else if (rest.endsWith('/native.jpg')) {
        altUrl = originalUrl.replace(/\/native\.jpg$/, '/default.jpg');
      }
      if (altUrl) {
        try {
          const altRes = await fetch(altUrl, { headers: { Accept: 'image/jpeg,image/png,*/*' } });
          if (altRes.ok) {
            return new Response(altRes.body, {
              headers: {
                'Content-Type': 'image/jpeg',
                'Cache-Control': 'public, max-age=86400',
                ...CORS_HEADERS,
              },
            });
          }
        } catch {}
      }
      return new Response(
        JSON.stringify({ error: `Source returned ${proxyRes.status}`, url: originalUrl }),
        {
          status: proxyRes.status === 429 ? 429 : 404,
          headers: { 'Content-Type': 'application/json', ...CORS_HEADERS },
        }
      );
    }

    return new Response(proxyRes.body, {
      headers: {
        'Content-Type': contentType,
        'Cache-Control': 'public, max-age=86400',
        ...CORS_HEADERS,
      },
    });
  },
};
