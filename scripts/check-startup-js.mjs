// Fails the build when the JavaScript a page needs before it can start grows past its budget.
//
// Why: PR #151 and the work after it took /explore's first load from 529 kB to about 404 kB
// (gzipped, 1 kB = 1024 bytes) by fetching code on use. Nothing kept it there: one static `import` of a big panel
// puts it back in front of the first map tile, and no test notices. This sums, per page, the
// chunks the browser must fetch before the page can draw, and compares the sum with a budget.
//
// What it counts, per route: the two SvelteKit entry files, the route's layout and page nodes
// (and the root layout and error node, which the client always loads), plus every chunk those
// import *statically* — walked through the Vite manifest. Dynamic `import()` is not counted:
// that is the point of making code load on use. `alsoLoaded` names the few dynamic imports a
// page awaits at start-up anyway (the warped-map layer for /explore), so the number is what a
// phone downloads before the first old-map tile, not a flattering subset of it.
//
// Size is gzip (zlib, default level) of each emitted file, the same unit as the speed plan. CSS
// is not counted.
//
// To raise a budget on purpose: change its number below, in the same PR as the code that needs
// it, and say why in the PR text. The failure message lists the largest chunks so the cause is
// visible. `docs/guides/testing.md` §Start-up JavaScript budget.
import { readFileSync, existsSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join } from 'node:path';

const KB = 1024;

/**
 * `route` is the SvelteKit route id, as in `.svelte-kit/generated/client-optimized/app.js`.
 * `budgetKb` is gzipped kilobytes (1 kB = 1024 bytes). Measured 2026-12-14 on `explore-js-budget`:
 * explore 403.7 (was 528.7 before), home 121.8 (was 133.3). Budgets are the measure plus about 10%.
 */
const PAGES = [
  {
    name: 'explore',
    route: '/(app)/explore',
    budgetKb: 445,
    // Awaited before the first sheet can draw (`createWarpedLayer` in map/shell/warpedOverlay.ts).
    alsoLoaded: ['node_modules/@allmaps/openlayers/dist/index.js'],
  },
  { name: 'home', route: '/(editorial)', budgetKb: 135, alsoLoaded: [] },
];

const clientDir = '.svelte-kit/output/client';
const manifestPath = join(clientDir, '.vite/manifest.json');
const appPath = '.svelte-kit/generated/client-optimized/app.js';
for (const p of [manifestPath, appPath]) {
  if (!existsSync(p)) {
    console.error(`check-startup-js: ${p} missing — did vite build run?`);
    process.exit(1);
  }
}

const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
const entries = Object.entries(manifest);
const byFile = new Map(entries.map(([key, chunk]) => [chunk.file, [key, chunk]]));

/** Route id -> node numbers (layouts then page), from SvelteKit's generated client manifest. */
function nodesForRoute(route) {
  const src = readFileSync(appPath, 'utf8');
  const escaped = route.replace(/[()[\]/.*+?^$|\\{}]/g, '\\$&');
  const m = new RegExp(`"${escaped}":\\s*\\[~?(\\d+),\\s*\\[([\\d,\\s]*)\\]`).exec(src);
  if (!m) throw new Error(`route ${route} not found in ${appPath}`);
  const layouts = m[2].split(',').filter((s) => s.trim());
  // Node 0 is the root layout and node 1 the error page; the client fetches both on every load.
  return [0, 1, ...layouts.map(Number), Number(m[1])];
}

function keyOf(predicate, what) {
  const hit = entries.find(([key, chunk]) => predicate(key, chunk));
  if (!hit) throw new Error(`${what} not found in the Vite manifest`);
  return hit[0];
}

/** Every chunk `roots` pull in statically, each with the chunk that first imported it. */
function closure(roots) {
  const seen = new Map();
  const visit = (key, via) => {
    if (seen.has(key)) return;
    seen.set(key, via);
    for (const dep of manifest[key].imports ?? []) visit(dep, key);
  };
  for (const root of roots) visit(root, '(entry)');
  return seen;
}

const gzipKb = new Map();
function sizeOf(key) {
  if (!gzipKb.has(key)) {
    const bytes = gzipSync(readFileSync(join(clientDir, manifest[key].file))).length;
    gzipKb.set(key, bytes / KB);
  }
  return gzipKb.get(key);
}

const label = (key) => {
  const chunk = manifest[key];
  const name = chunk.src ?? chunk.name ?? key;
  return `${chunk.file.replace('_app/immutable/', '')}  (${name.replace(/^(\.\.\/)+/, '')})`;
};

const roots = (page) => [
  keyOf((_, c) => c.file.startsWith('_app/immutable/entry/start.'), 'start entry'),
  keyOf((_, c) => c.file.startsWith('_app/immutable/entry/app.'), 'app entry'),
  ...nodesForRoute(page.route).map((n) =>
    keyOf((key) => key.endsWith(`client-optimized/nodes/${n}.js`), `node ${n}`)
  ),
  ...page.alsoLoaded.map((fragment) => keyOf((key) => key.includes(fragment), fragment)),
];

let failed = false;
for (const page of PAGES) {
  const chunks = closure(roots(page));
  const sized = [...chunks].map(([key, via]) => ({ key, via, kb: sizeOf(key) }));
  const total = sized.reduce((sum, c) => sum + c.kb, 0);
  const over = total > page.budgetKb;
  console.log(
    `check-startup-js: ${page.name} ${total.toFixed(1)} kB gzip in ${sized.length} files` +
      ` (budget ${page.budgetKb} kB)${over ? '  OVER BUDGET' : ''}`
  );
  if (over) {
    failed = true;
    console.error(`  Largest chunks on the way to first draw of ${page.name}:`);
    for (const c of sized.sort((a, b) => b.kb - a.kb).slice(0, 12)) {
      console.error(
        `  ${c.kb.toFixed(1).padStart(7)} kB  ${label(c.key)}  <- ${
          c.via === '(entry)' ? c.via : label(c.via).split('  ')[0]
        }`
      );
    }
    console.error(
      `  Load the new code on use (dynamic import) or, if it truly belongs at start-up, raise` +
        ` budgetKb in scripts/check-startup-js.mjs and say why in the PR.`
    );
  }
}
if (failed) process.exit(1);
