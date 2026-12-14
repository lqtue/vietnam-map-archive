/**
 * The numbers on /about come from `$lib/server/siteStats`, the same function
 * the front page and /contribute use, so the three cannot disagree. They were
 * typed into the page until Sept 2026 and had drifted badly.
 *
 * The page is prerendered (see the front page's `+page.ts` for the rule): the
 * numbers are counted at build and are as old as the last deploy. Nothing here
 * depends on the reader.
 */

import type { PageServerLoad } from './$types';
import { getSiteStats, siteStatsComplete } from '$lib/server/siteStats';
import { refuseIncompleteBuild } from '$lib/server/buildGuard';

export const prerender = true;

export const load: PageServerLoad = async ({ setHeaders, platform }) => {
  const stats = await getSiteStats(platform, setHeaders);
  refuseIncompleteBuild(siteStatsComplete(stats), '/about');
  return { stats };
};
