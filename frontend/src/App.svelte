<script lang="ts">
  import { tick } from 'svelte'
  import Round from './Round.svelte'
  import Detective from './Detective.svelte'
  import Offline from './Offline.svelte'
  import { entries, provisional } from './lib/game'

  const modes = ['Descubre','Silueta','Adivinanzas','Detective']
  let mode = $state(-1)
  let namesEnabled = $state(true)
  let back = $state<HTMLButtonElement>()
  let buttons: HTMLButtonElement[] = []

  async function navigate(next: number) {
    const last = mode
    mode = next
    await tick()
    if (next < 0) buttons[last].focus()
    else back?.focus()
  }
</script>

<main>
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
        <Round {mode} bind:namesEnabled/>
      {/if}
    </section>
  {/if}
  <footer hidden={mode >= 0}>
    {entries.length} especies · {entries.length * entries[0].riddles.length} adivinanzas
    {#if provisional}<div>Imágenes provisionales</div>{/if}
    <Offline/>
  </footer>
</main>
