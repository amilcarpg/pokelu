<script lang="ts">
  import { entries, provisional, shuffle } from './lib/game'
  import { levels } from './lib/riddles'
  import Portrait from './Portrait.svelte'
  import ReadAloud from './ReadAloud.svelte'
  import { hasRiddleAudio } from './lib/saved-riddle-audio'

  let { mode, namesEnabled = $bindable(true), riddlesEnabled = $bindable(true) }: {
    mode: number, namesEnabled?: boolean, riddlesEnabled?: boolean
  } = $props()
  let deck = $state(shuffle(entries))
  let index = $state(0)
  let level = $state(-1)
  let revealed = $state(false)
  const row = $derived(deck[index])
  const revealWithVoice = $derived(mode === 0 || mode === 1)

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
  <div class="round-tools">
    <p>{#if mode === 2}{levels[level]} · {/if}{index+1} de {deck.length}</p>
    {#if revealWithVoice}
      <button class="audio-toggle" aria-label="Escuchar nombres" aria-pressed={namesEnabled}
        title={namesEnabled ? 'Escuchar nombres: activado' : 'Escuchar nombres: desactivado'}
        onclick={() => namesEnabled = !namesEnabled}>
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M11 4 6 8H3v8h3l5 4Z"/>
          {#if namesEnabled}
            <path d="M15 8a6 6 0 0 1 0 8M18 5a10 10 0 0 1 0 14"/>
          {:else}
            <path d="m16 9 6 6m0-6-6 6"/>
          {/if}
        </svg>
      </button>
    {/if}
    {#if mode === 2 && hasRiddleAudio}
      <button class="audio-toggle" aria-label="Escuchar adivinanzas" aria-pressed={riddlesEnabled}
        title={riddlesEnabled ? 'Escuchar adivinanzas: activado' : 'Escuchar adivinanzas: desactivado'}
        onclick={() => riddlesEnabled = !riddlesEnabled}>
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M11 4 6 8H3v8h3l5 4Z"/>
          {#if riddlesEnabled}<path d="M15 8a6 6 0 0 1 0 8M18 5a10 10 0 0 1 0 14"/>{:else}<path d="m16 9 6 6m0-6-6 6"/>{/if}
        </svg>
      </button>
    {/if}
  </div>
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
        <button class="cover" aria-label="Mostrar respuesta" data-effect="reveal" onclick={() => revealed = true}></button>
      {/if}
    {/key}
  </div>
  {#if mode === 2 && hasRiddleAudio && !revealed && riddlesEnabled}
    <ReadAloud id={row.id} text={row.riddles[level].text} riddleLevel={level} label="Repetir adivinanza" autoplay/>
  {/if}
  {#if revealed && (!revealWithVoice || namesEnabled)}
    <ReadAloud id={row.id} text={row.name} label="Escuchar nombre" autoplay={revealWithVoice} controls={!revealWithVoice}/>
  {/if}
  <button class="primary" data-effect={revealed ? 'tap' : 'reveal'} onclick={advance}>
    {!revealed ? 'Revelar' : index === deck.length - 1 ? 'Nueva ronda' : 'Siguiente'}
  </button>
{/if}

<style>
  .round-tools { display:flex; align-items:center; justify-content:center; position:relative; min-height:48px }
  .round-tools p { margin:10px 54px }
  .audio-toggle { position:absolute; right:0; display:grid; place-items:center; width:48px; height:48px; padding:10px; border:2px solid #7046ae }
  .audio-toggle[aria-pressed=false] { background:#f2eaff; color:#61468b; border-color:#dfd5ef }
</style>
