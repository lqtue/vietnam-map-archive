import { test, expect } from '@playwright/test';
import { missingSavedIds, savedMapRows } from '../src/lib/features/explore/savedMaps';
import { fetchFavorites } from '../src/lib/data/supabase/favorites';
import { fetchMapsByIds } from '../src/lib/data/maps/service';
import type { MapListItem } from '../src/lib/data/maps/types';
import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../src/lib/data/supabase/types';

const row = (id: string, year: number | null, name = id) =>
  ({ id, name, year }) as unknown as MapListItem;

test('saved rows: oldest first, no year last, page rows win over fetched copies', () => {
  const page = [row('a', 1959), row('b', null), row('c', 1882), row('not-saved', 1900)];
  const fetched = [row('a', 1111), row('d', 1923)];
  const rows = savedMapRows(['a', 'b', 'c', 'd', 'gone'], page, fetched);
  expect(rows.map((m) => m.id)).toEqual(['c', 'd', 'a', 'b']);
  expect(rows.find((m) => m.id === 'a')?.year).toBe(1959);
});

test('saved rows: nothing saved is an empty list', () => {
  expect(savedMapRows([], [row('a', 1900)])).toEqual([]);
});

test('only the saved ids no pool holds are fetched', () => {
  expect(missingSavedIds(['a', 'b', 'c', 'c'], [row('a', 1900)], [row('b', 1901)])).toEqual(['c']);
});

// A client whose every query answers with an error, as a dropped connection or a policy refusal does.
const failing = {
  from: () => {
    const q: Record<string, unknown> = {};
    const chain = () => q;
    for (const m of ['select', 'eq', 'in', 'neq']) q[m] = chain;
    q.then = (resolve: (v: unknown) => void) =>
      resolve({ data: null, error: { code: '500', message: 'down' } });
    return q;
  },
} as unknown as SupabaseClient<Database>;

test('a failed favorites read throws instead of passing for "nothing saved"', async () => {
  await expect(fetchFavorites(failing, 'u1')).rejects.toThrow(/fetchFavorites/);
});

test('a failed read of the maps by id throws too', async () => {
  await expect(fetchMapsByIds(failing, ['a'])).rejects.toThrow(/fetchMapsByIds/);
});
