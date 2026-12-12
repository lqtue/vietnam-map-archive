/**
 * measurementChoices.ts — the hand-off between the analytics consent bar and
 * the places that let a reader change their answer.
 *
 * The consent bar (`features/shared/MeasurementConsent.svelte`) is mounted once
 * by the root layout. After the reader answers it leaves the screen, so the
 * way back lives in the footer and the nav menus. Those are in `ui`, which may
 * not import a feature, so the two flags sit here in `core`, the same way
 * `commandPalette.ts` does it for the search palette.
 */
import { writable } from 'svelte/store';

/** True while the page offers analytics at all (the bar sets it). Gates the "Analytics choices" links. */
export const measurementOffered = writable(false);

/** Set to true by an "Analytics choices" link; the bar opens and clears it. */
export const measurementReopen = writable(false);

/** Zero-argument on purpose: it is used directly as an `on:click` handler. */
export function reopenMeasurementChoices(): void {
  measurementReopen.set(true);
}
