/**
 * seriesOverview.ts — which series layers are drawn as their sheet outlines
 * (zoomed out too far for scans). LayerRenderer writes it; a page that draws
 * its own prompt (Explore's pill) reads it and asks LayerRenderer for no box.
 */
import { writable } from 'svelte/store';

export const seriesOverviewIds = writable<string[]>([]);

/**
 * True while an admin has asked for every sheet of the shown series, at any zoom.
 * Explore sets it from its prompt; LayerRenderer reads it. Off again on leaving the page.
 */
export const seriesFull = writable(false);
