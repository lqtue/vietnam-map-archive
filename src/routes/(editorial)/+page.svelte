<script lang="ts">
  import { SITE_ORIGIN } from '$lib/core/site';
  import { jsonLd } from '$lib/core/utils/jsonLd';
  import { t, locale } from '$lib/core/i18n';
  import { onMount } from 'svelte';
  import { page } from '$app/stores';
  import type { PageData } from './$types';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { addFavorite, removeFavorite } from '$lib/data/supabase/favorites';
  import { loadFavorites } from '$lib/features/catalog/homeCatalog';
  import FeaturedSheet from '$lib/features/catalog/FeaturedSheet.svelte';
  import HowItWorks from '$lib/features/explore/HowItWorks.svelte';
  import PaletteSearchField from '$lib/ui/PaletteSearchField.svelte';
  import { openPaletteWith, pageOwnsSearch } from '$lib/core/utils/commandPalette';
  import { tweenValue } from '$lib/core/utils/tween';
  import '$styles/layouts/home.css';

  const { supabase, liveSession } = getSupabaseContext();

  /** The surveys and the sheet count, server-rendered — see `+page.server.ts`. */
  export let data: PageData;

  /** The reader's saved maps, for the hearts on the year strip. */
  let favoriteIds: string[] = [];
  /** Which city the strip shows. All four sets are in the HTML already. */
  let placeKey = 'saigon';
  $: place = data.places.find((p) => p.key === placeKey) ?? data.places[0];
  /** Display names; the keys come from `+page.server.ts`. */
  const placeLabel = (key: string) =>
    key === 'saigon'
      ? $t('Saigon')
      : key === 'hanoi'
        ? 'Hà Nội'
        : key === 'hue'
          ? 'Huế'
          : $t('Across Vietnam');
  /** /catalog filters on `?area=<province>`; the survey set has no URL filter, so it opens the catalog. */
  $: seeAllHref = place?.area ? `/catalog?area=${encodeURIComponent(place.area)}` : '/catalog';

  /**
   * The 1882 cadastral survey: the sheet the header stills show and the first
   * step of "How this works" opens. Only its address is needed now that the
   * section is screenshots; a stale slug still 301s to the current one.
   */
  const HERO_SLUG = 'plan-cadastral-de-la-ville-de-saigon-cochinchine-francaise';

  /**
   * The header used to be the live map itself, which put OpenLayers,
   * ol-pmtiles and Allmaps in the front page's first chunk — 179 kB of
   * JavaScript with ~390 kB of basemap behind it — before the masthead had
   * painted. It is two stills now, cross-faded by the slider in the column.
   * The two come out of one shoot, which is why the ends of the slider line up
   * to the pixel.
   *
   * They are a **pinned close-up, kept on purpose**: centre 106.706116, 10.772994, zoom 16.75,
   * rotation 2.4014, on a 1122×631 stage (the frame `HeroDemo` opened on in Sept 2026), shot at
   * 3200 px and cut to 1600 / 1200 / 800. Reshot Dec 2026 with the sheet's current placement, the
   * traced plots and no label layer (the labels repeated the printed names in a modern face).
   * `scripts/gen/gen-hero-still.mjs` shoots `HeroDemo`'s stage, which the front page no longer
   * renders, so a reshoot mounts `HeroSequence` (`play={false}`, so no labels; set `overlayOpacity`
   * again once the sheet has loaded, or it stays at 0) and
   * `FootprintsLayer` on a throwaway page at that camera. Each reshoot gets new file names: the
   * images are cached for a week under one address.
   */
  const HERO_NOW = '/images/header-now.webp';
  const HERO_1882 = '/images/header-1882.webp';

  /**
   * The same frames as AVIF (about a third smaller than the WebP at the same look) and a 1200
   * cut, which is what a 390px phone at 3x asks for: with only 800 and 1600 it took the 1600.
   * Browsers without AVIF take the WebP `<img>`.
   */
  const cuts = (src: string, ext: 'avif' | 'webp') => {
    const stem = src.replace('.webp', '');
    return `${stem}-800.${ext} 800w, ${stem}-1200.${ext} 1200w, ${stem}.${ext} 1600w`;
  };

  /**
   * How much of the 1882 sheet the header shows: 1 is the sheet, 0 is the
   * satellite image under it. It starts on the sheet — that is the archive,
   * and the city underneath is what the reader already knows.
   */
  let heroSheet = 1;

  /**
   * Today's imagery sits under the sheet and is not seen until the split moves, but it used to
   * download beside it, and Chrome timed the page's largest paint on it. It is fetched once the
   * page has finished loading (or at the first pointer move), and the sweep waits for it.
   */
  let loadNow = false;
  let stopSweep: (() => void) | undefined;
  function fetchNow() {
    loadNow = true;
  }
  function nowArrived() {
    if (!stopSweep && !heroTouched) stopSweep = sweepHeroSlider();
  }

  /**
   * The header shows what it does, and keeps showing it until someone takes
   * the control. A slider that nobody drags is a slider nobody knows is there,
   * and this one carries the whole idea of the archive, so shortly after the
   * page settles it starts crossing between the 1882 sheet and the imagery and
   * goes on doing that until the reader's first touch.
   *
   * Two earlier versions, both wrong in the same direction: it ran once a tab
   * behind `vma-hero-swept-v1` (so anyone who had already opened the front page
   * in that tab never saw it — which is everyone testing it), and then once per
   * load (so anyone who looked away for four seconds missed it and had no way
   * to ask for it again). Explicitly requested to run until dragged, Sept 2026.
   *
   * The three parts not to "simplify":
   *   - it stops dead on the reader's first `pointerdown` or `keydown`, and
   *     never restarts. A control that keeps animating under a finger is
   *     fighting the person using it, and that first touch is the whole reason
   *     the loop exists;
   *   - it never runs under `prefers-reduced-motion`;
   *   - it holds at each end. Without the dwell it is a metronome, and the two
   *     states it is comparing never actually sit still long enough to be read.
   *
   * On WCAG 2.2.2 (moving content over five seconds needs a way to stop it):
   * the slider is that mechanism — it is visible, it is the obvious thing to
   * grab, and touching it ends the motion for good. `prefers-reduced-motion`
   * covers the vestibular case ahead of that.
   */
  const SWEEP_DELAY_MS = 1100;
  /** Time moving, both legs together. The dwell is on top of this. */
  const SWEEP_MS = 2800;
  /** Rest at each end, so both states can actually be looked at. */
  const SWEEP_HOLD_MS = 900;
  /** How far down the sweep goes. Not 0: the point is "this moves", not "look at a satellite photo". */
  const SWEEP_FLOOR = 0.12;

  let heroTouched = false;

  /**
   * The split follows the pointer (owner, 13 Dec: "rather than slider, track using
   * cursor position"): today's city left of it, the 1882 sheet right of it. A mouse
   * moves it by hovering; a finger by dragging across (the header is `pan-y`, so a
   * vertical swipe still scrolls). The first move ends the demo sweep for good.
   */
  let heroEl: HTMLElement;
  function trackHero(e: PointerEvent) {
    if (!heroEl) return;
    const box = heroEl.getBoundingClientRect();
    const x = Math.min(1, Math.max(0, (e.clientX - box.left) / box.width));
    heroTouched = true;
    loadNow = true;
    heroSheet = 1 - x;
  }
  /** The header stays a plain landmark: the move listener rides on an action, not a handler. */
  function followPointer(node: HTMLElement) {
    node.addEventListener('pointermove', trackHero);
    return { destroy: () => node.removeEventListener('pointermove', trackHero) };
  }

  function sweepHeroSlider(): (() => void) | undefined {
    if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches) return;

    const leg = SWEEP_MS / 2;
    const cycle = SWEEP_MS + SWEEP_HOLD_MS * 2;

    let frame = 0;
    const timer = window.setTimeout(() => {
      const start = performance.now();
      const step = (now: number) => {
        if (heroTouched) return;
        // One cycle: down, dwell on the imagery, back up, dwell on the sheet.
        // `k` is 0 at the sheet and 1 at the imagery; the easing is the curve
        // the annotate-mode timeline uses, so neither turn is a corner.
        const at = (now - start) % cycle;
        let k: number;
        if (at < leg) k = at / leg;
        else if (at < leg + SWEEP_HOLD_MS) k = 1;
        else if (at < SWEEP_MS + SWEEP_HOLD_MS) k = 1 - (at - leg - SWEEP_HOLD_MS) / leg;
        else k = 0;
        heroSheet = tweenValue(1, SWEEP_FLOOR, k);
        frame = requestAnimationFrame(step);
      };
      frame = requestAnimationFrame(step);
    }, SWEEP_DELAY_MS);

    return () => {
      clearTimeout(timer);
      cancelAnimationFrame(frame);
    };
  }

  /**
   * The three things to type into an empty search box. Every one of them
   * currently returns something — seven sheets for Hanoi, two OCR'd labels for
   * Khánh Hội, several sheets for the year — which is the whole point: a
   * suggestion that returns nothing is worse than none. Re-check them when the
   * corpus changes.
   *
   * The spellings are load-bearing, and not consistently: map search runs on
   * the `simple` tsvector config, so `Hanoi` hits the seven French and
   * American sheets whose titles romanise it while `Hà Nội` finds only the one
   * that does not — but `Ha Noi` spaced hits nothing at all. Labels do fold,
   * so `Khánh Hội` and `Khanh Hoi` are equivalent; the accented form is here
   * because it is what the sheet prints.
   */
  const HERO_TRIES = ['Hanoi', 'Khánh Hội', '1882'];

  /**
   * The key that opens the palette. Set in `onMount` rather than at init: the
   * page server-renders, and hydration reuses a text node without re-reading
   * it — so the correction has to happen after, as a normal update.
   */
  let paletteKey = '⌘K';

  /**
   * Every figure on this page comes from `$lib/server/siteStats`, the same counts
   * /about and /contribute print. Nothing is typed in: the page used to carry a
   * "September 2026" snapshot that disagreed with /about by the November.
   */
  $: stats = data.stats;
  /** 1,350 in English, 1.350 in Vietnamese. */
  $: num = new Intl.NumberFormat($locale === 'vi' ? 'vi-VN' : 'en-US').format;
  $: mapCount = num(stats.published);
  $: yearRange = { A: stats.yearFrom ?? '', B: stats.yearTo ?? '' };

  /**
   * One sentence, three places: the meta description, the OG card and the
   * Twitter card. It used to carry the sheet count as a literal three lines
   * under the constant that already held it, which is the kind of pair that
   * drifts the day a fortieth sheet publishes.
   */
  $: metaDescription =
    `Old maps of Vietnam, put back in place: ${mapCount} sheets on real coordinates, readable in a browser. ` +
    `A research tool: names are read off the sheets, some checked by a person, and links to the city today are being tested.`;

  /**
   * Absolute, because a share card is read by a crawler with no page to resolve
   * a relative path against. Off `SITE_ORIGIN`, not `$page.url`: the page is
   * built once, and while it is being built the request's origin is a stand-in
   * (`http://sveltekit-prerender`), not an address.
   */
  const shareImage = SITE_ORIGIN + HERO_1882;
  /* `og:url` only — the canonical tag itself is the root layout's, which emits
     one for every page. Two canonicals on a page is the same as none. The
     pathname is `/` or `/vi`, and both are addresses a crawler should keep. */
  $: canonical = SITE_ORIGIN + $page.url.pathname;

  /* The archive as a thing search engines can name, rather than a page they
     have to infer one from. No `SearchAction`: /catalog takes no `?q=`, and a
     target that does not filter is a claim Google would be right to distrust. */
  $: siteSchema = jsonLd({
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    name: 'Vietnam Map Archive',
    alternateName: 'VMA',
    url: SITE_ORIGIN,
    inLanguage: ['en', 'vi'],
    description: metaDescription,
  });

  /**
   * The page is built once for everyone, so who is reading is the browser's to
   * say: `liveSession` is null until the auth listener has spoken, and the
   * hearts appear then. Signed out (or still unknown), there are none.
   */
  $: readerId = $liveSession?.user?.id ?? null;
  $: loadReaderData(readerId);

  /** The hearts need the reader's saved ids; the list itself lives in Explore's Saved maps. */
  async function loadReaderData(userId: string | null) {
    favoriteIds = [];
    if (!userId) return;
    try {
      const { ids } = await loadFavorites(supabase, userId);
      if (userId === readerId) favoriteIds = ids;
    } catch (err) {
      console.error('Failed to load favorites:', err);
    }
  }

  async function toggleFavorite(mapId: string) {
    if (!readerId) return;
    const userId = readerId;
    const wasFavorited = favoriteIds.includes(mapId);
    // Optimistic: reassign rather than mutate, or the heart does not repaint.
    favoriteIds = wasFavorited ? favoriteIds.filter((id) => id !== mapId) : [...favoriteIds, mapId];
    const ok = wasFavorited
      ? await removeFavorite(supabase, userId, mapId)
      : await addFavorite(supabase, userId, mapId);
    if (!ok)
      favoriteIds = wasFavorited
        ? [...favoriteIds, mapId]
        : favoriteIds.filter((id) => id !== mapId);
  }

  onMount(() => {
    if (document.readyState === 'complete') fetchNow();
    else window.addEventListener('load', fetchNow, { once: true });
    return () => {
      window.removeEventListener('load', fetchNow);
      stopSweep?.();
    };
  });

  /**
   * The hero's field and the nav's Search button open the same palette, and for
   * the height of the masthead both were on screen at once, 700px apart, both
   * captioned ⌘K. This claims the job while the hero's field is in view and
   * hands it back the moment it scrolls off, so there is one entry point at
   * any given scroll position rather than two.
   *
   * An observer rather than a scroll handler: the question is literally "is
   * this element visible", the browser answers it without a listener running
   * on every frame, and it stays right if the masthead's height changes.
   */
  let heroSearch: HTMLElement | undefined;
  onMount(() => {
    if (!heroSearch || typeof IntersectionObserver === 'undefined') return;
    const io = new IntersectionObserver(([e]) => pageOwnsSearch.set(e.isIntersecting), {
      // The field has to be properly gone, not merely clipped at the top edge,
      // or the two swap back and forth while the reader scrolls through it.
      threshold: 0.6,
    });
    io.observe(heroSearch);
    return () => {
      io.disconnect();
      pageOwnsSearch.set(false);
    };
  });
  onMount(() => {
    if (!/mac/i.test(navigator.platform ?? '')) paletteKey = 'Ctrl K';
  });
