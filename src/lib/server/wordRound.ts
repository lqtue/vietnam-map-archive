/**
 * A round of /contribute/read: three crops of a map, the words typed by someone without an account.
 *
 * Two crops are unread and one has a known answer. The page is never told which: getting the known
 * word right is what makes the round `counts` (migration 130), and it stays on the server. Rounds
 * are short so that a reader who leaves loses two words at most.
 */

import { error } from '@sveltejs/kit';
import type { SupabaseClient } from '@supabase/supabase-js';
import { foldForSearch } from '$lib/core/utils/unaccent';
import type { Database, Json } from '$lib/data/supabase/types';
import { assertUuid, dbError } from './http';
import { checkClock } from './reviewClock';

type Client = SupabaseClient<Database>;

export const UNREAD_PER_ROUND = 2;
export const KNOWN_PER_ROUND = 1;
const MAX_ANSWERS = UNREAD_PER_ROUND + KNOWN_PER_ROUND;
const MAX_TEXT = 200;
/** ponytail: one cap for everyone, since a visitor id costs nothing to make. Raise it, or cap per
 * network, if a real crowd ever meets it: 5,000 answers an hour is over 1,600 rounds. */
const MAX_ANSWERS_PER_HOUR = 5000;

/** Two readings are the same when they match without accents, case, spaces or punctuation. */
export const wordKey = (s: string): string =>
  foldForSearch(s.replace(/[°º]/g, 'o')).replace(/[^a-z0-9]/g, '');

export type WordAnswer = {
  item_id: string;
  bound: string;
  /** null is "can't read". */
  text: string | null;
  shown_at: number;
  decided_at: number;
  hidden_ms: number;
};
export type WordRoundBody = {
  visitor: string;
  round: string;
  token: string;
  answers: WordAnswer[];
};

type Obj = Record<string, unknown>;
const isObj = (v: unknown): v is Obj => typeof v === 'object' && v !== null && !Array.isArray(v);
const isText = (v: unknown, max: number): v is string =>
  typeof v === 'string' && v.length > 0 && v.length <= max && !v.includes('\u0000');

/** Shape-check a sent round. Every failure is a 400 naming the field. */
export function parseWordRound(raw: unknown, now: number): WordRoundBody {
  if (!isObj(raw)) throw error(400, 'Body must be an object');
  if (!isText(raw.token, 4096)) throw error(400, 'token is required');
  if (!Array.isArray(raw.answers) || !raw.answers.length || raw.answers.length > MAX_ANSWERS)
    throw error(400, `answers must hold 1-${MAX_ANSWERS} answers`);
  const seen = new Set<string>();
  const answers = raw.answers.map((a: unknown, i): WordAnswer => {
    const where = `answers[${i}]`;
    if (!isObj(a)) throw error(400, `${where} must be an object`);
    const { item_id, bound, shown_at, decided_at } = a;
    const hidden_ms = a.hidden_ms ?? 0;
    if (!isText(item_id, 200)) throw error(400, `${where}.item_id is required`);
    if (seen.has(item_id)) throw error(400, `${where}.item_id appears twice`);
    seen.add(item_id);
    if (!isText(bound, 128)) throw error(400, `${where}.bound is required`);
    if (a.text !== null && !(isText(a.text, MAX_TEXT) && wordKey(a.text)))
      throw error(400, `${where}.text must be null or have a letter or digit`);
    if (![shown_at, decided_at, hidden_ms].every((n) => typeof n === 'number' && isFinite(n)))
      throw error(400, `${where} needs its times`);
    checkClock(shown_at as number, decided_at as number, now);
    return {
      item_id,
      bound,
      text: a.text === null ? null : (a.text as string).trim(),
      shown_at: shown_at as number,
      decided_at: decided_at as number,
      hidden_ms: Math.max(0, Math.round(hidden_ms as number)),
    };
  });
  return {
    visitor: assertUuid(raw.visitor as string, 'visitor'),
    round: assertUuid(raw.round as string, 'round'),
    token: raw.token,
    answers,
  };
}

