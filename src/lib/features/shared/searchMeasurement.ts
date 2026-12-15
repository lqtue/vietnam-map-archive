/**
 * One way to measure search, for the three search boxes (the ⌘K box, the catalogue, Explore).
 *
 * What a report can then answer: how often a search finds nothing (`search_completed` with
 * `result_count` 0), which kind of result readers open and how far down the list
 * (`search_result_open`: `result_kind`, `result_rank`), and how often a search is left without
 * opening anything (`search_abandoned`). Never the words typed: only their count.
 *
 * Every call goes through `trackMeasurement`, so nothing is sent without the reader's consent.
 */
import { trackMeasurement } from '$lib/data/measurement';

export type SearchSurface = 'palette' | 'catalog' | 'explore';
export type SearchResultKind =
  'map' | 'place' | 'street' | 'building' | 'institution' | 'hydrology' | 'other' | 'page';

const LABEL_KINDS = new Set(['street', 'building', 'institution', 'hydrology']);

/** A map-text row's category as a result kind; a place name on a map counts as `other`. */
export const labelKind = (category: string | null | undefined): SearchResultKind =>
  category && LABEL_KINDS.has(category) ? (category as SearchResultKind) : 'other';

const wordCount = (q: string) => q.trim().split(/\s+/).filter(Boolean).length;

/**
 * One search session per box: completed once per settled query, opened at most once, and
 * abandoned when it ends with results but nothing opened.
 */
export function searchSession(surface: SearchSurface) {
  let lastQuery = '';
  let lastCount = 0;
  let opened = false;

  return {
    completed(query: string, resultCount: number) {
      const q = query.trim();
      if (!q || q === lastQuery) return;
      lastQuery = q;
      lastCount = resultCount;
      opened = false;
      trackMeasurement('search_completed', {
        surface,
        workflow: 'search',
        action: 'complete',
        result_count: resultCount,
        query_words: wordCount(q),
      });
    },
    opened(kind: SearchResultKind, rank: number, mapId?: string) {
      opened = true;
      trackMeasurement('search_result_open', {
        surface,
        workflow: 'search',
        action: 'open',
        result_kind: kind,
        result_rank: rank,
        result_count: lastCount,
        ...(mapId ? { map_id: mapId } : {}),
      });
    },
    /** The box closed or was cleared. Counts only a search that showed something and was left. */
    ended() {
      if (lastQuery && !opened && lastCount > 0)
        trackMeasurement('search_abandoned', {
          surface,
          workflow: 'search',
          action: 'dismiss',
          result_count: lastCount,
          query_words: wordCount(lastQuery),
        });
      lastQuery = '';
      lastCount = 0;
      opened = false;
    },
  };
}
