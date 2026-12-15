/**
 * labelMatch.ts — which names read off the maps answer a query, and in what order.
 *
 * `search_labels` (mig 112) matches by trigram word similarity ≥ 0.5. That forgives a misread
 * letter ("Bonard" finds "Boulevard Bonnard"), but on its own it also returned names that only
 * look alike: "Mac Mahon" brought "Đường Mạc Thiên Tích", and "Hàng Đậu", which no read map
 * prints, brought 22 rows. Scored Dec 2026 (`scripts/search-eval.mjs`): 31% of rows contained the
 * word searched. So the rows are sorted here:
 *
 *   - **exact** — the query's words, in order, are words of the name (any spelling:
 *     `queryAlternatives`; "macmahon" and "mac mahon" both count). The last word may be a prefix.
 *   - **near** — everything else the similarity matched. Kept only when there are few exact rows
 *     (`NEAR_ONLY_BELOW`), and marked so the list can say they are close spellings.
 *
 * A one-word fragment ("Rue", "thôn", "I A") is dropped unless it is what was asked for: the
 * reader learns nothing from it, and about one unchecked row in five is one.
 */
import { foldForSearch } from '$lib/core/utils/unaccent';
import { plainWords, queryAlternatives } from './query';

/** With this many exact rows or more, near rows are left out. */
export const NEAR_ONLY_BELOW = 3;
/** At most this many near rows: a name no read map prints drew 48 lookalikes ("Bến Thành"). */
export const NEAR_MAX = 5;

/** Words that name a kind of thing, not a place, when they stand alone on a map. */
const GENERIC = new Set(
  (
    'rue quai boulevard bd avenue av route chemin place pont canal arroyo rach song kinh ' +
    'thon xa ap lang duong pho ngo hem cau cho ben go nui ho dao vge village hameau ' +
    'marche pagode eglise ecole poste caserne cimetiere'
  ).split(' ')
);

const words = (s: string) =>
  foldForSearch(s)
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean);

/** A lone generic word, or a lone scrap of one or two letters. */
export function isFragment(text: string): boolean {
  const w = words(text);
  if (w.length === 0) return true;
  if (w.length > 1) return w.every((x) => x.length <= 2);
  return w[0].length <= 2 || GENERIC.has(w[0]);
}

/** True when the query's words stand in the label, in order (the last one may be a prefix). */
export function isExactLabel(text: string, alts: string[][]): boolean {
  const w = words(text);
  const joined = w.join('');
  return alts.some((a) => {
    for (let i = 0; i + a.length <= w.length; i++) {
      if (a.every((t, k) => (k === a.length - 1 ? w[i + k].startsWith(t) : w[i + k] === t)))
        return true;
    }
    // Written as one word on the map ("Macmahon") or split ("Sai Gon"): compare with spaces out,
    // but only from the start of a word, so "cat" does not find "Catinat".
    const flat = a.join('');
    if (flat.length < 4) return false;
    let at = 0;
    for (const x of w) {
      if (joined.startsWith(flat, at)) return true;
      at += x.length;
    }
    return false;
  });
}

export interface Judged<T> {
  hit: T;
  exact: boolean;
}

/**
 * Sort and trim similarity hits for one query. `text` reads a hit's label; `checked` says whether a
 * person approved it. Order: exact before near, checked before unchecked, then the order given
 * (the RPC's similarity order).
 */
export function judgeLabels<T>(
  hits: T[],
  q: string,
  text: (h: T) => string,
  checked: (h: T) => boolean = () => false
): Judged<T>[] {
  const alts = queryAlternatives(q).map(plainWords);
  const asked = words(q).join(' ');
  const judged = hits
    .filter((h) => !isFragment(text(h)) || words(text(h)).join(' ') === asked)
    .map((hit, order) => ({ hit, exact: isExactLabel(text(hit), alts), order }));
  const exactCount = judged.filter((j) => j.exact).length;
  let nearLeft = exactCount < NEAR_ONLY_BELOW ? NEAR_MAX : 0;
  return judged
    .filter((j) => j.exact || nearLeft-- > 0)
    .sort(
      (a, b) =>
        Number(b.exact) - Number(a.exact) ||
        Number(checked(b.hit)) - Number(checked(a.hit)) ||
        a.order - b.order
    )
    .map(({ hit, exact }) => ({ hit, exact }));
}