/** The spellings that count as right for a known word, from `review_items.gold` = { accept: [...] }. */
const accepted = (gold: Json | null): string[] =>
  isObj(gold) && Array.isArray(gold.accept) ? gold.accept.map((s) => wordKey(String(s))) : [];

/** Was a known word answered, and every known word right? */
export function roundCounts(answers: { text: string | null; gold: Json | null }[]): boolean {
  const known = answers.filter((a) => a.gold !== null);
  const right = known.filter((a) => a.text !== null && accepted(a.gold).includes(wordKey(a.text)));
  return known.length >= KNOWN_PER_ROUND && right.length === known.length;
}

/** The oldest open task anyone may answer, or null when there is nothing to read. */
export async function openWordTask(sb: Client): Promise<string | null> {
  const { data, error: err } = await sb
    .from('review_tasks')
    .select('key')
    .eq('status', 'open')
    .eq('audience', 'anyone')
    .order('created_at')
    .limit(1)
    .maybeSingle();
  if (err) dbError(err, 'Could not read the task');
  return data?.key ?? null;
}

/** A visitor's next crops, or [] when none is unread or too few known words are left to check them. */
export async function pickRound(sb: Client, task: string, visitor: string) {
  const { data, error: err } = await sb.rpc('review_round', {
    p_task: task,
    p_visitor: visitor,
    p_unread: UNREAD_PER_ROUND,
    p_known: KNOWN_PER_ROUND,
  });
  if (err) dbError(err, 'Could not pick a round');
  const items = data ?? [];
  const known = items.filter((i) => i.known).length;
  if (known < KNOWN_PER_ROUND || known === items.length) return [];
  return items.map(({ item_id, bound, payload }) => ({ item_id, bound, payload }));
}

/** Was this round stored already? A resend must succeed without a second bot check. */
export async function roundStored(sb: Client, visitor: string, round: string): Promise<boolean> {
  const { data, error: err } = await sb
    .from('review_events')
    .select('id')
    .eq('visitor', visitor)
    .eq('round', round)
    .limit(1);
  if (err) dbError(err, 'Could not check the round');
  return data.length > 0;
}

/** Store a round, all or nothing. Answers to a crop that changed meanwhile are left out. */
export async function saveRound(sb: Client, task: string, body: WordRoundBody): Promise<void> {
  const { count, error: countErr } = await sb
    .from('review_events')
    .select('id', { count: 'exact', head: true })
    .eq('task', task)
    .gt('received_at', new Date(Date.now() - 3_600_000).toISOString());
  if (countErr) dbError(countErr, 'Could not check the limit');
  if ((count ?? 0) >= MAX_ANSWERS_PER_HOUR) throw error(429, 'Too many answers at once');

  const { data: items, error: itemErr } = await sb
    .from('review_items')
    .select('item_id, bound, gold')
    .eq('task', task)
    .eq('active', true)
    .in(
      'item_id',
      body.answers.map((a) => a.item_id)
    );
  if (itemErr) dbError(itemErr, 'Could not read the items');
  const byId = new Map(items.map((i) => [i.item_id, i]));
  const live = body.answers.flatMap((a) => {
    const item = byId.get(a.item_id);
    return item && item.bound === a.bound ? [{ ...a, gold: item.gold }] : [];
  });
  if (!live.length) throw error(409, 'These crops changed since they were loaded');

  const counts = roundCounts(live);
  const { error: insErr } = await sb.from('review_events').insert(
    live.map((a, i) => ({
      task,
      item_id: a.item_id,
      bound: a.bound,
      visitor: body.visitor,
      round: body.round,
      order_idx: i,
      shown_at: new Date(a.shown_at).toISOString(),
      decided_at: new Date(a.decided_at).toISOString(),
      proposal_shown: false,
      verdicts: { text: a.text, key: wordKey(a.text ?? ''), counts },
      readings: { hidden_ms: a.hidden_ms },
    }))
  );
  if (insErr?.code === '23505') {
    // Two sends of one round racing is fine; the same crop in another round (two tabs) is not.
    if (await roundStored(sb, body.visitor, body.round)) return;
    throw error(409, 'You already answered some of these');
  }
  if (insErr) dbError(insErr, 'Could not save your answers');
}
