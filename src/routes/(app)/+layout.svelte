<script lang="ts">
  import NavBar from '$lib/ui/NavBar.svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';

  // The browser's session: server data is not trusted past a prerendered page.
  const { liveSession } = getSupabaseContext();
</script>

<NavBar session={$liveSession} />
<slot />
