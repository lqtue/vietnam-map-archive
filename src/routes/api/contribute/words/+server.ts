/**
 * Typing the words on a map, for /contribute/read. The one write endpoint open without an account.
 *
 * GET  ?visitor=<uuid>  → { siteKey, items: [{ item_id, bound, payload: { img } }] }. `items` is []
 *      when nothing is left for this visitor. Which crops have a known answer is never sent.
 * POST { visitor, round, token, answers: [{ item_id, bound, text|null, shown_at, decided_at,
 *      hidden_ms }] } → { ok }. Says nothing about right or wrong, for the same reason.
 *
 * In place of an account: a Turnstile token per round, known words per round, a cap on answers per
 * hour, and staff approval before any reading is used. 503 when the Turnstile keys are not set.
 */

import { json, error } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { adminClient } from '$lib/server/supabaseAdmin';
import { assertUuid } from '$lib/server/http';
import { turnstilePassed, turnstileSiteKey } from '$lib/server/turnstile';
import {
  openWordTask,
  parseWordRound,
  pickRound,
  roundStored,
  saveRound,
} from '$lib/server/wordRound';

const MAX_BODY_CHARS = 20_000;

export const GET: RequestHandler = async ({ url }) => {
  const visitor = assertUuid(url.searchParams.get('visitor') ?? undefined, 'visitor');
  const siteKey = turnstileSiteKey();
  if (!siteKey) throw error(503, 'Reading is closed');
  const sb = adminClient();
  const task = await openWordTask(sb);
  const items = task ? await pickRound(sb, task, visitor) : [];
  return json({ siteKey, items }, { headers: { 'cache-control': 'no-store' } });
};

export const POST: RequestHandler = async ({ request }) => {
  if (!turnstileSiteKey()) throw error(503, 'Reading is closed');
  const text = await request.text();
  if (text.length > MAX_BODY_CHARS) throw error(413, 'Too much text');
  let raw: unknown;
  try {
    raw = JSON.parse(text);
  } catch {
    throw error(400, 'Body is not JSON');
  }
  const body = parseWordRound(raw, Date.now());
  const sb = adminClient();
  if (await roundStored(sb, body.visitor, body.round)) return json({ ok: true });

  let passed: boolean;
  try {
    passed = await turnstilePassed(body.token);
  } catch (e) {
    console.error('[words] turnstile:', e);
    throw error(503, 'The bot check is unavailable');
  }
  if (!passed) throw error(403, 'The bot check failed');

  const task = await openWordTask(sb);
  if (!task) throw error(404, 'Nothing is open for reading');
  await saveRound(sb, task, body);
  return json({ ok: true });
};
