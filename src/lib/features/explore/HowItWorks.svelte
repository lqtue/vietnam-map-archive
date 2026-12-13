<!--
  HowItWorks.svelte — the "how this works" section on the front page.

  The four steps a record goes through, in CONCEPT.md's words: place, read,
  link, check. Each says what is done today, with the count from
  `$lib/server/siteStats`, and what is not. The first three carry a real
  screenshot from `scripts/gen/gen-how-it-works-shots.mjs`; check has no public
  screen yet, so it is text only, and says so rather than borrowing a picture.

  It replaced `HeroDemo`, a clip of the map with a live-map upgrade behind a
  button: one 16:9 composition fitted to every screen, so a phone got a cropped
  stripe of satellite. Pictures and sentences reflow instead, and nothing here
  has to load, play or be waited for.

  Dec 2026: one row of four short steps (owner: the page was 8 phone screens
  long). Each step is one sentence with its count; the longer account is on
  /about and /research, which the last step links to.
-->
<script lang="ts">
  import { t, locale } from '$lib/core/i18n';
  import { openPaletteWith } from '$lib/core/utils/commandPalette';

  /** The 1882 sheet's readable address, for the first step's link. */
  export let slug: string;
  /** Sheets placed and public. */
  export let published: number;
  /** Rows of `ocr_labels` (every reading, not distinct names), and those a person checked. */
  export let readings: number;
  export let readingsChecked: number;
  /** Distinct places: readings of one name across sheets, grouped. */
  export let places: number;

  /** 1,350 in English, 1.350 in Vietnamese. */
  $: num = new Intl.NumberFormat($locale === 'vi' ? 'vi-VN' : 'en-US').format;

  /** Two widths of each shot, written together by the script. */
  const srcset = (name: string) =>
    `/images/how/${name}-600.webp 600w, /images/how/${name}.webp 1200w`;
  /** A quarter of the row on a wide screen, a small thumbnail on a phone. */
  const SIZES = '(max-width: 800px) 120px, 300px';
</script>

<section class="home-section how" id="how-it-works">
  <h2 class="feature-title">{$t('How this works')}</h2>
  <ol class="how-steps">
    <li class="how-step">
      <img
        class="how-shot"
        src="/images/how/how-1-pin.webp"
        srcset={srcset('how-1-pin')}
        sizes={SIZES}
        alt={$t('The edge of the 1882 Saigon survey, half-transparent over the modern map')}
        width="1200"
        height="800"
        loading="lazy"
        decoding="async"
      />
      <div class="how-text">
        <h3 class="how-title">{$t('Put in place')}</h3>
        <p class="how-desc">
          {$t('Each scan is pinned to the map of today: {N} sheets so far.', {
            N: num(published),
          })}
        </p>
        <a href="/explore?map={slug}" class="text-link">{$t('Open the 1882 survey')}</a>
      </div>
    </li>
    <li class="how-step">
      <img
        class="how-shot"
        src="/images/how/how-2-trace.webp"
        srcset={srcset('how-2-trace')}
        sizes={SIZES}
        alt={$t('Traced plots and buildings drawn over the 1882 survey of Saigon')}
        width="1200"
        height="800"
        loading="lazy"
        decoding="async"
      />
      <div class="how-text">
        <h3 class="how-title">{$t('Read')}</h3>
        <p class="how-desc">
          {$t('A model reads the names on each sheet: {R} readings, {C} checked by a person.', {
            R: num(readings),
            C: num(readingsChecked),
          })}
        </p>
        <a href="/contribute" class="text-link">{$t('Help read a sheet')}</a>
      </div>
    </li>
    <li class="how-step">
      <img
        class="how-shot"
        src="/images/how/how-3-names.webp"
        srcset={srcset('how-3-names')}
        sizes={SIZES}
        alt={$t(
          'A search for Khánh Hội: the places the archive has read, and the maps that print the name'
        )}
        width="1200"
        height="800"
        loading="lazy"
        decoding="async"
      />
      <div class="how-text">
        <h3 class="how-title">{$t('Link')}</h3>
        <p class="how-desc">
          {$t('One name on many sheets becomes one place you can search: {P} so far.', {
            P: num(places),
          })}
        </p>
        <button
          type="button"
          class="text-link how-link"
          on:click={() => openPaletteWith('Khánh Hội')}>{$t('Search for Khánh Hội')}</button
        >
      </div>
    </li>
    <li class="how-step">
      <div class="how-shot is-blank" aria-hidden="true"></div>
      <div class="how-text">
        <h3 class="how-title">{$t('Check')}</h3>
        <p class="how-desc">
          {$t(
            'A machine proposes and a person decides. Only a check that could have failed counts.'
          )}
        </p>
        <a href="/research" class="text-link">{$t('What has been measured')}</a>
      </div>
    </li>
  </ol>
</section>

<style>
  .how-steps {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1.5rem;
    counter-reset: step;
  }

  .how-step {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    counter-increment: step;
  }

  /* 3:2 whatever the shot's own size, so the row's height is known before any
     image arrives. */
  .how-shot {
    display: block;
    width: 100%;
    height: auto;
    aspect-ratio: 3 / 2;
    object-fit: cover;
    border: var(--border-hair);
    border-radius: var(--radius-sm);
    background: var(--color-bg);
  }

  /* Check has no public screen yet: an empty plate with the step's number,
     rather than a borrowed picture. */
  .how-shot.is-blank {
    display: grid;
    place-items: center;
  }

  .how-text {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.35rem;
  }

  .how-title {
    margin: 0;
    font-family: var(--font-family-display);
    font-size: var(--text-base);
    font-weight: var(--font-bold);
    line-height: 1.25;
  }

  /* The step's number, from the counter, so the list needs no markup for it. */
  .how-title::before {
    content: counter(step) '. ';
    color: var(--color-text-muted, inherit);
  }

  .how-desc {
    margin: 0;
    font-size: var(--text-sm);
    line-height: 1.45;
  }

  /* A button that looks like the link beside it. */
  .how-link {
    padding: 0;
    border: 0;
    background: none;
    cursor: pointer;
  }

  /* A phone: a small picture beside each step, not four full-width pictures. */
  @media (max-width: 800px) {
    .how-steps {
      grid-template-columns: minmax(0, 1fr);
      gap: 1rem;
    }

    .how-step {
      display: grid;
      grid-template-columns: 6.5rem minmax(0, 1fr);
      align-items: start;
      gap: 0.85rem;
    }
  }
</style>
