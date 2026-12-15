/**
 * markerPalette.ts — colours + label font for the numbered story markers.
 *
 * OpenLayers styles are built in JS, so they can't use CSS variables directly.
 * We read the tokens off :root once per call, and fall back to `INK` — the same
 * inks tokens.css defines — for the render that happens before a stylesheet has
 * landed.
 */
import { INK } from '$lib/core/ink';

export interface MarkerPalette {
  pending: string;
  current: string;
  done: string;
  border: string;
  label: string;
  font: string;
}

// Used only during SSR / before the stylesheet lands. These stand in for
// --sb-accent, --sb-accent-warm, --color-border and --color-white; `done` green
// has no token of its own (see --marker-done below).
const FALLBACK: MarkerPalette = {
  pending: INK.blue,
  current: INK.yellow,
  done: INK.green,
  border: INK.ink,
  label: INK.paper,
  font: "'Be Vietnam Pro', system-ui, sans-serif",
};

function cssVar(name: string, fallback: string): string {
  if (typeof window === 'undefined' || typeof document === 'undefined') return fallback;
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

/**
 * A colour token as a colour OpenLayers can parse. A custom property reads back as its raw text,
 * and the theme tokens are `light-dark(#…, #…)` (tokens.css), which OpenLayers cannot parse: it
 * threw on every redraw, so from the second stop of a story the map stayed blank (Dec 2026). The
 * browser resolves the token on a hidden element and hands back plain `rgb(…)`, in the current
 * theme.
 */
function cssColor(names: string[], fallback: string): string {
  if (typeof window === 'undefined' || typeof document === 'undefined') return fallback;
  const probe = document.createElement('span');
  probe.style.display = 'none';
  probe.style.color = names.reduceRight((inner, n) => `var(${n}, ${inner})`, fallback);
  document.documentElement.appendChild(probe);
  const resolved = getComputedStyle(probe).color;
  probe.remove();
  return resolved || fallback;
}

export function markerPalette(): MarkerPalette {
  return {
    // `--marker-*` lets a theme override the markers on their own; without one
    // they track the sidebar accents, which is where the literals came from.
    pending: cssColor(['--marker-pending', '--sb-accent'], FALLBACK.pending),
    current: cssColor(['--marker-current', '--sb-accent-warm'], FALLBACK.current),
    done: cssColor(['--marker-done'], FALLBACK.done),
    border: cssColor(['--color-border'], FALLBACK.border),
    label: cssColor(['--color-white'], FALLBACK.label),
    font: cssVar('--font-family-display', FALLBACK.font),
  };
}
