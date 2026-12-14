/**
 * The phone's quick-actions sheet for /explore: four groups of icon tiles that
 * fold in everything the Browse, Layers and Controls drawers offer, so the
 * bottom tab row could go. Each tile asks the page to open one of those same
 * drawers (and, where the drawer has sub-tabs or a part to land on, which).
 *
 * Pure data: the page owns the state and passes the verbs in.
 */
import type { QuickGroup } from '$lib/map/shell/quickActions';

export type BrowseTarget = 'place' | 'all' | 'search' | 'series' | 'saved';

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
  sheetPage: string;
  view: string;
  basemap: string;
  mode: string;
  findPlace: string;
  whole: string;
  you: string;
  locate: string;
  share: string;
  cite: string;
  saved: string;
}

export interface QuickActionContext {
  l: QuickLabels;
  /** A sheet is on top of the stack (or inspected): Info, Legend, Sheet page need it. */
  hasSheet: boolean;
  /** Anything is stacked: the Layers drawer (opacity, order) has something to show. */
  hasStack: boolean;
  browse: (target: BrowseTarget) => void;
  sheetTab: (tab: 'info' | 'legend') => void;
  layers: () => void;
  /** Open the sheet's catalogue page. */
  sheetPage: () => void;
  /** The Controls drawer on the Basemap (`base`) or the View mode (`display`) part. */
  controls: (part: 'base' | 'display') => void;
  /** The Controls drawer on the place search alone. */
  findPlace: () => void;
  /** Fit the top sheet to the screen; the default view when none is open. */
  wholeMap: () => void;
  locate: () => void;
  /** Hand the current link to the phone's share sheet, or copy it. */
  share: () => void;
  /** Drag a box on the top sheet and get a link to that part of its scan. */
  cite: () => void;
  /** A catalogued sheet is in the stack, so there is a scan to box. */
  canCite: boolean;
  /** A reader is signed in: the Saved maps tile (their hearts) shows. */
  signedIn: boolean;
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
          id: 'sheetpage',
          label: l.sheetPage,
          icon: 'page',
          disabled: !c.hasSheet,
          run: c.sheetPage,
        },
      ],
    },
    {
      id: 'view',
      title: l.view,
      tiles: [
        { id: 'basemap', label: l.basemap, icon: 'basemap', run: () => c.controls('base') },
        { id: 'mode', label: l.mode, icon: 'compare', run: () => c.controls('display') },
        { id: 'findplace', label: l.findPlace, icon: 'compass', run: c.findPlace },
        { id: 'whole', label: l.whole, icon: 'fit', run: c.wholeMap },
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
        // The View group already holds four tiles, so Share sits here.
        { id: 'share', label: l.share, icon: 'share', run: c.share },
        { id: 'cite', label: l.cite, icon: 'crop', disabled: !c.canCite, run: c.cite },
        ...(c.signedIn
          ? [{ id: 'saved', label: l.saved, icon: 'heart' as const, run: () => c.browse('saved') }]
          : []),
      ],
    },
  ];
}
