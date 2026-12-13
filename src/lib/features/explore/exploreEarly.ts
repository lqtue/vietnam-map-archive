/**
 * The answers `/explore`'s route `load` asked for before the page existed, kept until the
 * runtime reads them (see `exploreStart.ts`). Its own file with no imports so the runtime,
 * and its tests, stay free of `$app`.
 */

/** An early answer older than this was not for the page that is asking. */
const EARLY_LIFETIME_MS = 15_000;

type Early = { at: number; response: Promise<Response | null> };
const early = new Map<string, Early>();

/** The `/api/explore/map` URL the runtime asks for one sheet (direction 0). */
export function exploreMapUrl(ref: string): string {
  return `/api/explore/map?${new URLSearchParams({ ref, direction: '0' })}`;
}

export const hasEarlyMap = (ref: string): boolean => early.has(ref);

export function keepEarlyMap(ref: string, response: Promise<Response | null>): void {
  early.set(ref, { at: Date.now(), response });
}

/** The answer already on its way for `ref`, once; `null` when nothing was started or it is old. */
export function takeEarlyMap(ref: string): Promise<Response | null> | null {
  const found = early.get(ref);
  early.delete(ref);
  return found && Date.now() - found.at < EARLY_LIFETIME_MS ? found.response : null;
}
