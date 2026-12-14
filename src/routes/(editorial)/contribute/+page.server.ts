/**
 * The queue sizes on /contribute, from the same counts as /about and the front page.
 * Prerendered: counted at build, as old as the last deploy. Who can see the
 * staff cards is the browser's to say (`+page.svelte`).
 */

import type { PageServerLoad } from './$types';
import { getSiteStats, siteStatsComplete } from '$lib/server/siteStats';
import { refuseIncompleteBuild } from '$lib/server/buildGuard';

export const prerender = true;

export const load: PageServerLoad = async ({ setHeaders, platform }) => {
  const stats = await getSiteStats(platform, setHeaders);
  refuseIncompleteBuild(siteStatsComplete(stats), '/contribute');
  return { stats };
};
