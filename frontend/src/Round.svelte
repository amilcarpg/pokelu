<script lang="ts">
  import { entries, provisional, shuffle } from './lib/game'
  import { levels } from './lib/riddles'
  import Portrait from './Portrait.svelte'

  let { mode }: { mode: number } = $props()
  let deck = $state(shuffle(entries))
  let index = $state(0)
  let level = $state(-1)
  let revealed = $state(false)
  const row = $derived(deck[index])

  function advance() {
    if (!revealed) {
      revealed = true
      return
    }
    revealed = false
    if (++index === deck.length) {
      index = 0
      deck = shuffle(entries)
      level = -1
    }
  }
</script>

{#if mode === 2 && level < 0}
  <h3>Elige una dificultad</h3>
  <div class="choices">
    {#each levels as difficulty, i}
      <button onclick={() => level = i}>{difficulty}</button>
    {/each}
  </div>
{:else}
  <p>{#if mode === 2}{levels[level]} · {/if}{index+1} de {deck.length}</p>
  {#if mode !== 2 && provisional}
    <small>Imágenes provisionales · Todos los cuadrados son iguales.</small>
  {/if}
  <div class="stage" aria-live="polite">
    {#key row.id}
      {#if revealed}
        <Portrait {row}/>
        <small>#{String(row.id).padStart(3,'0')}</small>
        <h3>{row.name}</h3>
        {#if mode === 2}<p class="answered">{row.riddles[level].text}</p>{/if}
      {:else if mode === 2}
        <h3>{row.riddles[level].text}</h3>
      {:else}
        <Portrait {row} hidden silhouette={mode === 1} />
        <button class="cover" aria-label="Mostrar respuesta" onclick={() => revealed = true}></button>
      {/if}
    {/key}
  </div>
  <button class="primary" onclick={advance}>
    {!revealed ? 'Revelar' : index === deck.length - 1 ? 'Nueva ronda' : 'Siguiente'}
  </button>
{/if}
