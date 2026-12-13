import type { QuickIconName } from '$lib/ui/QuickIcon.svelte';

/** One tile of the phone quick-actions sheet. */
export interface QuickTile {
  id: string;
  label: string;
  icon: QuickIconName;
  /** Dimmed, `aria-disabled`, and a tap does nothing (it needs a sheet that is not open). */
  disabled?: boolean;
  /** For a toggle: whether it is on. */
  pressed?: boolean;
  run: () => void;
}

/** A headed row-set of tiles; at most four tiles to a row, the grid wraps. */
export interface QuickGroup {
  id: string;
  title: string;
  tiles: QuickTile[];
}
