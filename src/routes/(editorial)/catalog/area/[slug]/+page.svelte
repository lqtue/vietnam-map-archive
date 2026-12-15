<script lang="ts">
  import PageHero from '$lib/ui/PageHero.svelte';
  import { locale } from '$lib/core/i18n';
  import { atWidth, stepDown } from '$lib/core/iiif/thumbUrl';
  import type { PageData } from './$types';

  export let data: PageData;
  $: copy = data.area[$locale];
  $: vietnamese = $locale === 'vi';
  $: years = data.maps.flatMap((map) => (map.year == null ? [] : [map.year]));
  $: span = years.length ? [...new Set([Math.min(...years), Math.max(...years)])].join('–') : '';
  $: description = vietnamese
    ? `${data.maps.length} bản đồ lịch sử về ${copy.label}${span ? `, ${span}` : ''}. Xem bản quét, niên đại và nguồn lưu giữ tại Vietnam Map Archive.`
    : `${data.maps.length} historical maps covering ${copy.label}${span ? `, ${span}` : ''}. View scans, dates and source institutions in Vietnam Map Archive.`;
  /* What the title block says: how many sheets and over what years. The full
     sentence stays in the meta description. */
  $: summary = vietnamese
    ? `${data.maps.length} bản đồ${span ? ` · ${span}` : ''}`
    : `${data.maps.length} maps${span ? ` · ${span}` : ''}`;
</script>

<svelte:head>
  <title>{copy.title} — Vietnam Map Archive</title>
  <meta name="description" content={description} />
  <meta property="og:title" content={copy.title} />
  <meta property="og:description" content={description} />
</svelte:head>

<div class="page">
  <!-- Short title block, then the maps: a reader from a search result came for
       the list. The intro and the note on how areas are drawn follow it, still
       in the page for the crawler. -->
  <PageHero sub={summary} compact>
    <svelte:fragment slot="title">{copy.title}</svelte:fragment>
  </PageHero>
  <main class="editorial-main area">
    <div class="list-head">
      <h2>{vietnamese ? 'Bản đồ theo trình tự thời gian' : 'Maps in chronological order'}</h2>
      <a
        class="btn is-sm"
        href={`${vietnamese ? '/vi' : ''}/catalog?${
          'region' in data.area
            ? `region=${data.area.region}`
            : `area=${encodeURIComponent(data.area.name)}`
        }`}>{vietnamese ? 'Tìm kiếm và lọc' : 'Search and filter'}</a
      >
    </div>
    <ul id="area-maps">
      {#each data.maps as map (map.id)}
        <li>
          {#if map.thumbnail}
            <a
              class="preview"
              href={`/catalog/${map.slug}`}
              aria-label={map.name || (vietnamese ? 'Mở bản đồ' : 'Open map')}
            >
              <img
                src={atWidth(map.thumbnail, 200)}
                alt={map.name || ''}
                loading="lazy"
                width="120"
                height="90"
                on:error={(event) => stepDown(event, map.thumbnail ?? undefined)}
              />
            </a>
          {/if}
          <div class="map-record">
            <span class="year"
              >{map.date_label ?? map.year ?? (vietnamese ? 'Chưa rõ niên đại' : 'Undated')}</span
            >
            <a href={`/catalog/${map.slug}`}>
              <strong>{map.name || (vietnamese ? 'Chưa có nhan đề' : 'Untitled')}</strong>
            </a>
            {#if map.collection}<span class="meta">{map.collection}</span>{/if}
            {#if map.holding_institution}<span class="meta">{map.holding_institution}</span>{/if}
          </div>
        </li>
      {/each}
    </ul>
    <section class="about-area">
      <p>{copy.intro}</p>
      <p>
        {#if 'region' in data.area}
          {vietnamese
            ? `Danh sách gồm các bản đồ có ít nhất 5% diện tích nằm trong một tỉnh của ${copy.label}, theo ranh giới tỉnh hiện nay (geoBoundaries). Nhiều tờ cũng bao phủ Việt Nam hoặc nước láng giềng khác; cách phân nhóm này không có nghĩa tên gọi hoặc ranh giới đó xuất hiện trên bản đồ gốc.`
            : `This collection includes maps with at least 5% of their area inside a province of ${copy.label}, using present-day province boundaries (geoBoundaries). Many sheets also cover Vietnam or another neighbour; this grouping does not imply that these names or boundaries appeared on the original map.`}
        {:else}
          {vietnamese
            ? `Danh sách gồm các bản đồ có phạm vi địa lý giao với ${data.area.name}, theo ranh giới tỉnh trước tháng 7 năm 2025. Một số tờ cũng bao phủ các tỉnh lân cận; cách phân nhóm này không có nghĩa tên gọi hoặc ranh giới đó xuất hiện trên bản đồ gốc.`
            : `This collection includes maps whose geographic bounds overlap ${data.area.name}, using province boundaries before July 2025. Some sheets also cover neighbouring provinces; this grouping does not imply that these names or boundaries appeared on the original map.`}
        {/if}
      </p>
    </section>
    <a href={vietnamese ? '/vi/catalog' : '/catalog'}
      >{vietnamese ? 'Khám phá kho bản đồ' : 'Browse the archive'}</a
    >
  </main>
</div>

<style>
  /* `.editorial-main` spaces its children as cards; here they are a link, a
     heading and a list, which want to sit close so the maps start early. */
  .area {
    gap: var(--space-3);
  }
  .area h2,
  .area ul {
    margin: 0;
  }
  /* The filter link belongs to the list it filters: beside its heading, wrapping
     under it where a phone has no room for both. */
  .list-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-2) var(--space-3);
  }
  ul {
    list-style: none;
    padding: 0;
  }
  li {
    display: flex;
    flex-wrap: nowrap;
    gap: var(--space-3);
    padding: var(--space-3) 0;
    border-bottom: var(--border-hair);
  }
  .map-record {
    /* A small basis so the thumbnail and the record share a row on a phone. */
    flex: 1 1 10rem;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: var(--space-1);
  }
  .year {
    font-family: var(--font-family-display);
    font-size: var(--text-lg);
    font-weight: var(--font-extrabold);
  }
  .meta {
    font-size: var(--text-sm);
    color: var(--color-gray-500);
  }
  .about-area {
    margin-top: var(--space-6);
  }
  .preview img {
    display: block;
    object-fit: contain;
    background: var(--sb-thumb-bg);
    border: var(--border-hair);
  }
</style>
