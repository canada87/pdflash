<script>
  import { createEventDispatcher } from 'svelte';
  export let doc;
  export let allTags = [];   // [{id, name, color, parent_id}]

  const dispatch = createEventDispatcher();
  let coverLoaded = false;

  function tagColor(name) {
    return allTags.find(t => t.name === name)?.color ?? '#6b7280';
  }
</script>

<article class="card">
  <a class="card-link" href="#/r/{doc.id}/{doc.last_page || 1}">
    <div class="cover-wrap">
      {#if doc.blurhash}
        <img class="blur" src={doc.blurhash} alt="" aria-hidden="true" />
      {/if}
      <img
        class="cover"
        class:visible={coverLoaded}
        src="/cache/covers/{doc.hash}.webp"
        alt=""
        loading="lazy"
        decoding="async"
        on:load={() => (coverLoaded = true)}
      />
      {#if doc.status !== 'ready'}
        <div class="status-badge">{doc.status}</div>
      {/if}
    </div>

    <div class="meta">
      <div class="title">{doc.title}</div>
      {#if doc.author}
        <div class="author">{doc.author}</div>
      {/if}
      {#if doc.progress_pct > 0}
        <div class="bar-wrap" role="progressbar" aria-valuenow={doc.progress_pct} aria-valuemin="0" aria-valuemax="100" aria-label="Reading progress">
          <div class="bar-fill" style="width:{doc.progress_pct}%"></div>
        </div>
      {/if}
    </div>
  </a>

  <button
    class="btn-delete"
    on:click={() => dispatch('delete', doc)}
    title="Delete document"
    aria-label="Delete {doc.title}"
  >✕</button>

  <!-- Tag chips + edit button -->
  <div class="tag-row">
    {#each (doc.tags ?? []) as tag}
      <button
        class="tag-chip"
        style="--tc:{tagColor(tag)}"
        on:click={() => dispatch('filter-tag', tag)}
        title="Filter by {tag}"
      >{tag}</button>
    {/each}
    <button
      class="tag-edit"
      on:click={() => dispatch('edit-tags', doc)}
      title="Edit tags"
      aria-label="Edit tags of {doc.title}"
    >⊕</button>
  </div>
</article>

<style>
  .card {
    position: relative;
    background: #1c1c1c;
    border: 1px solid #2a2a2a;
    border-radius: 8px;
    overflow: hidden;
    transition: border-color 100ms, transform 100ms;
  }
  .card:hover { border-color: #444; transform: translateY(-2px); }
  .card:active { transform: translateY(0); }

  .card-link { display: block; color: inherit; text-decoration: none; }
  .card-link:focus-visible { outline: 2px solid #3b82f6; outline-offset: -2px; border-radius: 8px; }
  button { font-family: inherit; }
  button:focus-visible { outline: 2px solid #3b82f6; outline-offset: 1px; }

  .cover-wrap {
    position: relative;
    aspect-ratio: 3 / 4;
    overflow: hidden;
    background: #222;
  }
  .blur {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    filter: blur(12px);
    transform: scale(1.1);
  }
  .cover {
    position: relative;
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0;
    transition: opacity 80ms;
  }
  .cover.visible { opacity: 1; }

  .status-badge {
    position: absolute;
    bottom: 6px;
    left: 6px;
    background: rgba(0,0,0,.7);
    color: #f59e0b;
    font-size: .65rem;
    padding: 2px 6px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: .05em;
  }

  .meta { padding: 8px 8px 0; }
  .title {
    font-size: .8rem;
    line-height: 1.35;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
  }
  .author {
    font-size: .7rem;
    color: #888;
    margin-top: 2px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .bar-wrap {
    height: 3px;
    background: #2a2a2a;
    border-radius: 2px;
    margin-top: 6px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    background: #3b82f6;
    border-radius: 2px;
    transition: width 300ms;
  }

  /* ── Tags ── */
  .tag-row {
    display: flex;
    flex-wrap: wrap;
    gap: 3px;
    padding: 6px 8px 8px;
    align-items: center;
  }
  .tag-chip {
    font-size: .62rem;
    background: color-mix(in srgb, var(--tc, #6b7280) 10%, transparent);
    border: 1px solid color-mix(in srgb, var(--tc, #6b7280) 35%, transparent);
    border-radius: 3px;
    padding: 1px 5px;
    color: var(--tc, #888);
    cursor: pointer;
    white-space: nowrap;
    transition: background 80ms, border-color 80ms;
  }
  .tag-chip:hover {
    background: color-mix(in srgb, var(--tc, #3b82f6) 22%, transparent);
    border-color: var(--tc, #3b82f6);
  }

  .btn-delete {
    position: absolute;
    top: 6px;
    right: 6px;
    background: rgba(0,0,0,.55);
    border: none;
    border-radius: 50%;
    color: #888;
    font-size: .65rem;
    width: 20px;
    height: 20px;
    line-height: 1;
    cursor: pointer;
    opacity: 0;
    transition: opacity 100ms, color 80ms, background 80ms;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .card:hover .btn-delete,
  .card:focus-within .btn-delete { opacity: 1; }
  @media (hover: none) { .btn-delete { opacity: 1; } }
  .btn-delete:hover { color: #fff; background: rgba(220,38,38,.8); }

  .tag-edit {
    background: none;
    border: 1px dashed #333;
    border-radius: 3px;
    color: #888;
    font-size: .65rem;
    padding: 1px 4px;
    cursor: pointer;
    line-height: 1.2;
    transition: border-color 80ms, color 80ms;
  }
  .tag-edit:hover { border-color: #3b82f6; color: #93c5fd; }
</style>
