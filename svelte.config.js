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
const themeScriptHash = `sha256-${createHash('sha256').update(themeScript).digest('base64')}`;

/** @type {import('@sveltejs/kit').Config} */
const config = {
  // Consult https://svelte.dev/docs/kit/integrations
  // for more information about preprocessors
  preprocess: vitePreprocess(),

  kit: {
    // SvelteKit nonces its SSR scripts (including the bootstrap); a fixed
    // response header cannot safely describe them. Allmaps needs eval for its
    // runtime transformer and a blob worker for warped tiles.
    csp: {
      mode: 'auto',
      directives: {
        'default-src': ['self'],
        // The optional GA tag is loaded only after explicit analytics opt-in.
        'script-src': ['self', 'unsafe-eval', themeScriptHash, 'https://www.googletagmanager.com'],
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
    // The front page is built at deploy (`(editorial)/+page.ts`), and only that.
    // `/vi` is the same route under a locale prefix (`hooks.ts` reroutes it).
    // No link-following: it would walk every link on the page into routes that
    // are rendered per request, and run the hooks for each at build for nothing.
    prerender: { entries: ['/', '/vi'], crawl: false },
    // adapter-auto only supports some environments, see https://svelte.dev/docs/kit/adapter-auto for a list.
    // If your environment is not supported, or you settled on a specific environment, switch out the adapter.
    // See https://svelte.dev/docs/kit/adapters for more information about adapters.
    adapter: adapter(),
    alias: {
      $styles: './src/styles',
    },
  },
};

export default config;
