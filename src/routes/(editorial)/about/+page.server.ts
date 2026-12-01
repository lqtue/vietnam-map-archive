/**
 * The numbers on /about come from `$lib/server/siteStats`, the same function
 * the front page and /contribute use, so the three cannot disagree. They were
 * typed into the page until Sept 2026 and had drifted badly.
 */

import type { PageServerLoad } from './$types';
import { getSiteStats } from '$lib/server/siteStats';

export const load: PageServerLoad = async ({ setHeaders, platform }) => {
  const stats = await getSiteStats(platform, setHeaders);
  // One minute, not one hour. `getSiteStats` caches the numbers; this header
  // caches the *HTML*, and a SvelteKit page's HTML names its JS chunks by
  // content hash. A deploy deletes the old chunks, so an hour-long cache served
  // a page pointing at files that no longer existed (53 minutes of a page that
  // renders and does not work, measured on the 2026-09-13 deploy).
  setHeaders({ 'cache-control': 'public, max-age=60' });
  return { stats };
};
