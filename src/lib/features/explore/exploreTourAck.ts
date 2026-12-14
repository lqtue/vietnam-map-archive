/**
 * Whether the guided tour has been dismissed for good. Apart from `ExploreTour.svelte` so the page
 * can ask without fetching the tour (and its coachmark library) first.
 */
import { browser } from '$app/environment';

const STORAGE_KEY = 'vma-explore-tour-ack-v1';

export function shouldShowTour(): boolean {
  if (!browser) return false;
  try {
    return localStorage.getItem(STORAGE_KEY) !== 'true';
  } catch {
    return false;
  }
}

export function markTourAcked() {
  if (!browser) return;
  try {
    localStorage.setItem(STORAGE_KEY, 'true');
  } catch {}
}