</script>

<!-- The front page had a title and a description and nothing else, so the one
     URL people actually paste — the root — rendered as a bare link everywhere,
     while `/catalog/[id]` posted a proper card. Same tags, same shape. -->
<svelte:head>
  <title>{$t('Vietnam Map Archive — old maps of Vietnam, put back in place')}</title>
  <meta name="description" content={metaDescription} />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Vietnam Map Archive" />
  <meta property="og:url" content={canonical} />
  <meta property="og:title" content="Vietnam Map Archive" />
  <meta property="og:description" content={metaDescription} />
  <meta property="og:image" content={shareImage} />
  <meta property="og:image:width" content="1600" />
  <meta property="og:image:height" content="900" />
  <meta
    property="og:image:alt"
    content="The 1882 cadastral survey of Saigon laid over the modern city"
  />
  <meta name="twitter:card" content="summary_large_image" />
  <!-- The sheet is the first thing on screen: ask for it before the page's scripts. -->
  <link
    rel="preload"
    as="image"
    type="image/avif"
    imagesrcset={cuts(HERO_1882, 'avif')}
    imagesizes="100vw"
    fetchpriority="high"
  />
  <meta name="twitter:title" content="Vietnam Map Archive" />
  <meta name="twitter:description" content={metaDescription} />
  <meta name="twitter:image" content={shareImage} />
  <!-- The only markup here is the <script> tag `jsonLd` writes; every value
       inside it goes through JSON.stringify with `<` escaped, so nothing in
       the payload can open a tag. -->
  <!-- eslint-disable-next-line svelte/no-at-html-tags -->
  {@html siteSchema}
