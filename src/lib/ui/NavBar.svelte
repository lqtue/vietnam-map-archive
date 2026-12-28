<!--
  NavBar.svelte — Shared top navigation for editorial pages.

  Two tiers. The bar is Maps · Research · Tools · Blog · About. Maps and Tools
  are menus; every tool sits behind Tools, which is also where the staff pages
  appear once a role is known. A tool is something you go and do; putting
  eight of them in the bar made the bar the tool.

  Maps ▾:   All maps /catalog | Institutions | Map viewer /explore

  Tools ▾:  Story Builder /explore?mode=story | Studio /explore?mode=studio
            ── Contribute /contribute | Georeference /contribute/georef
               Prepare a sheet /scan?mode=prepare | Check the text /scan?mode=text
               Shapes /scan?mode=shapes
            ── Admin /admin (mod)
               Design system /screens (admin)
            ── All pages /directory

  "Inspect a scan" came out in Sept 2026: /catalog/[id] shows the tiled scan
  itself now, so the catalog is that door. /scan keeps only the staff modes,
  which is why it is still in `activeTools` below.

  `role` gates the staff rows the same way the pages do — hidden rather than
  shown and then refused. It arrives from the (editorial) layout, because ui/
  may not import from data/ (layering rule).

  The search button opens the app-wide command palette (⌘K). NavBar is in `ui`,
  which may not import `features`, so it only flips the store in core/utils —
  the palette itself is mounted by the root layout.

  Mobile (<=640px): hamburger → bottom-anchored drawer with flat link list.

  Styles use editorial.css globals (.top-nav, .nav-logo, .nav-links, .nav-link) and `.btn`.
  Dropdown + drawer styles live here (scoped).
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { onMount } from 'svelte';

  import type { ClientSession } from '$lib/data/supabase/context';

  import NavDropdown from './NavDropdown.svelte';
  import { page } from '$app/stores';
  import { openPalette, pageOwnsSearch } from '$lib/core/utils/commandPalette';
  import { measurementOffered, reopenMeasurementChoices } from '$lib/core/utils/measurementChoices';
  import { theme, setTheme, nextTheme, themeLabel } from '$lib/core/utils/theme';
  import ThemeGlyph from './ThemeGlyph.svelte';

  // ui/ is domain-free (layering rule): the layout that mounts NavBar passes
  // the session and the resolved role in.
  export let session: ClientSession | null = null;
  export let role: string | null = null;

  let drawerOpen = false;
  /** ⌘K on a Mac, Ctrl K everywhere else. Corrected after hydration, not at
      init: a server-rendered text node is reused as it stands. */
  let paletteKey = '⌘K';

  /**
   * Two things the front page does better than the bar does, so the bar stops
   * doing them there:
   *
   * `$pageOwnsSearch` — the hero carries the same field this button opens.
   * While that field is on screen there is no reason to offer a second one;
   * the moment it scrolls away this takes the job back.
   *
   * `quietCta` — "Open the map" is the only red thing on the front page, which
   * means the loudest element on screen is chrome rather than content, and it
   * outranks both the wordmark and the title. The hero *is* the map, and its
   * slider is the gesture the page exists to show. Everywhere else the red is
   * right: the reader is reading, and the map is the thing to go and do.
   */
  $: isHome = $page.url.pathname === '/';
  $: quietCta = isHome;
  /* On the map already: the button would point at the page you are on (owner, 13 Dec). */
  $: onMap = $page.url.pathname.startsWith('/explore');

  function closeDrawer() {
    drawerOpen = false;
  }

  function handleDrawerKey(e: KeyboardEvent) {
    if (e.key === 'Escape') closeDrawer();
  }

  onMount(() => {
    if (!/mac/i.test(navigator.platform ?? '')) paletteKey = 'Ctrl K';
    // app.html already put the attribute on <html>; this only re-syncs the
    // store with what it wrote, in case this is a fresh document.
    setTheme($theme);
    document.addEventListener('keydown', handleDrawerKey);
    return () => {
      document.removeEventListener('keydown', handleDrawerKey);
    };
  });

  $: path = $page.url.pathname;
  // One page lights one nav item. The old rules overlapped on /explore, so
  // Maps and Tools both looked active there.
  $: inToolMode = path.startsWith('/explore') && /mode=(story|studio)/.test($page.url.search);
  $: activeMaps = path.startsWith('/catalog') || (path.startsWith('/explore') && !inToolMode);
  $: activeResearch = path.startsWith('/research');
  $: activeAbout = path.startsWith('/about');
  $: activeBlog = path.startsWith('/blog');
  $: activeTools =
    inToolMode ||
    ['/scan', '/contribute', '/admin', '/screens', '/directory'].some((p) => path.startsWith(p));

  /* One link, in the menus only: a mail to the project address with the page the
     reader was on, so a report says where it came from. */
  $: reportHref = `mailto:vietnamma.project@gmail.com?subject=${encodeURIComponent(
    'Problem on maparchive.vn'
  )}&body=${encodeURIComponent(`Page: ${$page.url.href}\n\nWhat went wrong:\n`)}`;

  $: isStaff = role === 'admin' || role === 'mod';

  $: avatarUrl = session?.user?.user_metadata?.avatar_url as string | undefined;
  $: displayName =
    (session?.user?.user_metadata?.full_name as string | undefined) ?? session?.user?.email ?? '';
  $: initials = displayName
    ? displayName
        .split(' ')
        .map((n: string) => n[0])
        .slice(0, 2)
        .join('')
        .toUpperCase()
    : '?';
