#!/usr/bin/env node
// Backfill `maps.extra_metadata.outline` (the sheet's corners on the ground) from the stored
// annotation, for sheets placed before `georef_write.mjs` wrote it. Reads Storage directly, no Worker.
//
//   node --env-file=.env scripts/oneoff/backfill_map_outline.mjs --series <series_key> [--apply]
//
// Without --apply it writes nothing and says what it would write. A row whose stored `bbox` does not
// match the annotation's own extent is skipped: that annotation is not what the row shows.

import { serviceClient } from '../lib/db.mjs';
import { sheetExtent } from '../lib/sheet_extent.mjs';

const args = process.argv.slice(2);
const series = args[args.indexOf('--series') + 1];
const apply = args.includes('--apply');
if (!args.includes('--series') || !series) {
  console.error('usage: backfill_map_outline.mjs --series <series_key> [--apply]');
  process.exit(2);
}

const db = serviceClient();
const { data: rows, error } = await db
  .from('maps')
  .select('id, name, bbox, extra_metadata')
  .eq('series_key', series)
  .eq('is_georeferenced', true)
  .neq('status', 'archived')
  .order('id')
  .limit(1000);
if (error) throw error;
if (rows.length === 1000) throw new Error('more than 999 rows: page this before running it');

const count = { ready: 0, stored: 0, no_annotation: 0, no_outline: 0, bbox_differs: 0 };
for (const row of rows) {
  const got = await db.storage.from('annotations').download(`${row.id}.json`);
  if (got.error) {
    count.no_annotation++;
    continue;
  }
  const extent = sheetExtent(JSON.parse(await got.data.text()));
  if (!extent?.outline) {
    count.no_outline++;
    continue;
  }
  if (!row.bbox || extent.bbox.some((v, i) => Math.abs(v - row.bbox[i]) > 1e-4)) {
    count.bbox_differs++;
    console.log(`  bbox differs, skipped: ${row.name}`);
    continue;
  }
  count.ready++;
  if (!apply) continue;
  const { error: e } = await db
    .from('maps')
    .update({ extra_metadata: { ...(row.extra_metadata ?? {}), outline: extent.outline } })
    .eq('id', row.id);
  if (e) throw new Error(`${row.id}: ${e.message}`);
  count.stored++;
}
console.log({ series, rows: rows.length, ...count, wrote: apply });
