/**
 * The times a review page sends (epoch milliseconds from the browser) must be possible.
 * The browser's clock is not the server's, so a laptop a few seconds fast gets a little room.
 */

import { error } from '@sveltejs/kit';

const CLOCK_SLACK_MS = 10_000;
/** Longer than this cannot be one person reading one item. */
const MAX_ITEM_MS = 24 * 3_600_000;

export function checkClock(shown: number, decided: number, now: number): void {
  if (decided < shown) throw error(400, 'decided_at is before shown_at');
  if (decided > now + CLOCK_SLACK_MS) throw error(400, 'decided_at is in the future');
  if (decided - shown > MAX_ITEM_MS || now - shown > 2 * MAX_ITEM_MS)
    throw error(400, 'shown_at is too old');
}
