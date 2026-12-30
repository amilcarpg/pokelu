<script lang="ts">
  import { tick, onMount } from 'svelte'
  import Round from './Round.svelte'
  import Detective from './Detective.svelte'
  import Offline from './Offline.svelte'
  import { entries, provisional } from './lib/game'
  import { createEffects } from './lib/effects'

  const modes = ['Descubre','Silueta','Adivinanzas','Detective']
  let mode = $state(-1)
  let namesEnabled = $state(true)
  let riddlesEnabled = $state(true)
  let effectsEnabled = $state(true)
  let effectsError = $state('')
  let root: HTMLElement
  let effects: ReturnType<typeof createEffects> | undefined
  let back = $state<HTMLButtonElement>()
  let buttons: HTMLButtonElement[] = []

  function toggleEffects() {
    effectsEnabled = !effectsEnabled
    effects?.setEnabled(effectsEnabled)
    effectsError = ''
  }

  onMount(() => {
    effects = createEffects(source => new Audio(source), () => {
      effectsError = 'No se pudo reproducir el efecto. Puedes seguir jugando.'
    })
    effects.setEnabled(effectsEnabled)
    const playEffect = (event: MouseEvent) => {
      if (!(event.target instanceof Element)) return
      const button = event.target.closest('button')
      if (!button || button.disabled || button.hasAttribute('data-no-effect')) return
      effectsError = ''
      effects?.play(button.dataset.effect === 'reveal' ? 'reveal' : 'tap')
    }
    root.addEventListener('click', playEffect, true)
    return () => { root.removeEventListener('click', playEffect, true); effects?.stop() }
  })

  async function navigate(next: number) {
    const last = mode
    mode = next
    await tick()
    if (next < 0) buttons[last].focus()
    else back?.focus()
  }
</script>

<main bind:this={root}>
  <div class="sound-settings">
    <button class="effects-toggle" data-no-effect aria-label="Efectos de sonido" aria-pressed={effectsEnabled}
      title={effectsEnabled ? 'Efectos de sonido: activados' : 'Efectos de sonido: desactivados'} onclick={toggleEffects}>
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M11 4 6 8H3v8h3l5 4Z"/>
        {#if effectsEnabled}<path d="M15 8a6 6 0 0 1 0 8M18 5a10 10 0 0 1 0 14"/>{:else}<path d="m16 9 6 6m0-6-6 6"/>{/if}
      </svg>
      <span>Efectos</span>
    </button>
  </div>
  {#if effectsError}<p role="status">{effectsError}</p>{/if}
  {#if mode < 0}
    <header>
      <h1>Poke <span>Lu</span></h1>
      <p>¿A qué jugamos hoy?</p>
    </header>
    <div class="menu">
      {#each modes as title, i}
        <button class="card" bind:this={buttons[i]} onclick={() => navigate(i)}>
          <span>{title}</span>
          <span class="arrow" aria-hidden="true">➜</span>
          <div class="scene" aria-hidden="true">
            <img src={import.meta.env.BASE_URL + 'art/' + [1,2,3,2][i] + '.svg'} alt=""/>
            {#if i === 1}<b>?</b>{:else if i === 2}<b>...</b>{:else if i === 3}<i></i>{/if}
          </div>
        </button>
      {/each}
    </div>
  {:else}
    <section>
      <div class="game-title">
        <button class="back" bind:this={back} onclick={() => navigate(-1)}>← Menú</button>
        <h2>{modes[mode]}</h2>
      </div>
      {#if mode === 3}
        <Detective/>
      {:else}
        <Round {mode} bind:namesEnabled bind:riddlesEnabled/>
      {/if}
    </section>
  {/if}
  <footer hidden={mode >= 0}>
    {entries.length} especies · {entries.length * entries[0].riddles.length} adivinanzas
    {#if provisional}<div>Imágenes provisionales</div>{/if}
    <Offline/>
  </footer>
</main>

<style>
  .sound-settings { display:flex; justify-content:flex-end; width:min(100%,880px); margin-bottom:10px }
  .effects-toggle { display:flex; align-items:center; gap:7px; min-width:48px; min-height:48px; padding:8px 12px; border:2px solid #7046ae; font-size:15px }
  .effects-toggle[aria-pressed=false] { color:#61468b; background:#f2eaff; border-color:#dfd5ef }
</style>
