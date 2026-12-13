/**
 * seriesOverview.ts — which series layers are drawn as their sheet outlines
 * (zoomed out too far for scans). LayerRenderer writes it; a page that draws
 * its own prompt (Explore's pill) reads it and asks LayerRenderer for no box.
 */
import { writable } from 'svelte/store';

export const seriesOverviewIds = writable<string[]>([]);
