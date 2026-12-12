/**
 * displayName.ts — the name to show where space is tight.
 *
 * `maps.short_name` (migration 127) is optional. Where a name has to fit a phone's year bar or a
 * phone row, show it; everywhere else, and when it is empty, the full `name` stays the one on
 * screen. Search, the slug and the catalogue page never read it.
 */

/** The least a caller has to know about a map to name it. */
export interface MapNames {
  name: string;
  short_name?: string | null;
}

/** The short name when there is one, otherwise the full name. */
export const displayName = (map: MapNames): string => map.short_name?.trim() || map.name;
