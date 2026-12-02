/** The queue sizes on /contribute, from the same counts as /about and the front page. */

import type { PageServerLoad } from './$types';
import { getSiteStats } from '$lib/server/siteStats';

export const load: PageServerLoad = async ({ setHeaders, platform }) => {
  return { stats: await getSiteStats(platform, setHeaders) };
};
