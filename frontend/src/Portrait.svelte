<script lang="ts">
  import type { Entry } from './lib/game'
  let { row, hidden = false, silhouette = false, lazy = false }: {
    row: Entry, hidden?: boolean, silhouette?: boolean, lazy?: boolean
  } = $props()
  let failed = $state(false)
</script>

{#if failed}
  <p role="alert">No pudimos cargar la imagen.</p>
  <button onclick={() => failed = false}>Reintentar</button>
{:else}
  <img class={['portrait', { silhouette }]} src={import.meta.env.BASE_URL + row.image}
    loading={lazy ? 'lazy' : 'eager'} width="512" height="512"
    alt={hidden ? 'Criatura misteriosa' : row.name} onerror={() => failed = true}/>
{/if}
