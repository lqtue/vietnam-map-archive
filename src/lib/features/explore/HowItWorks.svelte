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
-->
<script lang="ts">
  import { t, locale } from '$lib/core/i18n';
  import { openPaletteWith } from '$lib/core/utils/commandPalette';

  /** The 1882 sheet's readable address, for the first step's link. */
  export let slug: string;
  /** Sheets placed and public, and surveys indexed sheet by sheet. */
  export let published: number;
  export let surveys: number;
  /** Rows of `ocr_labels` (every reading, not distinct names), and those a person checked. */
  export let readings: number;
  export let readingsChecked: number;
  /** Distinct places: readings of one name across sheets, grouped. */
  export let places: number;
  /** Outlines traced by hand, and those approved. */
  export let shapesTraced: number;
  export let shapesApproved: number;

  /** 1,350 in English, 1.350 in Vietnamese. */
  $: num = new Intl.NumberFormat($locale === 'vi' ? 'vi-VN' : 'en-US').format;

  /** Two widths of each shot, written together by the script. */
  const srcset = (name: string) =>
    `/images/how/${name}-600.webp 600w, /images/how/${name}.webp 1200w`;
  /** Half the column on a wide screen, all of it on a narrow one. */
  const SIZES = '(max-width: 800px) 100vw, 640px';
</script>

<section class="home-section how" id="how-it-works">
  <div class="how-head">
    <h2 class="feature-title">{$t('How this works')}</h2>
    <p class="feature-description">
      {$t(
        'Four steps turn a scan into a record you can search and cite: put it in place, read it, link it, check it. Each picture below is the real app, and each step says what is done and what is not.'
      )}
    </p>
  </div>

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
        <p class="feature-description">
          {$t(
            'Points on the scan, a street corner or a bend in the river, are matched to the same places on the modern map, and the sheet lies over the city. {N} sheets are in place, and {S} surveys are indexed sheet by sheet.',
            { N: num(published), S: surveys }
          )}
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
        <p class="feature-description">
          {$t(
            'What a sheet prints becomes data. A model reads the names: {R} readings so far, {C} of them checked by a person. Shapes are traced by hand: {T} outlines, {A} approved.',
            {
              R: num(readings),
              C: num(readingsChecked),
              T: num(shapesTraced),
              A: num(shapesApproved),
            }
          )}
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
        <p class="feature-description">
          {$t(
            'The same name on different sheets is grouped into one place you can search: {P} places so far. Links that say how a thing on an old map relates to the city today (same building, moved, gone) are in an offline test on the 1882 survey. Links to documents and photos are not built yet.',
            { P: num(places) }
          )}
        </p>
        <button
          type="button"
          class="text-link how-link"
          on:click={() => openPaletteWith('Khánh Hội')}>{$t('Search for Khánh Hội')}</button
        >
      </div>
    </li>

    <li class="how-step is-text">
      <div class="how-text">
        <h3 class="how-title">{$t('Check')}</h3>
        <p class="feature-description">
          {$t(
            'A machine proposes and a person decides. A check counts only if it could have failed: a reviewer who only agrees with the machine, or a second map copied from the first, proves nothing. Not every tool records who decided yet, and how often the checks are right is not measured yet. Both come next.'
          )}
        </p>
        <a href="/about" class="text-link">{$t('What is done and what is not')}</a>
      </div>
    </li>
  </ol>
</section>

<style>
  .how-head {
    max-width: 62ch;
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
  }

  .how-steps {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 3rem;
    counter-reset: step;
  }

  /* The picture takes the wider track, and every second step flips sides so the
     column reads as a zigzag rather than four copies of one row. */
  .how-step {
    display: grid;
    grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
    align-items: center;
    gap: 1.5rem 3rem;
    counter-increment: step;
  }

  .how-step:nth-child(even) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.2fr);
  }

  .how-step:nth-child(even) .how-shot {
    order: 2;
  }

  /* A step with no picture: one column, kept to a reading width. */
  .how-step.is-text {
    grid-template-columns: minmax(0, 62ch);
  }

  /* 3:2 whatever the shot's own size, so the section's height is known before
     any image arrives. */
  .how-shot {
    display: block;
    width: 100%;
    height: auto;
    aspect-ratio: 3 / 2;
    object-fit: cover;
    border: var(--border-thick);
    border-radius: var(--radius-md);
    background: var(--color-bg);
  }

  .how-text {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0.75rem;
  }

  /* The step's number, from the counter, so the list needs no markup for it. */
  .how-text::before {
    content: counter(step);
    display: grid;
    place-items: center;
    width: 2rem;
    height: 2rem;
    border: var(--border-thin);
    border-radius: var(--radius-pill);
    font-family: var(--font-family-display);
    font-size: 0.9rem;
    font-weight: 800;
  }

  .how-title {
    margin: 0;
    font-family: var(--font-family-display);
    font-size: clamp(1.3rem, 2.4vw, 1.6rem);
    font-weight: 800;
    line-height: 1.2;
  }

  /* A button that looks like the link beside it: `.text-link` supplies the
     type and the underline; this takes off what a button brings. */
  .how-link {
    padding: 0;
    border: 0;
    background: none;
    cursor: pointer;
  }

  @media (max-width: 800px) {
    .how-steps {
      gap: 2.5rem;
    }

    /* One column, picture first — also for the flipped steps. */
    .how-step,
    .how-step:nth-child(even) {
      grid-template-columns: minmax(0, 1fr);
    }

    .how-step:nth-child(even) .how-shot {
      order: 0;
    }
  }
</style>
