#!/usr/bin/env node
/**
 * search-eval.mjs — score the site's searches against the fixed test set
 * (tests/fixtures/search-golden.json). Read-only: GET requests to public endpoints.
 *
 *   node scripts/search-eval.mjs https://maparchive.vn out.json
 *   node scripts/search-eval.mjs http://localhost:5173 out.json
 *
 * Three map searches are scored, because the site has three:
 *   palette  — /api/search (the ⌘K box and other server callers)
 *   catalog  — src/lib/features/shared/localSearch.ts, run here over the same rows the /catalog
 *              page loads (bundled with esbuild, so this checkout's code is what is scored)
 *   explore  — /api/explore/maps (georeferenced maps only, so its standard is too)
 * and the map-text search, /api/search?include=labels.
 */
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { pathToFileURL } from 'node:url';
import { build } from 'esbuild';

const base = (process.argv[2] ?? 'http://localhost:5173').replace(/\/$/, '');
const out = process.argv[3];
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const golden = JSON.parse(
  fs.readFileSync(path.join(root, 'tests/fixtures/search-golden.json'), 'utf8')
);
const UA = { 'User-Agent': 'curl/8.7.1' };

const fold = (s) =>
  String(s ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase();
const compact = (s) => fold(s).replace(/[^\p{L}\p{N}]+/gu, '');
const words = (s) =>
  fold(s)
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean);

async function get(p) {
  for (let i = 0; i < 3; i++) {
    const r = await fetch(base + p, { headers: UA });
    if (r.ok) return r.json();
    await new Promise((res) => setTimeout(res, 1500));
  }
  throw new Error(`GET ${p} failed`);
}

// ── the catalogue and the standard ─────────────────────────────────────────
const catalog = (await get('/api/search?include=maps&limit=5000')).maps;
const FIELDS = [
  'name',
  'original_title',
  'short_name',
  'location',
  'region',
  'regions',
  'regions_2025',
];
const text = (m) =>
  FIELDS.map((f) => (Array.isArray(m[f]) ? m[f].join(' ') : (m[f] ?? ''))).join(' | ');
function expected(group) {
  return new Set(
    catalog
      .filter((m) =>
        group.word
          ? group.match.some((w) => words(text(m)).includes(w))
          : group.match.some((w) => compact(text(m)).includes(w))
      )
      .map((m) => m.id)
  );
}

// ── this checkout's in-browser catalogue search ────────────────────────────
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'search-eval-'));
await build({
  entryPoints: [path.join(root, 'src/lib/features/shared/localSearch.ts')],
  bundle: true,
  format: 'esm',
  platform: 'node',
  outfile: path.join(tmp, 'localSearch.mjs'),
  alias: { $lib: path.join(root, 'src/lib') },
  logLevel: 'silent',
});
const { matchesQuery } = await import(pathToFileURL(path.join(tmp, 'localSearch.mjs')).href);

// ── the three searches ─────────────────────────────────────────────────────
const searchers = {
  palette: async (q) =>
    new Set(
      (await get(`/api/search?include=maps&limit=5000&q=${encodeURIComponent(q)}`)).maps.map(
        (m) => m.id
      )
    ),
  catalog: async (q) => new Set(catalog.filter((m) => matchesQuery(m, q)).map((m) => m.id)),
  explore: async (q) => {
    const ids = new Set();
    let cursor = null;
    for (let page = 0; page < 40; page++) {
      const c = cursor ? `&cursor=${encodeURIComponent(cursor)}` : '';
      const d = await get(`/api/explore/maps?limit=100&q=${encodeURIComponent(q)}${c}`);
      for (const m of d.maps) ids.add(m.id);
      if (!d.nextCursor) break;
      cursor = d.nextCursor;
    }
    return ids;
  },
};
const georef = new Set(catalog.filter((m) => m.georef_done).map((m) => m.id));

const results = { base, at: new Date().toISOString(), maps: {}, labels: [] };
const summary = {};
for (const [name, search] of Object.entries(searchers)) {
  let found = 0,
    wanted = 0,
    extra = 0,
    zero = 0,
    nQ = 0,
    groupFull = 0;
  for (const g of golden.maps) {
    let want = expected(g);
    if (name === 'explore') want = new Set([...want].filter((id) => georef.has(id)));
    if (!want.size) continue;
    let groupOk = true;
    for (const q of g.queries) {
      const got = await search(q);
      const hit = [...want].filter((id) => got.has(id)).length;
      found += hit;
      wanted += want.size;
      extra += [...got].filter((id) => !want.has(id)).length;
      nQ++;
      if (!hit) zero++;
      if (hit < want.size) groupOk = false;
      (results.maps[g.id] ??= {})[`${name}:${q}`] = { want: want.size, hit, got: got.size };
    }
    if (groupOk) groupFull++;
  }
  summary[name] = {
    queries: nQ,
    recall: +(found / wanted).toFixed(3),
    queries_finding_none: zero,
    groups_complete_every_spelling: `${groupFull}/${golden.maps.length}`,
    hits_outside_standard: extra,
  };
}

// ── map text ───────────────────────────────────────────────────────────────
let rows = 0,
  onTarget = 0,
  emptyWords = 0;
for (const w of golden.labels) {
  const d = await get(`/api/search?include=labels&q=${encodeURIComponent(w)}`);
  const L = d.labels ?? [];
  const ok = L.filter((l) => compact(l.text).includes(compact(w))).length;
  rows += L.length;
  onTarget += ok;
  if (!ok) emptyWords++;
  results.labels.push({
    q: w,
    rows: L.length,
    on_target: ok,
    near: L.filter((l) => l.near).length,
    sample: L.slice(0, 6).map((l) => l.text),
  });
}
summary.labels = {
  words: golden.labels.length,
  rows,
  rows_on_target: onTarget,
  precision: +(onTarget / rows).toFixed(3),
  words_with_no_on_target_row: emptyWords,
};
results.summary = summary;
console.log(JSON.stringify(summary, null, 2));
if (out) fs.writeFileSync(out, JSON.stringify(results, null, 2));