</svelte:head>

<div class="page home-page">
  <header class="hero" bind:this={heroEl} use:followPointer>
    <!-- Two stills of one frame, the slider below fading between them. The
         city sits underneath and only shows as the sheet comes off it, so it
         is fetched after the page has loaded (`loadNow`) — the sheet is the
         LCP element and nothing else on this page should compete with it.

         One name for the pair, on the wrapper: it is a single picture in two
         states, and either one can be the visible one. Describing only the
         1882 layer left a reader who had dragged the slider to Today looking
         at an image with no description at all. -->
    <div
      class="hero-stills"
      role="img"
      aria-label={$t(
        'The 1882 cadastral survey of Saigon beside the modern city, split where the pointer is'
      )}
    >
      {#if loadNow}
        <picture>
          <source type="image/avif" srcset={cuts(HERO_NOW, 'avif')} sizes="100vw" />
          <img
            class="hero-still"
            src={HERO_NOW}
            srcset={cuts(HERO_NOW, 'webp')}
            sizes="100vw"
            alt=""
            width="1600"
            height="900"
            decoding="async"
            on:load={nowArrived}
          />
        </picture>
      {/if}
      <picture>
        <source type="image/avif" srcset={cuts(HERO_1882, 'avif')} sizes="100vw" />
        <img
          class="hero-still"
          src={HERO_1882}
          srcset={cuts(HERO_1882, 'webp')}
          sizes="100vw"
          alt=""
          width="1600"
          height="900"
          fetchpriority="high"
          style:clip-path="inset(0 0 0 {(1 - heroSheet) * 100}%)"
        />
      </picture>
      <div
        class="hero-split"
        class:is-off={heroSheet > 0.995 || heroSheet < 0.005}
        style:left="{(1 - heroSheet) * 100}%"
        aria-hidden="true"
      ></div>
    </div>
    <div class="hero-still-scrim" aria-hidden="true"></div>
    <!-- The imagery is on screen whenever the slider is off 1882, so its
         credit has to be too. The live map below gets OL's own attribution
         control; a still image has no such thing. -->
    <p class="hero-credit">
      {$t('Imagery © Esri, Maxar, Earthstar Geographics · Sheet: Plan Cadastral de Saïgon, 1882')}
    </p>
    <div class="hero-content on-ink-plate">
      <h1 class="hero-title">
        Vietnam<br />Map Archive
      </h1>
      <p class="hero-subtitle">
        {$t('{N} sheets of Vietnam, {A} to {B}, placed on the map of today.', {
          N: mapCount,
          ...yearRange,
        })}
      </p>
      <!-- The field is a paper plate sitting on the masthead's dark ground, so
           `on-light-plate` inside the component keeps it off the paper ink. -->
      <div class="hero-search-slot" bind:this={heroSearch}>
        <PaletteSearchField kbd={paletteKey} />
      </div>

      <!-- One sentence, not three pills. Their job is to say what the field
           takes — a place, a name off a sheet, a year — and three pill-shaped
           targets said it with the weight of three more controls, next to a
           field that is already the largest thing in the column. Still three
           buttons for a screen reader and for the keyboard; they just stopped
           looking like the page's main event. -->
      <p class="hero-tries">
        Try {#each HERO_TRIES as term, i (term)}<button
            type="button"
            class="hero-try"
            on:click={() => openPaletteWith(term)}>{term}</button
          >{i < HERO_TRIES.length - 2 ? ', ' : i === HERO_TRIES.length - 2 ? ' or ' : ''}{/each}
      </p>

      <!-- The archive's whole gesture in one control: drag from today back to
           1882. It is in the column, not on a plate over the map, so it shares
           the left edge with the title and the field by layout rather than by
           a matching `clamp()`. Two images and an opacity — no map, no
           JavaScript beyond the bind. -->
      <!-- The pointer is the control now; the range stays for the keyboard
           (hidden until it has focus) and says what the picture does. -->
      <label class="hero-fade">
        <span class="hero-hint is-pointer"
          >{$t('Move across the picture: today on the left, 1882 on the right')}</span
        >
        <span class="hero-hint is-touch"
          >{$t('Drag across the picture: today on the left, 1882 on the right')}</span
        >
        <input
          class="hero-fade-input"
          type="range"
          min="0"
          max="1"
          step="0.01"
          bind:value={heroSheet}
          on:pointerdown={() => (heroTouched = true)}
          on:keydown={() => (heroTouched = true)}
          aria-label={$t('How much of the 1882 sheet to show')}
        />
      </label>
    </div>
  </header>

  <main class="main">
    <!-- ============ START WITH A CITY ============
         Dec 2026: the city plans are what readers open most (map_opens, bulk
         runs removed), so the page leads with them: a city, then its years.
         The Maps / Surveys / Favorites tabs went: surveys are one link below,
         saved maps live in Explore. -->
    <section class="home-section" id="catalog">
      <div class="section-head">
        <div class="section-head-text">
          <h2 class="feature-title">{$t('Start with a city')}</h2>
          <p class="feature-description">
            {$t('Pick a city, then a year. Each map opens where it lies on the city today.')}
          </p>
        </div>
      </div>

      {#if data.places.some((p) => p.maps.length)}
        <div class="place-chips" role="group" aria-label={$t('Place')}>
          {#each data.places as p (p.key)}
            <button
              type="button"
              class="chip"
              class:is-on={p.key === placeKey}
              aria-pressed={p.key === placeKey}
              on:click={() => (placeKey = p.key)}
            >
              {placeLabel(p.key)}{p.total ? ` (${p.total})` : ''}
            </button>
          {/each}
        </div>
        <FeaturedSheet
          maps={place.maps}
          axis
          series={[]}
          {favoriteIds}
          showFavorite={!!readerId}
          on:toggleFavorite={(e) => toggleFavorite(e.detail)}
        />
      {:else}
        <div class="empty-state is-block">
          <h3>{$t('Nothing here yet.')}</h3>
        </div>
      {/if}

      <p class="see-all">
        {#if place?.total}
          <a href={seeAllHref} class="text-link"
            >{$t('See all {N} in the catalogue', { N: place.total })}</a
          >
        {/if}
        <a href="/catalog" class="text-link">{$t('Browse the surveys')}</a>
      </p>
    </section>

    <HowItWorks
      slug={HERO_SLUG}
      published={stats.published}
      readings={stats.labels}
      readingsChecked={stats.labelsChecked}
      places={stats.placeNames}
    />

    <!-- ============ THE BAND ============
         Dec 2026: two short columns. Tools went (they are in the menu), the
         about paragraph moved behind its link, and the bottom search box went:
         it repeated the one in the header picture. -->
    <div class="home-band">
      <section class="band-col" id="contribute">
        <h2 class="band-title">{$t('Help the archive')}</h2>
        <p class="band-desc">
          {$t('Your name stays on what you add, and all of it is meant to be released openly.')}
        </p>
        <div class="band-links">
          <a href="/contribute" class="info-link">{$t('Where to start')}</a>
        </div>
      </section>

      <section class="band-col">
        <h2 class="band-title">{$t('Where things stand')}</h2>
        <p class="band-desc">
          {$t(
            '{N} sheets are public and {D} are drafts. The archive holds {H} of the {T} sheets in its {S} surveys.',
            {
              N: num(stats.published),
              D: num(stats.drafts),
              H: num(stats.surveySheetsHeld),
              T: num(stats.surveySheets),
              S: stats.surveys,
            }
          )}
        </p>
        <div class="band-links">
          <a href="/about" class="info-link">{$t("What's actually done")}</a>
          <a href="/changelog" class="info-link">{$t('What changed')}</a>
        </div>
      </section>
    </div>
  </main>
</div>
