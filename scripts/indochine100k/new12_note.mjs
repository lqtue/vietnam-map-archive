// Appends one warning to the whole Vientiane sheet's description (Tuệ's yes, 5 December 2026). Never replaces text.
// Run from the main checkout root:  node --env-file=.env [--import <guard>] <this> [--apply]
const root = process.env.VMA_ROOT ?? process.cwd();
const { serviceClient } = await import(root + '/scripts/lib/db.mjs');
const ID = 'a2aef484';
const NOTE =
  'Note: a provisional sheet put together from several sources. It sits on its printed grid, but its drawing is uneven: ' +
  'compared with the Vientiane–Ban Keun (West) sheet, rivers are about 0.1 to 0.6 km apart, in places more.';
const db = serviceClient();
const { readFileSync } = await import('node:fs');
const full = JSON.parse(readFileSync('/Users/airm1/Work/Projects/vma-snapshots/261205-561-new12-before.json')).maps.find((m) => m.id.startsWith(ID));
const { data: row, error } = await db.from('maps').select('id, status, description').eq('id', full.id).single();
if (error) throw error;
if (row.description?.includes('drawing is uneven')) { console.log('note already there'); process.exit(0); }
if (row.description !== full.description) throw new Error('description changed since the backup; not touching it');
const next = `${row.description} ${NOTE}`;
console.log(row.status, '| new description:\n' + next);
if (process.argv.includes('--apply')) {
  const { error: e } = await db.from('maps').update({ description: next }).eq('id', row.id).eq('status', 'draft');
  if (e) throw e;
  const { data: back } = await db.from('maps').select('description').eq('id', row.id).single();
  console.log(back.description === next ? 'written and read back' : 'READ BACK DIFFERS');
}
