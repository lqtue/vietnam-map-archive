#!/usr/bin/env node
// Add the provinces of Laos, Cambodia and southern China a sheet covers to `maps.regions` and
// `regions_2025`, as "<province>, <country>" after its Vietnamese provinces (scripts/lib/abroadProvinces.mjs).
//
//   node --env-file=.env scripts/oneoff/backfill_abroad_provinces.mjs                 # dry run: report only
//   node --env-file=.env scripts/oneoff/backfill_abroad_provinces.mjs --apply --undo-file <path>
//   node --env-file=.env scripts/oneoff/backfill_abroad_provinces.mjs --undo <path>   # restore the lists
//
// Re-runnable: earlier foreign entries are dropped and recomputed; Vietnamese entries and `region` are
// never touched. Only rows with a bbox change.
import fs from 'node:fs';
import { createClient } from '@supabase/supabase-js';
import { ABROAD, abroadProvinces, makeAbroadLocators } from '../lib/abroadProvinces.mjs';

const args = process.argv.slice(2);
const flag = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : null;
};
const db = createClient(process.env.PUBLIC_SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY, {
  auth: { persistSession: false },
});

if (flag('--undo')) {
  const saved = JSON.parse(fs.readFileSync(flag('--undo'), 'utf8'));
  for (const r of saved) {
    const { error } = await db
      .from('maps')
      .update({ regions: r.regions, regions_2025: r.regions_2025 })
      .eq('id', r.id);
    if (error) throw error;
  }
  console.log(`restored ${saved.length} rows`);
  process.exit(0);
}

const get = async (u) => {
  const res = await fetch(u);
  if (!res.ok) throw new Error(`${u}: ${res.status}`);
  return res.json();
};
const locators = await makeAbroadLocators(get);
const foreign = new RegExp(`, (${Object.values(ABROAD).join('|')})$`);
const home = (list) => (list ?? []).filter((v) => !foreign.test(v));

const rows = [];
for (let from = 0; ; from += 1000) {
  const { data, error } = await db
    .from('maps')
    .select('id,name,status,bbox,regions,regions_2025')
    .not('bbox', 'is', null)
    .order('id')
    .range(from, from + 999);
  if (error) throw error;
  rows.push(...data);
  if (data.length < 1000) break;
}

const changes = [];
const byCountry = {};
for (const r of rows) {
  const abroad = abroadProvinces(r.bbox, locators);
  const regions = [...home(r.regions), ...abroad];
  const regions_2025 = [...home(r.regions_2025), ...abroad];
  const same = (a, b) => JSON.stringify(a ?? []) === JSON.stringify(b);
  if (same(r.regions, regions) && same(r.regions_2025, regions_2025)) continue;
  changes.push({ r, regions, regions_2025 });
  for (const c of new Set(abroad.map((a) => a.split(', ').pop())))
    byCountry[c] = (byCountry[c] ?? 0) + 1;
}
const pub = changes.filter((c) => c.r.status === 'public' || c.r.status === 'featured').length;
console.log(`${rows.length} maps with a bbox; ${changes.length} would change (${pub} public)`);
console.log('maps per country:', byCountry);
const longest = [...changes].sort((a, b) => b.regions.length - a.regions.length).slice(0, 4);
for (const c of longest) console.log('  longest:', c.r.name, c.regions.length);
for (const c of changes.slice(0, 5)) console.log(' ', c.r.name, '→', c.regions.join(' · '));

if (!args.includes('--apply')) process.exit(0);
const undoFile = flag('--undo-file');
if (!undoFile) throw new Error('--apply needs --undo-file <path>');
fs.writeFileSync(
  undoFile,
  JSON.stringify(
    changes.map(({ r }) => ({ id: r.id, regions: r.regions, regions_2025: r.regions_2025 }))
  )
);
let n = 0;
for (const { r, regions, regions_2025 } of changes) {
  const { error } = await db.from('maps').update({ regions, regions_2025 }).eq('id', r.id);
  if (error) throw error;
  n += 1;
}
console.log(`wrote ${n}; undo list ${undoFile}`);
