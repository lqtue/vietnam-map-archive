/**
 * The front page is built once, at deploy, and served as a plain file: no
 * Worker runs for `/`, so there is no wait for one. It server-rendered per
 * request before, with the data cached at the edge, and still took 0.3–3.9 s to
 * the first byte.
 *
 * SvelteKit's rule for this: any two readers must get the same page from the
 * server. They do — the counts, the featured sheets and the four city strips
 * are public (`+page.server.ts` reads them at build). What differs per reader
 * is fetched in the browser after load: who is signed in (the nav) and their
 * saved maps (the hearts). The language is the address's (`/vi` is built too);
 * a reader whose cookie says Vietnamese on `/` is switched after hydration
 * (`+layout.svelte`).
 *
 * The cost is that the numbers are as old as the last deploy; a deploy hook
 * on a schedule keeps them fresh. Do not read `url.searchParams` here, or in a
 * load this page runs: SvelteKit refuses it at build.
 *
 * `/vi` is built too: the reroute makes it this route, and it is listed under
 * `kit.prerender.entries` in `svelte.config.js`, which is the only place a
 * page without a link to it can be named.
 */
export const prerender = true;
