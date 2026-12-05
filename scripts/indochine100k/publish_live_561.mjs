// Read what is live for the 348 sheets (rows, version history, live annotation). Reads only.
// Run from the main checkout root:
//   node --env-file=.env --import <wt>/scripts/indochine100k/guard_readonly_561.mjs <wt>/scripts/indochine100k/publish_live_561.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { join } from 'node:path';

const { serviceClient } = await import(pathToFileURL(join(process.cwd(), 'scripts/lib/db.mjs')));
const W = fileURLToPath(new URL('../../work/indochine-100k/', import.meta.url));
const ids = JSON.parse(readFileSync(W + 'grid-trial-561.json')).sheets.map((s) => s.sheet);
const db = serviceClient();
const out = Object.fromEntries(ids.map((id) => [id, { row: null, versions: [], annotation: null }]));
for (let i = 0; i < ids.length; i += 50) {
  const part = ids.slice(i, i + 50);
  const m = await db.from('maps').select('id,name,slug,status,is_georeferenced,iiif_image,annotation_url,bbox,updated_at').in('id', part);
  if (m.error) throw m.error;
  for (const r of m.data) out[r.id].row = r;
  const v = await db.from('georef_versions').select('map_id,stamp,origin,method,method_ref').in('map_id', part).order('stamp').limit(1000);
  if (v.error) throw v.error;
  if (v.data.length === 1000) throw new Error('version list truncated');
  for (const r of v.data) out[r.map_id].versions.push(r);
}
const bucket = db.storage.from('annotations');
const todo = ids.filter((id) => out[id].row?.annotation_url);
for (let i = 0; i < todo.length; i += 8)
  await Promise.all(
    todo.slice(i, i + 8).map(async (id) => {
      const { data, error } = await bucket.download(`${id}.json`);
      out[id].annotation = error ? { error: error.message } : JSON.parse(await data.text());
    })
  );
writeFileSync(W + 'publish-561-live.json', JSON.stringify({ read_at: new Date().toISOString(), sheets: out }));
const rows = Object.values(out);
const count = (f) => rows.filter(f).length;
console.log({ sheets: ids.length, rows: count((r) => r.row), public: count((r) => r.row?.status === 'public'), draft: count((r) => r.row?.status === 'draft'),
  with_annotation: todo.length, annotation_errors: count((r) => r.annotation?.error) });
