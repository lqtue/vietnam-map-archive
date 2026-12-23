/**
 * seriesOverview.ts — which series layers are drawn as their sheet outlines
 * (zoomed out too far for scans). LayerRenderer writes it; a page that draws
 * its own prompt (Explore's pill) reads it and asks LayerRenderer for no box.
 */
import { writable } from 'svelte/store';

export const seriesOverviewIds = writable<string[]>([]);

/**
 * True while the reader has asked for every sheet of the shown series, at any zoom. Never
 * on by itself: one click can cost hundreds of requests. Explore sets it from its prompt;
 * LayerRenderer reads it, and turns it off when the series shown change or the page closes.
 */
export const seriesFull = writable(false);