</script>

<!-- ─── Main nav bar ─────────────────────────────────────────────── -->
<nav class="top-nav">
  <a href="/" class="nav-logo">VMA</a>

  <!-- Desktop links: what you read stays in the bar -->
  <div class="nav-links">
    <NavDropdown label={$t('Maps')} active={activeMaps}>
      <a href="/explore" class="dropdown-item" on:click={closeDrawer}>{$t('Open the map')}</a>
      <a href="/catalog" class="dropdown-item" on:click={closeDrawer}>{$t('Catalogue')}</a>
      <a href="/catalog/institutions" class="dropdown-item" on:click={closeDrawer}
        >{$t('Institutions')}</a
      >
      <a href="/projects/nguyen-hue-canal/" class="dropdown-item" on:click={closeDrawer}
        >{$t('Saigon in 3D')}</a
      >
    </NavDropdown>
    <a href="/research" class="nav-link" class:active={activeResearch}>{$t('Research')}</a>

    <NavDropdown label={$t('Tools')} active={activeTools}>
      <a href="/explore?mode=story" class="dropdown-item" on:click={closeDrawer}
        >{$t('Story Builder')}</a
      >
      <a href="/explore?mode=studio" class="dropdown-item" on:click={closeDrawer}>Studio</a>

      <span class="dropdown-rule" role="separator"></span>
      <a href="/contribute" class="dropdown-item" on:click={closeDrawer}>{$t('Help the archive')}</a
      >

      {#if isStaff}
        <span class="dropdown-rule" role="separator"></span>
        <a href="/scan?mode=shapes&amp;tab=validate" class="dropdown-item" on:click={closeDrawer}>
          {$t('Review queue')}
        </a>
        <a href="/scan?mode=legend" class="dropdown-item" on:click={closeDrawer}
          >{$t('Place the legend')}</a
        >
        <a href="/admin?tab=status" class="dropdown-item" on:click={closeDrawer}
          >{$t('Admin console')}</a
        >
        {#if role === 'admin'}
          <a href="/screens" class="dropdown-item" on:click={closeDrawer}>{$t('Design system')}</a>
        {/if}
      {/if}

      <span class="dropdown-rule" role="separator"></span>
      <a href="/directory" class="dropdown-item is-quiet" on:click={closeDrawer}>All pages</a>
      <a href={reportHref} class="dropdown-item is-quiet">{$t('Report a problem')}</a>
      {#if $measurementOffered}
        <button type="button" class="dropdown-item is-quiet" on:click={reopenMeasurementChoices}
          >{$t('Analytics choices')}</button
        >
      {/if}
    </NavDropdown>

    <a href="/blog" class="nav-link" class:active={activeBlog}>{$t('Blog')}</a>
    <a href="/about" class="nav-link" class:active={activeAbout}>{$t('About')}</a>
  </div>

  <!-- Auth + utils -->
  <div class="nav-auth">
    <button
      type="button"
      class="nav-search"
      class:is-hidden={$pageOwnsSearch}
      on:click={openPalette}
      title="Search ({paletteKey})"
      tabindex={$pageOwnsSearch ? -1 : 0}
      aria-hidden={$pageOwnsSearch}
    >
      <svg
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
        stroke-linecap="round"
        aria-hidden="true"
      >
        <circle cx="11" cy="11" r="7" /><path d="m20 20-3.2-3.2" />
      </svg>
      <span class="nav-search-label">{$t('Search')}</span>
      <kbd class="nav-search-kbd">{paletteKey}</kbd>
    </button>
    <button
      type="button"
      class="nav-theme nav-utility"
      on:click={() => setTheme(nextTheme($theme))}
      title={themeLabel($theme)}
      aria-label={themeLabel($theme)}
    >
      <ThemeGlyph theme={$theme} />
    </button>
    <!-- The one action the whole site is for. It is inside `Tools ▾` as well,
         but a menu is somewhere to look and this is somewhere to click. -->
    {#if !onMap}
      <a href="/explore" class="chip nav-cta" class:is-quiet={quietCta}>{$t('Open the map')}</a>
    {/if}
    {#if session}
      <a href="/profile" class="avatar-pill nav-utility" title={$t('Your profile')}>
        {#if avatarUrl}
          <img src={avatarUrl} alt={displayName} class="avatar-img" />
        {:else}
          <span class="avatar-initials">{initials}</span>
        {/if}
      </a>
    {:else}
      <!-- Ghost, not another outlined pill: with the front page's CTA quiet the
           two sat side by side as twins and neither read as the action. Signing
           in is a utility — it belongs with the theme toggle, not with "open
           the map". -->
      <a href="/login" class="btn is-ghost signin-link nav-utility">{$t('Sign in')}</a>
    {/if}
  </div>

  <!-- Hamburger (mobile only) -->
  <button
    class="hamburger"
    type="button"
    aria-label={$t('Open menu')}
    aria-expanded={drawerOpen}
    on:click={() => (drawerOpen = !drawerOpen)}
  >
    <span></span><span></span><span></span>
  </button>
</nav>

<!-- ─── Mobile drawer ────────────────────────────────────────────── -->
{#if drawerOpen}
  <div class="drawer-overlay" role="presentation" on:click={closeDrawer}></div>
  <div class="drawer" role="dialog" aria-modal="true" aria-label={$t('Navigation')}>
    <div class="drawer-header">
      <span class="nav-logo">VMA</span>
      <button
        class="drawer-close"
        type="button"
        aria-label={$t('Close menu')}
        on:click={closeDrawer}
      >
        <svg
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2.5"
          stroke-linecap="round"
        >
          <path d="M18 6L6 18M6 6l12 12" />
        </svg>
      </button>
    </div>

    <div class="drawer-top">
      <!-- First, so nobody scrolls for them (owner, 13 Dec): sign-in as plain text,
           the theme as its glyph alone. -->
      {#if session}
        <a href="/profile" class="drawer-text" on:click={closeDrawer}>{$t('Your profile')}</a>
      {:else}
        <a href="/login" class="drawer-text" on:click={closeDrawer}>{$t('Sign in')}</a>
      {/if}
      <button
        type="button"
        class="drawer-icon"
        on:click={() => setTheme(nextTheme($theme))}
        title={themeLabel($theme)}
        aria-label={themeLabel($theme)}
      >
        <ThemeGlyph theme={$theme} />
      </button>
    </div>

    <!-- Four groups, one line each in the head (owner, 13 Dec: the menu ran to 17 rows).
         The contribution tasks are all on "Where to start". -->
    <nav class="drawer-nav">
      <p class="drawer-section-label">{$t('Maps')}</p>
      <a href="/explore" class="drawer-link" on:click={closeDrawer}>{$t('Open the map')}</a>
      <a href="/catalog" class="drawer-link" on:click={closeDrawer}>{$t('Catalogue')}</a>
      <a href="/catalog/institutions" class="drawer-link" on:click={closeDrawer}
        >{$t('Institutions')}</a
      >
      <a href="/projects/nguyen-hue-canal/" class="drawer-link" on:click={closeDrawer}
        >{$t('Saigon in 3D')}</a
      >

      <p class="drawer-section-label">{$t('Read')}</p>
      <a href="/research" class="drawer-link" on:click={closeDrawer}>{$t('Research')}</a>
      <a href="/blog" class="drawer-link" on:click={closeDrawer}>{$t('Blog')}</a>
      <a href="/about" class="drawer-link" on:click={closeDrawer}>{$t('About')}</a>

      <p class="drawer-section-label">{$t('Make')}</p>
      <a href="/explore?mode=story" class="drawer-link" on:click={closeDrawer}
        >{$t('Story Builder')}</a
      >
      <a href="/explore?mode=studio" class="drawer-link" on:click={closeDrawer}>Studio</a>

      <p class="drawer-section-label">{$t('Help the archive')}</p>
      <a href="/contribute" class="drawer-link" on:click={closeDrawer}>{$t('Where to start')}</a>

      {#if isStaff}
        <p class="drawer-section-label">{$t('Staff')}</p>
        <a href="/scan?mode=shapes&amp;tab=validate" class="drawer-link" on:click={closeDrawer}>
          {$t('Review queue')}
        </a>
        <a href="/scan?mode=legend" class="drawer-link" on:click={closeDrawer}
          >{$t('Place the legend')}</a
        >
        <a href="/admin?tab=status" class="drawer-link" on:click={closeDrawer}
          >{$t('Admin console')}</a
        >
        {#if role === 'admin'}
          <a href="/screens" class="drawer-link" on:click={closeDrawer}>{$t('Design system')}</a>
        {/if}
      {/if}

      <div class="drawer-foot">
        <a href="/directory" class="drawer-quiet" on:click={closeDrawer}>{$t('All pages')}</a>
        <a href={reportHref} class="drawer-quiet" on:click={closeDrawer}>{$t('Report a problem')}</a
        >
        {#if $measurementOffered}
          <button
            type="button"
            class="drawer-quiet"
            on:click={() => {
              closeDrawer();
              reopenMeasurementChoices();
            }}>{$t('Analytics choices')}</button
          >
        {/if}
      </div>
    </nav>
  </div>
{/if}

<style>
  /* Search opener. Reads as a field on desktop so people look for it there,
     and collapses to the icon before the nav links start wrapping. */
  /* Not `display: none`: the bar would reflow as the reader scrolled past the
     hero field and everything to its left would jump. It keeps its box and
     stops being visible or reachable. */
  .nav-search.is-hidden {
    opacity: 0;
    pointer-events: none;
  }

  .nav-search {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.35rem 0.6rem;
    background: var(--color-bg);
    border: var(--border-hair);
    border-radius: var(--radius);
    font-family: var(--font-family-base);
    font-size: 0.8rem;
    color: var(--color-text);
    cursor: pointer;
    opacity: 0.75;
    transition:
      opacity 0.1s,
      background-color 0.1s;
  }
  /* Hover is the nav links' tint, not yellow (owner, 13 Dec), and only where hover is
     real: a tap on a phone left it lit. */
  @media (hover: hover) {
    .nav-search:hover {
      opacity: 1;
      background: color-mix(in srgb, var(--color-text) 7%, var(--color-bg));
    }
  }
  .nav-search-label {
    padding-right: 0.15rem;
  }
  .nav-search-kbd {
    font-family: var(--font-family-display);
    font-size: 0.62rem;
    font-weight: var(--font-bold);
    padding: 0.05rem 0.28rem;
    border: 1.5px solid currentColor;
    border-radius: var(--radius);
    opacity: 0.6;
  }
  @media (max-width: 900px) {
    .nav-search-label,
    .nav-search-kbd {
      display: none;
    }
    /* Phone: search and theme are the same 40px round buttons, a finger's size. */
    .nav-search {
      width: 2.125rem;
      height: 2.125rem;
      padding: 0;
      justify-content: center;
      opacity: 1;
    }
    .nav-search svg {
      width: 16px;
      height: 16px;
    }
    .signin-link {
      padding: 0.35rem 0.5rem;
    }
  }

  /* Divider between the groups inside Tools. */
  .dropdown-rule {
    display: block;
    height: 1px;
    background: var(--color-gray-300);
    margin: 0.35rem 0.35rem;
  }

  /* Theme toggle: light ⇄ dark. Same weight as the search opener so
     the two read as one cluster of utilities. */
  .nav-theme {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 2rem;
    height: 2rem;
    flex-shrink: 0;
    background: var(--color-bg);
    border: var(--border-hair);
    border-radius: var(--radius);
    color: var(--color-text);
    cursor: pointer;
    opacity: 0.75;
    transition:
      opacity 0.1s,
      background-color 0.1s;
  }
  @media (max-width: 900px) {
    .nav-theme {
      width: 2.5rem;
      height: 2.5rem;
      opacity: 1;
    }
  }
  @media (hover: hover) {
    .nav-theme:hover {
      opacity: 1;
      background: color-mix(in srgb, var(--color-text) 7%, var(--color-bg));
    }
  }

  /* The way out of the menu, not another tool. */
  .dropdown-item.is-quiet {
    color: var(--color-gray-500);
    font-size: 0.8rem;
  }

  button.dropdown-item {
    width: 100%;
    text-align: left;
    background: none;
    cursor: pointer;
  }

  /* ── Dropdown item (inside NavDropdown panel) ── */
  .dropdown-item {
    display: block;
    padding: 0.6rem 0.875rem;
    font-family: var(--font-family-display);
    font-weight: var(--font-bold);
    font-size: 0.875rem;
    text-decoration: none;
    color: var(--color-text);
    border-radius: var(--radius);
    border: 2px solid transparent;
    transition:
      background 0.12s,
      border-color 0.12s;
  }
  .dropdown-item:hover {
    background: color-mix(in srgb, var(--color-text) 7%, transparent);
  }

  /* ── Auth controls ── */
  /* `.is-ghost` supplies the face; only the link reset is local. */
  .signin-link {
    text-decoration: none;
  }

  .avatar-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 2rem;
    height: 2rem;
    border-radius: 50%;
    border: var(--border-hair);
    overflow: hidden;
    transition:
      transform 0.1s,
      box-shadow 0.1s;
    flex-shrink: 0;
  }
  .avatar-pill:hover {
    transform: translate(-2px, -2px);
  }
  .avatar-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .avatar-initials {
    font-family: var(--font-family-display);
    font-weight: var(--font-bold);
    font-size: 0.7rem;
    color: var(--color-text);
    background: color-mix(in srgb, var(--color-text) 7%, var(--color-white));
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  /* ── Hamburger (mobile only) ── */
  .hamburger {
    display: none;
    flex-direction: column;
    gap: 4px;
    background: none;
    border: var(--border-hair);
    border-radius: var(--radius);
    padding: 6px 8px;
    cursor: pointer;
  }
  .hamburger span {
    display: block;
    width: 18px;
    height: 2px;
    background: var(--color-text);
    border-radius: var(--radius);
  }

  /* ── Mobile drawer ── */
  .drawer-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.4);
    z-index: 299;
  }
  .drawer {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: var(--color-white);
    border-top: var(--border-hair);
    border-radius: var(--radius) var(--radius) 0 0;
    z-index: 300;
    padding: 0 1.25rem 2rem;
    max-height: 85vh;
    overflow-y: auto;
  }
  .drawer-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 1rem 0 0.5rem;
  }
  .drawer-close {
    background: none;
    border: var(--border-hair);
    border-radius: var(--radius);
    padding: 4px;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--color-text);
  }
  .drawer-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding: 0.25rem 0 0.5rem;
    border-bottom: var(--border-hair);
  }
  /* The menu's type, four steps and no more (owner, 13 Dec):
       1. a place to go   .drawer-link           display, bold,     --text-base
       2. you             .drawer-text           base,    semibold, --text-sm, accent
       3. a group's name  .drawer-section-label  display, extrabold, --text-xs, caps, muted
       4. the small print .drawer-quiet          base,    normal,   --text-xs, muted */
  .drawer-text {
    font-family: var(--font-family-base);
    font-weight: var(--font-semibold);
    font-size: var(--text-sm);
    color: var(--color-primary);
    text-decoration: none;
  }
  .drawer-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 2.5rem;
    height: 2.5rem;
    padding: 0;
    background: none;
    color: var(--color-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    cursor: pointer;
  }
  .drawer-nav {
    display: flex;
    flex-direction: column;
  }
  .drawer-section-label {
    font-family: var(--font-family-display);
    font-weight: var(--font-extrabold);
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--color-gray-500);
    margin: 0.9rem 0 0.15rem;
    padding: 0;
  }
  .drawer-link {
    display: block;
    padding: 0.45rem 0;
    font-family: var(--font-family-display);
    font-weight: var(--font-bold);
    font-size: var(--text-base);
    text-decoration: none;
    color: var(--color-text);
  }
  .drawer-foot {
    display: flex;
    gap: 1rem;
    margin-top: 1rem;
    padding-top: 0.75rem;
    border-top: var(--border-hair);
  }
  .drawer-quiet {
    padding: 0;
    background: none;
    border: none;
    font: inherit;
    font-family: var(--font-family-base);
    font-weight: var(--font-normal);
    font-size: var(--text-xs);
    color: var(--color-gray-500);
    text-decoration: none;
    cursor: pointer;
  }

  /* ── Responsive ── */
  @media (max-width: 640px) {
    .hamburger {
      display: flex;
    }
    /* VMA · search · ☰: theme, sign-in and the profile move into the menu. */
    .nav-utility {
      display: none;
    }
    /* ☰ wears the search button's face: same size, paper, hairline, no shadow. */
    .hamburger {
      box-sizing: border-box;
      width: 2.125rem;
      height: 2.125rem;
      padding: 0;
      align-items: center;
      justify-content: center;
      background: var(--color-bg);
      border-radius: var(--radius);
      box-shadow: none;
    }
  }
</style>
