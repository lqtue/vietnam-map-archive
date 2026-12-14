import { browser } from '$app/environment';
import { loadDictionary } from '$lib/core/i18n';
import type { LayoutLoad } from './$types';

/**
 * Hands the server's layout data on unchanged, after making sure the browser holds the
 * dictionary for the page's language. A Vietnamese page is hydrated already translated; an
 * English reader never fetches the Vietnamese strings (about 14 kB gzipped on every page).
 */
export const load: LayoutLoad = async ({ data }) => {
  if (browser) await loadDictionary(data.locale);
  return data;
};
