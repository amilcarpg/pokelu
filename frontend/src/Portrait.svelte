<script lang="ts">
  import type { Entry } from './lib/game'
  let { row, hidden = false, silhouette = false }: {
    row: Entry, hidden?: boolean, silhouette?: boolean
  } = $props()
  let failed = $state(false)
</script>

{#if failed}
  <p role="alert">No pudimos cargar la imagen.</p>
  <button onclick={() => failed = false}>Reintentar</button>
{:else}
  <img class={['portrait', { silhouette }]} src={import.meta.env.BASE_URL + row.image}
    alt={hidden ? 'Criatura misteriosa' : row.name} onerror={() => failed = true}/>
{/if}
