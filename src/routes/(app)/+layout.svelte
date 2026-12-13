<script lang="ts">
  import NavBar from '$lib/ui/NavBar.svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';

  // The browser's session: server data is not trusted past a prerendered page.
  const { liveSession } = getSupabaseContext();
</script>

<!-- The bar is the same component as on the reader pages, so it takes the same
     Swiss face (`src/styles/swiss.css`): without the class its tokens fell back
     to the plate style, and "Maps" on /explore was a round yellow pill while on
     /catalog it was plain text. Only the bar sits under it; the map and the
     tool panels keep the plate style, as `swiss.css` says they should. -->
<div class="swiss" style:display="contents">
  <NavBar session={$liveSession} />
</div>
<slot />
