# Deployment (Cloudflare Pages)

How the app is built and deployed, and the two expensive lessons behind the rules. Moved out of
`CLAUDE.md` in September 2026; the rules stay there, the story lives here.

Cloudflare Pages adapter. Build output: `.svelte-kit/cloudflare`. There is **no** root
`wrangler.toml` — see below for why. The R2 tile worker has its own `worker/wrangler.toml`.

**Environment lives in the Cloudflare dashboard, and `wrangler.toml` must not exist.**
A root `wrangler.toml` carrying `pages_build_output_dir` makes the Wrangler file the
source of truth for the Pages project, and Cloudflare then replaces the dashboard's
entire environment with what that file declares — build variables *and* runtime
secrets. Secrets cannot live in a committed file, so the file cannot be used here.

Both halves of that were learned the expensive way:

- With the file present and no `[vars]`, the build logged `Build environment variables:
  (none found)` and rollup failed on the first `$env/static/public` import
  (`"PUBLIC_SUPABASE_URL" is not exported by "virtual:env/static/public"`). Ten
  consecutive preview builds died this way while `npm run build` stayed green locally.
- Adding `[vars]` fixed the build, and the deploy then failed at runtime instead:
  `Error: supabaseKey is required.` — `wrangler pages secret put` had reported success,
  but the config file had displaced the secret store too.

So: `PUBLIC_SUPABASE_URL` and `PUBLIC_SUPABASE_ANON_KEY` are
plain **Text** variables in Settings → Variables and Secrets; `SUPABASE_SERVICE_KEY`,
`IA_S3_ACCESS_KEY` and `IA_S3_SECRET_KEY` are **Secret** there. Build command, output
directory (`.svelte-kit/cloudflare`) and `nodejs_compat` are dashboard settings too.
Each environment (Production, Preview) holds its own copy — a preview deployment with
no secrets fails at build time, and nothing inherits. Preview uses disabled placeholder
Secrets for the three private values, so a PR build can render public pages without
receiving production credentials. Privileged server actions are unavailable there.

`npm run deploy` therefore passes the directory explicitly:
`wrangler pages deploy .svelte-kit/cloudflare --project-name vmabeta`.

**Only `main` reaches production.** Wrangler names the deployment after the current git
branch, so `npm run deploy` from a feature branch publishes a **Preview** at
`<branch>.vmabeta.pages.dev` and leaves `maparchive.vn` untouched — it still prints
"Deployment complete!". A production deploy prints a bare `<hash>.vmabeta.pages.dev` with no
"alias URL" line. On 2026-10-06 7.5 went to Preview this way first; merge, then deploy from
`main`.

**A changed `PUBLIC_*` variable takes up to four hours to reach readers.** The public
variables are read at runtime through `$env/dynamic/public` and served in `/_app/env.js`, which
the edge caches with `max-age=14400`. A new deployment does not refresh that copy: after
`PUBLIC_GA_MEASUREMENT_ID` was added on 2026-10-06 the deployment's own host served it while
`maparchive.vn/_app/env.js` returned the old cached file (`cf-cache-status: HIT`). Check with a
cache-busting `curl -s "https://maparchive.vn/_app/env.js?v=$RANDOM"`; to apply it at once,
Custom Purge `https://maparchive.vn/_app/env.js` under the zone's Caching → Configuration.
Browsers that already hold the file keep it for up to the same four hours.

Secrets are read through `$env/static/private`, which resolves them at **build** time.
`$env/dynamic/private` was tried and does not work here — the three secrets came back
undefined in Pages Functions (`Error: supabaseKey is required.` on every route using
`adminClient()`), both with and without a Wrangler config. Consequence: every environment
that builds needs all three names present, Preview included, or the build fails on the first
import. The two `TURNSTILE_*` keys
are the exception: `src/lib/server/turnstile.ts` lets them be missing, and `/contribute/read` is then
closed. Changing either needs a new deployment. Preview's values are deliberately nonfunctional; CI has no dashboard, so
`.github/workflows` does `cp .env.test .env` before `check` and `build` — which is why CI
stayed green through all ten build failures.

## Database changes before an app release

Apply reviewed additive migrations before deploying the app that queries their new tables,
columns or views. Confirm the deployed head with `supabase migration list`. A successful app
build does not prove the production database has that schema.

On 2026-10-04 the series catalog returned 500 because PR #36 had deployed while production
remained at migration 104. Applying 105–108 restored the page without redeploying the app.
See [the recovery record](../journals/261004-l7014-metadata.md).

## Blank page right after a deploy

Expected, and self-heals. Pages serves the new HTML and `entry/app.<hash>.js` before every
`_app/immutable/` chunk is reachable at the edge; individual chunks 404 for a minute or two. Because
every `(app)` route sets `ssr = false`, one unreachable chunk is a fully blank document whose only
symptom is `Failed to fetch dynamically imported module` (WebKit:
`Importing a module script failed`). Wait and hard-reload before debugging;
`curl -o /dev/null -w "%{http_code}"` against the chunk the console names will flip to 200.
`scripts/check-bundle.mjs` guards against a genuinely inconsistent bundle at build time, which is a
different failure.

## The front page and the text pages are files (Dec 2026)

Static (built at deploy, served from the edge, **no Worker runs**), English and under `/vi`:
`/`, `/about`, `/changelog`, `/research`, `/blog`, every `/blog/<slug>`, `/contribute`,
`/contribute/georef`, `/contribute/read`, `/directory`. Each route exports `prerender = true`; `kit.prerender.entries` in
`svelte.config.js` names every address (`staticPaths`; the blog slugs are read off `blog/posts.ts`) and turns
link-following off. The build writes `<name>.html`, and `_routes.json` excludes them. Not static, on purpose:
`/catalog` and its sheet, area and place pages, `/login`, `/profile`, `/admin`, `/screens` (per reader or
per request), the `(app)` tools (`ssr = false`), and the retired blog addresses (a static 301, below).
Consequences to remember:

