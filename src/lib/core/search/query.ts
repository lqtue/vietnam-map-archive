/**
 * query.ts — one rule for turning what a reader types into what the map searches look for.
 *
 * Three map searches share it: the catalogue's in-browser search (`localSearch.ts`), the server
 * search behind the ⌘K box (`/api/search`) and Explore's (`/api/explore/maps`). Until Dec 2026 each
 * built its own query, so the same words found different maps in each, and none of them knew that
 * "Ha Noi" is "Hanoi" or that "Tourane" is "Đà Nẵng" (scored in `scripts/search-eval.mjs`).
 *
 * A query becomes a list of **alternatives**; each alternative is a list of tokens, and a map
 * matches when every token of any one alternative starts a word of the map's text. Three things
 * add alternatives:
 *
 *   1. Accents fold away (`foldForSearch`), on both sides.
 *   2. Two words typed apart are also tried together: "ha noi" also looks for "hanoi".
 *   3. A short list of place names under their other spellings, old names and English or French
 *      forms (`NAME_GROUPS`). Typing any one looks for all of them.
 */
import { foldForSearch } from '$lib/core/utils/unaccent';

/**
 * Names that are one place, or one term, written several ways. Folded, words separated by one
 * space. Only names a reader types and the catalogue spells another way: the generic rules above
 * already handle accents and a space typed where the map has none.
 */
export const NAME_GROUPS: readonly (readonly string[])[] = [
  ['saigon', 'sai gon'],
  ['ho chi minh', 'ho chi minh city', 'thanh pho ho chi minh', 'tp hcm', 'hcmc'],
  ['hanoi', 'ha noi'],
  ['da nang', 'danang', 'tourane'],
  ['cholon', 'cho lon'],
  ['haiphong', 'hai phong'],
  ['dalat', 'da lat'],
  ['vung tau', 'cap saint jacques', 'cap st jacques'],
  ['my tho', 'mytho'],
  ['can tho', 'cantho'],
  ['bien hoa', 'bienhoa'],
  ['gia dinh', 'giadinh'],
  ['buon ma thuot', 'ban me thuot', 'banmethuot'],
  ['kontum', 'kon tum'],
  ['pleiku', 'plei ku'],
  ['qui nhon', 'quy nhon'],
  ['dien bien phu', 'dienbienphu'],
  ['thu duc', 'thuduc'],
  ['khanh hoi', 'khanhhoi'],
  ['ben thanh', 'benthanh'],
  ['cochinchine', 'cochinchina', 'nam ky'],
  ['indochine', 'indochina', 'dong duong'],
  ['tonkin', 'bac ky'],
  ['annam', 'trung ky'],
  ['mekong', 'cuu long'],
  ['us army', 'army map service', 'ams'],
  ['topographique', 'topographic'],
];

/** At most this many alternatives: each is one more OR branch in Postgres. */
const MAX_ALTERNATIVES = 12;

/** Folded words of a string; a decade written `1920s` is its prefix `192`. */
export function queryTokens(q: string): string[] {
  return foldForSearch(q)
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean)
    .map((t) => (/^\d{3}0s$/.test(t) ? t.slice(0, 3) : t));
}

const isWord = (t: string) => /^\p{L}+$/u.test(t);

/** Every way the query can be read, the query itself first. Empty when there is nothing to match. */
export function queryAlternatives(q: string): string[][] {
  const tokens = queryTokens(q);
  if (!tokens.length) return [];

  // A known name of two or more words becomes one phrase token ("gia dinh"): its words must
  // stand side by side. Loose, "gia" and "dinh" each found a word anywhere in a map's text, so
  // a sheet covering Gia Lai and Bình Định answered "Gia Dinh".
  const variants = NAME_GROUPS.flat().sort((a, b) => b.split(' ').length - a.split(' ').length);
  const base: string[] = [];
  for (let i = 0; i < tokens.length;) {
    const hit = variants.find((v) => {
      const w = v.split(' ');
      return w.length > 1 && w.every((x, k) => tokens[i + k] === x);
    });
    if (hit) {
      base.push(hit);
      i += hit.split(' ').length;
    } else base.push(tokens[i++]);
  }

  const seen = new Set<string>();
  const alts: string[][] = [];
  const add = (a: string[]) => {
    const key = a.join('|');
    if (a.length && !seen.has(key) && alts.length < MAX_ALTERNATIVES) {
      seen.add(key);
      alts.push(a);
    }
  };
  add(base);

  // Known names: each in turn swapped for every other spelling of it.
  base.forEach((t, i) => {
    const group = NAME_GROUPS.find((g) => g.includes(t));
    for (const other of group ?? []) {
      if (other !== t) add([...base.slice(0, i), other, ...base.slice(i + 1)]);
    }
  });

  // Two words typed apart, tried together: "ha long" → "halong". Letters only, so "plan 1882"
  // does not become "plan1882".
  for (let i = 0; i + 1 < base.length; i++) {
    if (isWord(base[i]) && isWord(base[i + 1]))
      add([...base.slice(0, i), base[i] + base[i + 1], ...base.slice(i + 2)]);
  }
  return alts;
}

/** An alternative as plain words, a phrase split back into its words. */
export const plainWords = (a: string[]): string[] => a.flatMap((t) => t.split(' '));

/** True when `t` (a word, or a phrase whose last word may be a prefix) stands in `words`. */
function tokenIn(words: string[], t: string): boolean {
  const p = t.split(' ');
  if (p.length === 1) return words.some((w) => w.startsWith(t));
  for (let i = 0; i + p.length <= words.length; i++) {
    if (p.every((x, k) => (k === p.length - 1 ? words[i + k].startsWith(x) : words[i + k] === x)))
      return true;
  }
  return false;
}

/** True when some alternative has every token standing in `words`. */
export function wordsMatch(words: string[], alts: string[][]): boolean {
  return alts.some((a) => a.every((t) => tokenIn(words, t)));
}

/**
 * The alternatives as a Postgres `to_tsquery('simple', …)` string, every word a prefix and a
 * phrase joined by `<->` (side by side): `(ha:* <-> noi:*) | hanoi:*`. Tokens are letters and
 * digits only, so nothing here is syntax. Null when there is nothing to match.
 */
export function toTsQuery(q: string): string | null {
  const alts = queryAlternatives(q);
  if (!alts.length) return null;
  const term = (t: string) =>
    t.includes(' ')
      ? `(${t
          .split(' ')
          .map((w) => `${w}:*`)
          .join(' <-> ')})`
      : `${t}:*`;
  const one = (a: string[]) => a.map(term).join(' & ');
  if (alts.length === 1) return one(alts[0]);
  return alts.map((a) => (a.length > 1 ? `(${one(a)})` : one(a))).join(' | ');
}

/** A sheet number such as `5929-3` matches that column exactly: its parts are also years. */
export const SHEET_NUMBER = /^\d{4}-\d$/;
