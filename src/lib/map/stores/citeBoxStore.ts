import { writable } from 'svelte/store';

/**
 * "Copy link to this box" on /explore: whoever can ask for it (a layer's ⋯ menu, deep in the
 * layer panel) writes a request here, and `ExploreCiteBox` — which owns the drag and the panel —
 * reads it. The same one-way hand-off as `layerFocus`, so the panel does not have to pass an event
 * up through every sidebar. `citeBoxAvailable` is true only while that component is mounted, so
 * other pages that show the layer panel never offer an item nobody would answer.
 */
export const citeBoxAvailable = writable(false);

/** `mapId` names the sheet whose menu was used; null means the sheet on top. */
export const citeBoxRequest = writable<{ mapId: string | null } | null>(null);

export function requestCiteBox(mapId: string | null = null): void {
  citeBoxRequest.set({ mapId });
}
