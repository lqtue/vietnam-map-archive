/**
 * The phone's quick-actions sheet for /explore: four groups of icon tiles that
 * fold in everything the Browse, Layers and Controls drawers offer, so the
 * bottom tab row could go. Each tile asks the page to open one of those same
 * drawers (and, where the drawer has sub-tabs or a part to land on, which).
 *
 * Pure data: the page owns the state and passes the verbs in.
 */
import type { QuickGroup } from '$lib/map/shell/quickActions';

export type BrowseTarget = 'place' | 'all' | 'search' | 'series';

/** The words on the sheet. The page translates them (`$t('…')` in a .svelte file, where `tests/i18n.spec.ts` looks for keys). */
export interface QuickLabels {
  find: string;
  place: string;
  all: string;
  search: string;
  series: string;
  sheet: string;
  info: string;
  legend: string;
  layers: string;
  traced: string;
  studio: string;
  share: string;
  view: string;
  basemap: string;
  mode: string;
  findPlace: string;
  reset: string;
  you: string;
  locate: string;
}

export interface QuickActionContext {
  l: QuickLabels;
  /** A sheet is on top of the stack (or inspected): Info, Legend, Traced, Studio, Share need it. */
  hasSheet: boolean;
  /** Anything is stacked: the Layers drawer (opacity, order) has something to show. */
  hasStack: boolean;
  tracedOn: boolean;
  browse: (target: BrowseTarget) => void;
  sheetTab: (tab: 'info' | 'legend') => void;
  layers: () => void;
  traced: () => void;
  studio: () => void;
  share: () => void;
  /** Controls drawer, Control tab; `place` lands on its place search. */
  controls: (focus?: 'place') => void;
  resetView: () => void;
  locate: () => void;
}

export function buildQuickGroups(c: QuickActionContext): QuickGroup[] {
  const { l } = c;
  return [
    {
      id: 'find',
      title: l.find,
      tiles: [
        { id: 'place', label: l.place, icon: 'pin', run: () => c.browse('place') },
        { id: 'all', label: l.all, icon: 'grid', run: () => c.browse('all') },
        { id: 'search', label: l.search, icon: 'search', run: () => c.browse('search') },
        { id: 'series', label: l.series, icon: 'series', run: () => c.browse('series') },
      ],
    },
    {
      id: 'sheet',
      title: l.sheet,
      tiles: [
        {
          id: 'info',
          label: l.info,
          icon: 'info',
          disabled: !c.hasSheet,
          run: () => c.sheetTab('info'),
        },
        {
          id: 'legend',
          label: l.legend,
          icon: 'legend',
          disabled: !c.hasSheet,
          run: () => c.sheetTab('legend'),
        },
        {
          id: 'layers',
          label: l.layers,
          icon: 'layers',
          disabled: !c.hasStack,
          run: c.layers,
        },
        {
          id: 'traced',
          label: l.traced,
          icon: 'traced',
          disabled: !c.hasSheet,
          pressed: c.tracedOn,
          run: c.traced,
        },
        {
          id: 'studio',
          label: l.studio,
          icon: 'studio',
          disabled: !c.hasSheet,
          run: c.studio,
        },
        { id: 'share', label: l.share, icon: 'share', disabled: !c.hasSheet, run: c.share },
      ],
    },
    {
      id: 'view',
      title: l.view,
      tiles: [
        { id: 'basemap', label: l.basemap, icon: 'basemap', run: () => c.controls() },
        { id: 'mode', label: l.mode, icon: 'compare', run: () => c.controls() },
        {
          id: 'findplace',
          label: l.findPlace,
          icon: 'compass',
          run: () => c.controls('place'),
        },
        { id: 'reset', label: l.reset, icon: 'reset', run: c.resetView },
      ],
    },
    {
      id: 'you',
      title: l.you,
      tiles: [
        {
          id: 'locate',
          label: l.locate,
          icon: 'locate',
          run: c.locate,
        },
      ],
    },
  ];
}
