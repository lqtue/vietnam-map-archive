<script lang="ts">
  import { onMount } from 'svelte';

  import NavBar from '$lib/ui/NavBar.svelte';
  import { page } from '$app/stores';
  import EditorialFooter from '$lib/ui/EditorialFooter.svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { fetchUserRole } from '$lib/data/supabase/role';

  const { supabase, liveSession } = getSupabaseContext();

  // NavBar needs the role to decide whether to offer the staff rows, and ui/
  // may not import data/. Resolved here, once per editorial page. null until it
  // lands, which is the safe direction — a row appears late rather than early.
  let role: string | null = null;

  /** Pages under these routes take the Swiss style (`src/styles/swiss.css`). */
  const SWISS_PREFIXES = [
    '/(editorial)/about',
    '/(editorial)/blog',
    '/(editorial)/changelog',
    '/(editorial)/research',
    '/(editorial)/catalog',
    '/(editorial)/contribute',
  ];
  $: id = $page.route.id ?? '';
  $: swiss = id === '/(editorial)' || SWISS_PREFIXES.some((p) => id.startsWith(p));

  // From the browser's own session (`liveSession`), not the server's: the front
  // page is prerendered with none. Follows a sign-in or out while the nav stays.
  let mounted = false;
  onMount(() => {
    mounted = true;
  });
  $: userId = $liveSession?.user?.id ?? null;
  $: if (mounted) loadRole(userId);

  async function loadRole(id: string | null) {
    role = null;
    if (!id) return;
    const found = await fetchUserRole(supabase, id);
    if (id === userId) role = found;
  }
</script>

<div class:swiss style:display="contents">
  <NavBar session={$liveSession} {role} />
  <slot />
  <EditorialFooter />
</div>