- **The numbers are as old as the last deploy.** The counts and featured sheets on `/`, and the counts on
  `/about` and `/contribute`, show at the next build, not in five minutes. Keep them fresh with a Pages
  deploy hook on a schedule (a daily cron that POSTs to it); until one exists they refresh on every merge to `main`.
- **The build reads the production database** with the service key (read only) and **fails** if the data
  comes back degraded (`$lib/server/buildGuard.ts`, `refuseIncompleteBuild`), rather than shipping an empty
  page. CI builds against `.env.test` (a loopback URL, no stack running) and bakes empty pages instead; that
  build is never deployed.
- **Nothing per reader may be rendered on the server.** Who is signed in, the hearts, the staff cards and the
  cookie language come from the browser (`liveSession` in the Supabase context, never `getSupabaseContext().session`
  or `$page.data.session`, which a static page bakes as null; `localeForAddress`). Read `url.searchParams` in no
  hook or load that these pages run: SvelteKit refuses it at build.
- **Headers.** The static file bypasses `hooks.server.ts`, so its CSP is a `<meta>` tag with hashes (no
  `frame-ancestors`; `_headers` sends that for each address, detaching the strict policy that would block the
  inline bootstrap). The theme script in `src/app.html` has no nonce and is allowed by hash (`svelte.config.js`).
- **`_routes.json` holds at most 100 rules**, and the adapter drops the excess silently (those pages would run
  the Worker). So `svelte.config.js` passes its own `routes.exclude`: wildcards for `/images`, `/fonts`, `/video`,
  `/projects/fabric` and `/blog/*`, and each other built page with its `__data.json`. A splat may not overlap
  another rule. `scripts/check-routes.mjs` (run by `npm run build`) fails the build if any built file is left out.
- **Retired blog addresses** are 301s in `_redirects` (same targets as `MOVED_TO_CHANGELOG`;
  `tests/prerender-entries.spec.ts` keeps them in step), because `/blog/*` never reaches the Worker. An unknown
  `/blog/<slug>` is Pages' plain 404, not the app's error page.
- **`vmabeta.pages.dev/` no longer 301s** to `maparchive.vn` (the redirect is in the hook, which a file never
  reaches). The page's canonical link still points at the real host.

**To make another page static:** only if every visitor gets the same HTML. Export `prerender = true` from its
`+page.ts` (or `+page.server.ts`); add its English path to `staticPaths` in `svelte.config.js` (`/vi` is added
for you); add both addresses to `_headers` with `frame-ancestors 'none'` (the Worker-skip rules
are derived from `staticPaths`); move any per-reader read to `liveSession` in the
browser; if it reads the database, call `refuseIncompleteBuild`. Then `npm run build` and look in
`.svelte-kit/output/prerendered/pages/`.

## One address

Pages publishes the project at `vmabeta.pages.dev` as well as at the custom
domain. That is two indexable URLs for one site, and one of them says `beta` in
front of a public archive, so `src/hooks.server.ts` 301s the bare
`vmabeta.pages.dev` to `maparchive.vn`, path and query kept.

The match is the exact host, not a suffix: a preview deploy is
`<hash>.vmabeta.pages.dev` and has to stay reachable to be worth anything.
Static assets are served by Pages itself rather than by the Function, so they
do not pass through the hook — only documents redirect, which is what a
crawler and a reader follow.

Turning the `.pages.dev` host off entirely is a dashboard setting and would
work too; this keeps it in the repo, where it is visible.

## Ownership — considered 2026-09-22, mostly declined

Nothing here is broken, and nothing below has been done. This section exists so the question is not
re-opened from scratch: it records what consolidating the accounts would actually cost.

Today the three platforms sit under two identities — GitHub and Cloudflare under `lqtue`, Supabase
under a second identity the same person controls. A `VietnamMapArchive` GitHub org exists but holds
nothing.

| Platform | Can it move between accounts? | What moving costs |
|---|---|---|
| GitHub | **Yes, cheaply.** Transfer to the org; issues, PRs and stars come along and both old URLs keep redirecting, git included | Actions secrets and the Cloudflare Pages build integration do **not** travel. Re-add the secrets, and re-authorize the GitHub App for the org — a Pages source left pointing at the old owner builds nothing, which presents as the blank page this file's last section describes, with no obvious cause |
| Supabase | **Org-scoped only.** A project moves between orgs you own and keeps its ref; there is no account-to-account move | Nothing, if the ref is preserved. If the ref ever changes it is `PUBLIC_SUPABASE_URL` in both Cloudflare environments, and a wrong value there fails the **build** at the first `$env/static/private` import rather than at runtime |
| Cloudflare | **No.** Pages projects, R2 buckets and zones are all account-bound | Recreate the Pages project (new `.pages.dev` host), re-enter every variable and secret by hand in both environments, redeploy `vma-iiif-worker`, copy 119,616 tile objects to a new R2 bucket, and cut `maparchive.vn` DNS over. Hours of work and real downtime on tiles, to change a name that appears only in a dashboard |

**The verdict:** the GitHub transfer is worth doing on any day it is wanted, and needs the two
follow-ups in its row. The Cloudflare move is not worth making, now or later — `vmabeta` is an
internal project id and no reader ever sees it. The one thing worth five minutes regardless is
adding a second **Owner** to the Supabase org: of everything here, that project is the only piece
that cannot be recreated from this repo.

`vmabeta` and `svelte-beta` therefore survive on purpose — the first is the Pages project id, the
second the local directory. Neither is a name for the product; see the Names table in `CLAUDE.md`.
