import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import adapter from '@sveltejs/adapter-cloudflare';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/**
 * `app.html` carries one inline script (the theme, replayed before first paint).
 * A template that names the nonce cannot be prerendered, so the script carries
 * none and is allowed by hash on every page. The hash is taken from the file,
 * so editing the script cannot leave it stale.
 */
const themeScript = readFileSync('src/app.html', 'utf8').match(
  /<script>([\s\S]*?)<\/script\s*>/i
)?.[1];
if (!themeScript) throw new Error('src/app.html: theme script not found (CSP hash)');
/** @type {`sha256-${string}`} */
const themeScriptHash = `sha256-${createHash('sha256').update(themeScript).digest('base64')}`;

/**
 * The pages built at deploy, English and under `/vi` (`/vi/<path>` is the same
 * route, `hooks.ts` reroutes it). Each one's route exports `prerender = true`;
 * this list is the only place a page nothing links to (under `crawl: false`) is
 * named. A page that is not both here and in `_headers` is not static.
 * The blog posts are read off `posts.ts`, so a new post is built with no edit
 * here (`tests/prerender-entries.spec.ts` keeps the two in step).
 */
const postsSource = readFileSync('src/routes/(editorial)/blog/posts.ts', 'utf8');
const blogSlugs = [...postsSource.matchAll(/^ {4}slug: '([^']+)'/gm)].map((m) => m[1]);
if (blogSlugs.length === 0) throw new Error('blog/posts.ts: no post slugs found (prerender)');
/** @type {`/${string}`[]} */
const staticPaths = [
  '/',
  '/about',
  '/changelog',
  '/research',
  '/blog',
  '/contribute',
  '/contribute/georef',
  '/contribute/read',
  '/directory',
  ...blogSlugs.map((slug) => /** @type {`/${string}`} */ (`/blog/${slug}`)),
];
/** @type {`/${string}`[]} */
const prerenderEntries = staticPaths.flatMap((p) =>
  p === '/' ? ['/', '/vi'] : [p, /** @type {`/${string}`} */ (`/vi${p}`)]
);

/**
 * `_routes.json`: which paths skip the Worker. Pages allows 100 rules in all, and
 * the adapter's `<all>` writes one per file and per prerendered address, then
 * silently drops the ones past 100 (those pages would still run the Worker). So
 * the assets and the blog posts take a wildcard, and the other built pages are
 * named, each with its `__data.json` (what a client-side navigation fetches).
 * `/blog/*` is safe only because the retired post addresses, which the Worker
 * used to 301, are in `_redirects` (`tests/prerender-entries.spec.ts` keeps that
 * in step); `scripts/check-routes.mjs` fails the build if a built page is left out.
 */
const notBlogPost = (/** @type {string} */ p) => !p.startsWith('/blog/');
const workerSkips = [
  '<build>',
  '/images/*',
  '/fonts/*',
  '/video/*',
  '/projects/fabric/*',
  '/projects/nguyen-hue-canal/*',
  '/favicon*',
  '/icon-*',
  '/manifest.json',
  '/robots.txt',
  '/sw.js',
  ...prerenderEntries
    .filter((p) => !p.startsWith('/vi/blog/') && notBlogPost(p))
    // `/blog/__data.json` is under the `/blog/*` splat; a rule may not overlap one.
    .flatMap((p) =>
      p === '/blog' || p === '/vi/blog' ? [p] : [p, p === '/' ? '/__data.json' : `${p}/__data.json`]
    ),
  '/blog/*',
  '/vi/blog/*',
];

/** @type {import('@sveltejs/kit').Config} */
const config = {
  // Consult https://svelte.dev/docs/kit/integrations
  // for more information about preprocessors
  preprocess: vitePreprocess(),

  kit: {
    // A tab left open across a deploy asks for /_app/version.json every five minutes; once it
    // differs, the next link click loads the page whole (root +layout.svelte), so an old tab
    // never mixes old code with new chunks.
    version: { pollInterval: 300_000 },
    // SvelteKit nonces its SSR scripts (including the bootstrap); a fixed
    // response header cannot safely describe them. Allmaps needs eval for its
    // runtime transformer and a blob worker for warped tiles.
    csp: {
      mode: 'auto',
      directives: {
        'default-src': ['self'],
        // The optional GA tag is loaded only after explicit analytics opt-in.
        // Cloudflare Web Analytics injects its beacon at the edge. On server-
        // rendered pages it copies the response nonce; prerendered pages have a
        // meta CSP with hashes only, so the beacon needs its host listed here or
        // static pages go uncounted (the home page was, from #150).
        'script-src': [
          'self',
          'unsafe-eval',
          themeScriptHash,
          'https://www.googletagmanager.com',
          'https://static.cloudflareinsights.com',
          // The bot check on /contribute/read (Turnstile): its script, and the frame it draws.
          'https://challenges.cloudflare.com',
        ],
        'frame-src': ['https://challenges.cloudflare.com'],
        'style-src': ['self', 'unsafe-inline'],
        'img-src': ['self', 'data:', 'blob:', 'https:'],
        'connect-src': ['self', 'https:'],
        'font-src': ['self'],
        'worker-src': ['self', 'blob:'],
        'child-src': ['blob:'],
        'frame-ancestors': ['none'],
        'base-uri': ['self'],
        'object-src': ['none'],
      },
    },
    // The front page and the text pages are built at deploy (each route's
    // `prerender = true`), and only those; `staticPaths` above names them.
    // No link-following: it would walk every link on a page into routes that
    // are rendered per request, and run the hooks for each at build for nothing.
    prerender: { entries: prerenderEntries, crawl: false },
    // adapter-auto only supports some environments, see https://svelte.dev/docs/kit/adapter-auto for a list.
    // If your environment is not supported, or you settled on a specific environment, switch out the adapter.
    // See https://svelte.dev/docs/kit/adapters for more information about adapters.
    adapter: adapter({ routes: { include: ['/*'], exclude: workerSkips } }),
    alias: {
      $styles: './src/styles',
    },
  },
};

export default config;
