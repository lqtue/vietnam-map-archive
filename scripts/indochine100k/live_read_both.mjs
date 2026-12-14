// Read what is live for both 1:100k editions (rows and live annotation files from storage). Reads only.
// Run from the main checkout root:
//   node --env-file=.env --import <wt>/scripts/indochine100k/guard_readonly_561.mjs <wt>/scripts/indochine100k/live_read_both.mjs
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { join } from 'node:path';

const { serviceClient } = await import(pathToFileURL(join(process.cwd(), 'scripts/lib/db.mjs')));
const W = fileURLToPath(new URL('../../work/indochine-100k/live-compare/', import.meta.url));
mkdirSync(W, { recursive: true });
writeFileSync(W + '.gitignore', '*\n!.gitignore\n');
const db = serviceClient();
const out = {};
for (const [ed, key] of [['1st', 'indochine-1-100-000-1st-edition-sgi-1900-1947'], ['2nd', 'indochine-1-100-000-2nd-edition-sgi-1947-1959']]) {
  const { data, error } = await db.from('maps').select('id,name,status,is_georeferenced,annotation_url,updated_at')
    .eq('series_key', key).neq('status', 'archived').order('id').limit(1000);
  if (error) throw error;
  if (data.length === 1000) throw new Error('truncated');
  const ann = {}, missing = [], ids = data.filter((r) => r.annotation_url).map((r) => r.id);
  for (let i = 0; i < ids.length; i += 8)
    await Promise.all(ids.slice(i, i + 8).map(async (id) => {
      const { data: blob, error: e } = await db.storage.from('annotations').download(`${id}.json`);
      if (e) missing.push(id); else ann[id] = JSON.parse(await blob.text());
    }));
  out[ed] = { rows: data, ann, missing };
  console.log(ed, { rows: data.length, with_address: ids.length, annotations: Object.keys(ann).length, missing: missing.length });
}
writeFileSync(W + 'live.json', JSON.stringify({ read_at: new Date().toISOString(), ...out }));
