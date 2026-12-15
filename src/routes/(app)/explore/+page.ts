import type { PageLoad } from './$types';
import { startExplore } from '$lib/features/explore/exploreStart';

export const ssr = false;

/**
 * Ask for the opening sheet here, the first moment browser code runs, not after the page has
 * mounted and its panels have been built. Returns nothing: the page picks the answers up
 * through the runtime (`exploreStart.ts`).
 */
export const load: PageLoad = ({ url, fetch }) => {
  // A plain copy: in dev, SvelteKit makes `url.hash` throw inside a load, and the camera is in it.
  startExplore(new URL(url.href), fetch);
};
