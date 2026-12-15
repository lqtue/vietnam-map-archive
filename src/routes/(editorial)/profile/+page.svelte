<script lang="ts">
  import { t, locale, setLocale } from '$lib/core/i18n';
  import { onMount } from 'svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import LoadError from '$lib/ui/LoadError.svelte';
  import MfaPanel from '$lib/features/account/MfaPanel.svelte';
  import type { PageData } from './$types';
  import '$styles/pages/profile.css';

  export let data: PageData;
  const { supabase } = getSupabaseContext();

  // From this page's own load, which redirects when there is no session — so
  // this is the getUser()-validated user and it cannot be null.
  const user = data.user;
  const avatarUrl = user.user_metadata?.avatar_url;
  const displayName = user.user_metadata?.full_name || user.email;
  const initials = displayName
    ? displayName
        .split(' ')
        .map((n: string) => n[0])
        .slice(0, 2)
        .join('')
        .toUpperCase()
    : '?';

  const role = data.role;
  const isStaff = role === 'admin' || role === 'mod';
  let stats = { pins: 0, traces: 0, reviews: 0 };
  let loading = true;
  // No reload: `t` is a derived store, so every string on screen re-renders
  // the moment the locale changes.
  function toggleLanguage() {
    setLocale($locale === 'vi' ? 'en' : 'vi');
  }

  let statsFailed = false;

  async function loadStats() {
    loading = true;
    statsFailed = false;
    try {
      const [pinsRes, tracesRes] = await Promise.all([
        supabase
          .from('label_pins')
          .select('*', { count: 'exact', head: true })
          .eq('user_id', user.id),
        supabase
          .from('footprints')
          .select('*', { count: 'exact', head: true })
          .eq('user_id', user.id),
      ]);
      // supabase-js reports a failed query in `.error`; it does not throw.
      if (pinsRes.error || tracesRes.error) throw pinsRes.error ?? tracesRes.error;

      stats = {
        pins: pinsRes.count || 0,
        traces: tracesRes.count || 0,
        reviews: 0,
      };
    } catch (e) {
      console.error('Failed to load profile stats:', e);
      statsFailed = true;
    } finally {
      loading = false;
    }
  }

  onMount(loadStats);

  async function handleSignOut() {
    await supabase.auth.signOut();
    window.location.href = '/';
  }
</script>

<svelte:head>
  <title>Your profile — Vietnam Map Archive</title>
  <meta name="robots" content="noindex" />
</svelte:head>

<div class="page profile-page">
  <main class="editorial-main spread">
    <header class="spread-head profile-header">
      <div class="profile-info">
        <h1 class="page-title">{displayName}</h1>
        <p class="profile-email">{user.email}</p>
      </div>
      <div class="avatar-large">
        {#if avatarUrl}
          <img src={avatarUrl} alt="" />
        {:else}
          <span>{initials}</span>
        {/if}
      </div>
      <button class="btn" on:click={handleSignOut}>{$t('Sign out')}</button>
    </header>

    <nav class="spread-rail" aria-label={$t('Your profile')}>
      <ul class="rail-list">
        <li><a href="#contributions">{$t('Your contributions')}</a></li>
        <li><a href="#language">{$t('Language')}</a></li>
        {#if isStaff}
          <li><a href="#security">{$t('Security')}</a></li>
          <li><a href="#staff">{$t('Staff tools')}</a></li>
        {/if}
      </ul>
    </nav>

    <div class="spread-body">
      <section id="contributions">
        <h2>{$t('Your contributions')}</h2>
        {#if loading}
          <p class="profile-quiet">{$t('Counting…')}</p>
        {:else if statsFailed}
          <LoadError message={$t('Could not load your contributions.')} on:retry={loadStats} />
        {:else}
          <div class="stats-grid">
            <div class="stat-tile">
              <span class="value">{stats.pins}</span>
              <span class="label">{$t('Pins placed')}</span>
            </div>
            <div class="stat-tile">
              <span class="value">{stats.traces}</span>
              <span class="label">{$t('Buildings traced')}</span>
            </div>
          </div>
        {/if}
      </section>

      <section id="language">
        <h2>{$t('Language')}</h2>
        <div class="setting-item">
          <p>{$t('Switch between English and Tiếng Việt — translation is beta')}</p>
          <button class="btn" on:click={toggleLanguage}>
            {$locale === 'vi' ? 'English' : 'Tiếng Việt'}
          </button>
        </div>
      </section>

      {#if isStaff}
        <MfaPanel />

        <section id="staff">
          <h2>{$t('Staff tools')}</h2>
          <p class="profile-quiet">
            {$t(
              'Pages only staff can open. Start at System status — it says what the archive holds and what is currently blocked.'
            )}
          </p>
          <div class="staff-links">
            <a class="btn" href="/admin?tab=status">System status</a>
            <a class="btn" href="/screens">{$t('Design system')}</a>
            <a class="btn" href="/scan?mode=shapes&amp;tab=validate">{$t('Review queue')}</a>
            <a class="btn" href="/admin?tab=scout">Scout review</a>
            <a class="btn" href="/admin?tab=bulk">Bulk upload</a>
          </div>
        </section>
      {/if}
    </div>
  </main>
</div>
