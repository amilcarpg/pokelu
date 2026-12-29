<script lang="ts">
  import { onDestroy } from 'svelte'
  import { type Entry } from './lib/game'
  import { requestGuess } from './lib/guess'
  import Portrait from './Portrait.svelte'
  import ReadAloud from './ReadAloud.svelte'

  let { candidates }: { candidates: Entry[] } = $props()
  let draft = $state('')
  let clues = $state<string[]>([])
  let rejected = $state<number[]>([])
  let proposal = $state<Entry | undefined>()
  let reason = $state('')
  let pending = $state(false)
  let message = $state('')
  let success = $state(false)
  let controller: AbortController | undefined
  let timeout: ReturnType<typeof setTimeout> | undefined
  const candidateKey = $derived(candidates.map(row => row.id).join(','))
  const eligible = $derived(candidates.filter(row => !rejected.includes(row.id)))

  function cancel() {
    controller?.abort()
    controller = undefined
    clearTimeout(timeout)
    pending = false
  }
  $effect(() => {
    void candidateKey
    cancel()
    proposal = undefined
    success = false
    message = ''
  })
  onDestroy(cancel)

  async function interpret(addClue: boolean) {
    const clue = draft.trim()
    if (addClue && !clue && !clues.length) return
    const nextClues = addClue && clue ? [...clues, clue] : [...clues]
    if (nextClues.length > 8 || nextClues.join('').length > 1200) {
      message = 'Ya hay muchas pistas. Inicia otra búsqueda para seguir.'
      return
    }
    if (!eligible.length) {
      message = 'No quedan candidatos. Cambia los filtros o inicia otra búsqueda.'
      return
    }
    cancel()
    const active = new AbortController()
    controller = active
    timeout = setTimeout(() => {
      if (controller === active) {
        cancel()
        message = 'La consulta tardó demasiado. Puedes reintentar.'
      }
    }, 25000)
    clues = nextClues
    if (addClue) draft = ''
    pending = true
    proposal = undefined
    message = ''
    success = false
    try {
      const answer = await requestGuess(nextClues, eligible.map(row => row.id), active.signal)
      if (controller !== active) return
      proposal = eligible.find(row => row.id === answer.pokemonId)
      reason = answer.reason
      if (!proposal) message = 'Necesito otra pista. Puedes escribir algo más.'
    } catch (error) {
      if (controller === active && !active.signal.aborted)
        message = error instanceof Error ? error.message : 'No se pudo interpretar. Prueba otra vez.'
    } finally {
      if (controller === active) {
        clearTimeout(timeout)
        controller = undefined
        pending = false
      }
    }
  }
  function reject() {
    if (!proposal) return
    rejected = [...rejected, proposal.id]
    proposal = undefined
    interpret(false)
  }
  function reset() {
    cancel()
    clues = []
    rejected = []
    draft = ''
    proposal = undefined
    success = false
    message = ''
  }
</script>

<section class="guess" aria-label="Detective con Mistral" aria-busy={pending}>
  <h3>Cuéntame cómo es</h3>
  <p>Escribe pistas y propondré un Pokémon. Tú decides si acerté.</p>
  <label for="detective-phrase">Describe tu Pokémon</label>
  <textarea id="detective-phrase" bind:value={draft} maxlength="240" rows="2"
    placeholder="Es azul y parece una tortuga" disabled={pending || success}></textarea>
  <small>Al interpretar o pedir otra propuesta envías las pistas a Mistral. Evita nombres de personas y datos personales.</small>
  <div class="actions">
    <button class="primary" onclick={() => interpret(true)} disabled={pending || success || (!draft.trim() && !clues.length) || !eligible.length}>Interpretar</button>
    {#if pending}<button onclick={() => {cancel(); message = 'Consulta cancelada.'}}>Cancelar</button>{/if}
    {#if clues.length || rejected.length}<button onclick={reset}>Nueva búsqueda</button>{/if}
  </div>
  {#if clues.length}<p class="clues"><strong>Tus pistas:</strong> {clues.join(' · ')}</p>{/if}
  <div role="status" aria-live="polite">
    {#if pending}<p>Buscando una propuesta…</p>{/if}
    {#if message}<p>{message}</p>{/if}
    {#if proposal}
      <div class={['proposal', {success}]}>
        {#if success}<p class="celebrate">✦ ✓ ✦ ¡Lo encontramos!</p>{:else}<p>Podría ser…</p>{/if}
        <Portrait row={proposal}/>
        <strong>{proposal.name}</strong>
        {#if !success}<p>{reason}</p>{/if}
      </div>
    {/if}
  </div>
  {#if proposal}
    <ReadAloud id={proposal.id} text={proposal.name} label="Escuchar nombre"/>
    {#if !success}
      <div class="actions">
        <button class="primary" data-effect="reveal" onclick={() => success = true}>Sí, ese es</button>
        <button onclick={reject}>No, prueba otro</button>
      </div>
    {/if}
  {/if}
  <p class="local">También puedes jugar sin IA con las palabras clave y los filtros de abajo.</p>
</section>

<style>
  .guess { padding:18px; margin-bottom:24px; border:2px solid #dfd5ef; border-radius:24px; background:#faf7ff }
  h3 { margin:0; color:#53317d }
  p { margin:8px 0; overflow-wrap:anywhere }
  label { display:block; font-weight:800; margin-top:12px }
  textarea { display:block; box-sizing:border-box; width:100%; min-height:80px; padding:12px; border:2px solid #b8a2d5; border-radius:14px; background:white; color:#342546; font:inherit; resize:vertical }
  textarea:focus-visible { outline:3px solid #7046ae; outline-offset:2px }
  small { display:block; margin:8px 0; color:#604b75 }
  .actions { display:flex; flex-wrap:wrap; gap:8px; margin:12px 0 }
  button { min-height:44px; padding:10px 15px }
  .clues,.local { font-size:14px; color:#604b75 }
  .proposal { text-align:center; border-radius:20px; padding:12px; background:#fff0cf }
  .proposal :global(.portrait) { width:160px; max-width:100%; margin:auto }
  .proposal strong { display:block; font-size:24px }
  .success { background:#dff8ee }
  .celebrate { color:#315d4c; font-size:23px; font-weight:800 }
  @media(prefers-reduced-motion:no-preference) {
    .success { animation:found .5s ease-out }
    .success .celebrate { animation:stars .65s ease-out }
    @keyframes found { 0% {transform:scale(.96)} 60% {transform:scale(1.025)} 100% {transform:scale(1)} }
    @keyframes stars { from {opacity:0; transform:translateY(8px)} to {opacity:1; transform:translateY(0)} }
  }
</style>
