<!--
  StoryReviewPanel.svelte — the stories half of the moderation queue.

  Same contract as the footprint queue: list what is waiting, decide, move on.
  Approving is what makes a story publicly visible (mig 059); "send back"
  returns it to the author as a draft.
-->
<script lang="ts">
  import { onMount } from 'svelte';

  type StoryRow = {
    id: string;
    title: string;
    description: string | null;
    mode: string;
    status: string;
    point_count: number;
    updated_at: string;
  };

  let stories: StoryRow[] = [];
  let loading = true;
  let error = '';
  let busyId: string | null = null;

  async function load() {
    loading = true;
    error = '';
    try {
      const res = await fetch('/api/admin/stories?status=submitted');
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).message ?? res.statusText);
      stories = await res.json();
    } catch (e: any) {
      error = e.message;
    } finally {
      loading = false;
    }
  }

  async function decide(id: string, status: 'approved' | 'rejected' | 'draft') {
    busyId = id;
    try {
      const res = await fetch('/api/admin/stories', {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, status }),
      });
      if (!res.ok) throw new Error((await res.json().catch(() => ({}))).message ?? res.statusText);
      stories = stories.filter((s) => s.id !== id);
    } catch (e: any) {
      error = e.message;
    } finally {
      busyId = null;
    }
  }

  onMount(load);
</script>

{#if loading}
  <p class="empty-state is-block">Loading stories…</p>
{:else if error}
  <p class="empty-state is-block error">{error}</p>
{:else if stories.length === 0}
  <p class="empty-state is-block">Queue's clear — no stories waiting on review.</p>
{:else}
  <ul class="story-list">
    {#each stories as story (story.id)}
      <li class="story-row">
        <div class="story-meta">
          <a class="story-title" href={`/trip/${story.id}`} target="_blank">{story.title}</a>
          <span class="story-sub">
            {story.point_count} point{story.point_count === 1 ? '' : 's'} · {story.mode} · updated
            {new Date(story.updated_at).toLocaleDateString('en-GB')}
          </span>
          {#if story.description}
            <p class="story-desc">{story.description}</p>
          {/if}
        </div>
        <div class="story-actions">
          <button
            class="btn is-sm"
            disabled={busyId === story.id}
            on:click={() => decide(story.id, 'approved')}
          >
            Approve
          </button>
          <button
            class="btn is-sm"
            disabled={busyId === story.id}
            on:click={() => decide(story.id, 'draft')}
          >
            Send back
          </button>
          <button
            class="btn is-sm is-danger"
            disabled={busyId === story.id}
            on:click={() => decide(story.id, 'rejected')}
          >
            Reject
          </button>
        </div>
      </li>
    {/each}
  </ul>
{/if}

<style>
  .story-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }

  .story-row {
    display: flex;
    gap: var(--space-4);
    align-items: flex-start;
    justify-content: space-between;
    padding: var(--space-4);
    border: var(--border-hair);
    border-radius: var(--radius);
    background: var(--color-white);
  }

  .story-meta {
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
    min-width: 0;
  }

  .story-title {
    font-weight: 700;
    color: var(--color-text);
  }

  .story-sub {
    font-size: var(--text-sm);
    color: var(--color-gray-500);
  }

  .story-desc {
    margin: var(--space-1) 0 0;
    font-size: var(--text-sm);
    color: var(--color-text);
  }

  .story-actions {
    display: flex;
    gap: var(--space-2);
    flex-shrink: 0;
  }
</style>
