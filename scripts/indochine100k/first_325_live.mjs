// Read both 1:100k editions' live rows and the 1st edition's live annotations. Reads only.
// Run from the main checkout root:
//   node --env-file=.env --import <wt>/scripts/indochine100k/guard_readonly_561.mjs <wt>/scripts/indochine100k/first_325_live.mjs
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { join } from 'node:path';

const { serviceClient } = await import(pathToFileURL(join(process.cwd(), 'scripts/lib/db.mjs')));
const W = fileURLToPath(new URL('../../work/indochine-100k/first-325/', import.meta.url));
mkdirSync(W, { recursive: true });
const db = serviceClient();
const read = async (key) => {
  const { data, error } = await db
    .from('maps')
    .select('id,name,sheet_number,sheet_half,year,status,is_georeferenced,bbox,iiif_image,annotation_url')
    .eq('series_key', key).neq('status', 'archived').order('id').limit(1000);
  if (error) throw error;
  if (data.length === 1000) throw new Error('truncated');
  return data;
};
const first = await read('indochine-1-100-000-1st-edition-sgi-1900-1947');
const second = await read('indochine-1-100-000-2nd-edition-sgi-1947-1959');
const ann = {};
const ids = first.filter((r) => r.annotation_url).map((r) => r.id);
for (let i = 0; i < ids.length; i += 8)
  await Promise.all(ids.slice(i, i + 8).map(async (id) => {
    const { data, error } = await db.storage.from('annotations').download(`${id}.json`);
    if (error) throw new Error(`${id}: ${error.message}`);
    ann[id] = JSON.parse(await data.text());
  }));
writeFileSync(W + (process.env.LIVE_OUT || 'live-now.json'), JSON.stringify({ read_at: new Date().toISOString(), first, second: second.filter((r) => r.status === 'public'), ann }));
console.log({ first: first.length, second: second.length, annotations: ids.length });
