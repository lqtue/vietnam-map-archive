// Fails the build if a prerendered page would still run the Worker.
//
// Cloudflare Pages takes at most 100 rules in `_routes.json`, and the adapter
// drops the excess exclude rules with a warning, which leaves those pages
// served through the Worker with nothing failing. Every file under
// .svelte-kit/output/prerendered must be covered by an exclude rule (exact, or
// a trailing `*`), and the rules must fit.
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const out = '.svelte-kit/output/prerendered';
const routesFile = '.svelte-kit/cloudflare/_routes.json';
if (!existsSync(routesFile)) {
  console.error(`check-routes: ${routesFile} missing — did the build run?`);
  process.exit(1);
}
const { include, exclude } = JSON.parse(readFileSync(routesFile, 'utf8'));

function walk(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((e) =>
    e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)]
  );
}

const paths = [];
for (const f of walk(join(out, 'pages'))) {
  const p = '/' + f.slice(join(out, 'pages').length + 1).replace(/\.html$/, '');
  paths.push(p === '/index' ? '/' : p);
}
for (const f of walk(join(out, 'dependencies'))) {
  paths.push('/' + f.slice(join(out, 'dependencies').length + 1));
}

const covered = (path) =>
  exclude.some((r) => (r.endsWith('*') ? path.startsWith(r.slice(0, -1)) : r === path));
const uncovered = paths.filter((p) => !covered(p));
const rules = include.length + exclude.length;

if (uncovered.length || rules > 100) {
  console.error(
    `check-routes: ${rules} rules (limit 100); built pages that would still run the Worker:\n  ` +
      uncovered.join('\n  ')
  );
  process.exit(1);
}
console.log(`check-routes: ${paths.length} built files skip the Worker, ${rules}/100 rules`);
