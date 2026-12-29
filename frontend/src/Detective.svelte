<script lang="ts">
  import { entries, fields, dimensions, matches, search, options, type Hint, type Field } from './lib/game'
  import { tick } from 'svelte'
  import Portrait from './Portrait.svelte'
  import FilterIcon from './FilterIcon.svelte'
  import ReadAloud from './ReadAloud.svelte'
  import GuessDetective from './GuessDetective.svelte'

  let field = $state<Field>('colors')
  let term = $state('')
  let history = $state<Hint[][]>([[]])
  const hints = $derived(history[history.length - 1])
  const candidates = $derived(entries.filter(row => matches(row, hints)))
  const searching = $derived(!!term.trim())
  const choices = $derived(searching ? search(term, true) : options.filter(h => h.field === field))
  let show = $state(false)
  let results = $state<HTMLDivElement>()
  let input = $state<HTMLInputElement>()
  const swatches: Record<string, string> = {
    rosa:'#ff98b9', azul:'#75bfff', amarillo:'#ffdb55', verde:'#78d09e', rojo:'#eb6b74',
    blanco:'#fff', marrón:'#a26b50', morado:'#af83ec', gris:'#b3b6c2', negro:'#282338'
  }

  async function reveal() {
    show = !show
    await tick()
    results?.scrollIntoView({block:'start'})
  }

  function selected(option: Hint) {
    return hints.some(h => h.field === option.field && h.value === option.value)
  }
  function toggle(option: Hint) {
    show = false
    field = option.field
    history.push(selected(option)
      ? hints.filter(h => h.field !== option.field || h.value !== option.value)
      : [...hints, option])
    term = ''
  }
</script>

<div class="detective">
  <GuessDetective {candidates}/>
  <div class="find">
    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">
      <circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/>
    </svg>
    <input bind:this={input} type="search" aria-label="Palabra clave" placeholder="Busca una pista, como gato" bind:value={term} autocomplete="off" maxlength="60"/>
    {#if term}<button aria-label="Borrar búsqueda" onclick={() => {term = ''; input?.focus()}}>×</button>{/if}
  </div>
  {#if !searching}
    <div class="filters" role="group" aria-label="Filtros">
      {#each fields as key}
        <button aria-pressed={field === key} onclick={() => field = key}>
          <FilterIcon field={key}/>{dimensions[key]}
        </button>
      {/each}
    </div>
  {/if}
  <div class="options" role="group" aria-label={searching ? 'Sugerencias' : dimensions[field]}>
    {#each choices as option (option.field + ':' + option.value)}
      <button aria-pressed={selected(option)} onclick={() => toggle(option)}>
        {#if selected(option)}<span aria-hidden="true">✓</span>
        {:else if option.field === 'colors' && swatches[option.value]}
          <span class="swatch" style:background={swatches[option.value]}></span>
        {/if}
        <span>{searching ? dimensions[option.field] + ' · ' : ''}{option.value}</span>
      </button>
    {:else}
      <p role="status">{term.trim().length < 2 ? 'Escribe otra letra para ver pistas.' : 'No conozco esa pista. Prueba otra palabra.'}</p>
    {/each}
  </div>
  <div class="tools">
    <h3>Mis pistas ({hints.length})</h3>
    <button disabled={history.length < 2} onclick={() => {history.pop(); show = false; term = ''}}>Deshacer</button>
    <button disabled={!hints.length} onclick={() => {history.push([]); show = false; term = ''}}>Limpiar</button>
  </div>
  {#if hints.length}
    <div class="chips" role="group" aria-label="Pistas activas">
      {#each hints as hint (hint.field + ':' + hint.value)}
        <button aria-label={'Quitar ' + hint.value} title={dimensions[hint.field]} onclick={() => toggle(hint)}>
          {hint.value} <span aria-hidden="true">×</span>
        </button>
      {/each}
    </div>
  {/if}
  <p class="tip">{hints.length ? 'En un mismo filtro vale cualquier opción marcada. Entre filtros se cumplen todas las pistas.' : 'Elige una pista para encontrar a tu criatura.'}</p>
  <div class="summary">
    <strong aria-live="polite">{candidates.length} {candidates.length === 1 ? 'candidato' : 'candidatos'}</strong>
    {#if candidates.length}
      <button class="primary" data-effect={show ? 'tap' : 'reveal'} aria-expanded={show} onclick={reveal}>{show ? 'Ocultar' : candidates.length === 1 ? 'Revelar' : 'Ver candidatos'}</button>
    {:else}
      <span>Quita una pista o usa Deshacer.</span>
    {/if}
  </div>
  {#if show}
    <div class="results" bind:this={results} aria-live="polite">
      {#each candidates as row (row.id)}
        <div><Portrait {row} lazy/><small>#{String(row.id).padStart(3,'0')}</small><strong>{row.name}</strong></div>
      {/each}
    </div>
    {#if candidates.length === 1}
      <ReadAloud id={candidates[0].id} text={candidates[0].name} label="Escuchar nombre"/>
    {/if}
  {/if}
</div>
<style>
  .detective { text-align:left; font-size:16px }
  .find { display:flex; align-items:center; gap:8px; padding:0 4px 0 14px; background:#faf7ff; border:2px solid #dfd5ef; border-radius:18px; color:#61468b }
  .find:focus-within { border-color:#7046ae }
  .find input { flex:1; min-width:0; padding:8px 0; background:none; outline:none; min-height:46px }
  .find input::placeholder { color:#736283; opacity:1 }
  .find input::-webkit-search-cancel-button { display:none }
  .find button { min-width:44px; background:none; font-size:24px; padding:0 }
  .filters { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; margin-top:16px }
  .filters button {
    display:grid; place-items:center; gap:3px; padding:8px 1px;
    background:#f5f0ff; border:2px solid transparent; color:#432f63;
    font-size:clamp(13px,3.65vw,16px); font-weight:800; letter-spacing:-.02em;
  }
  .filters button:nth-child(2),.filters button:nth-child(7) { background:#fff4cf }
  .filters button:nth-child(3),.filters button:nth-child(8) { background:#ffe9f2 }
  .filters button:nth-child(4),.filters button:nth-child(5) { background:#e4f9f0 }
  .filters button[aria-pressed=true] { border-color:#744db7; box-shadow:0 3px #744db7 }
  .options,.chips,.results { display:flex; flex-wrap:wrap; justify-content:center; gap:8px }
  .options { padding:18px 0; border-bottom:2px dashed #ece5f6 }
  .options p { margin:0 }
  .options button,.chips button { display:inline-flex; align-items:center; gap:6px; padding:6px 14px; min-height:44px; font-weight:800; border-radius:24px }
  .options button[aria-pressed=false] { border:2px solid #e4ddef; background:white }
  .swatch { width:18px; height:18px; border-radius:50%; box-shadow:inset 0 0 0 1px #0002 }
  .tools,.summary { display:flex; align-items:center; gap:6px; flex-wrap:wrap }
  .tools { margin:6px 0 }
  .tools h3 { margin:0 auto 0 0; font-size:clamp(17px,4vw,21px) }
  .tools button { background:none; min-height:44px; padding:6px; font-size:15px; font-weight:800; color:#68419e }
  .tools button:disabled { opacity:1; color:#857b92 }
  .chips { justify-content:flex-start }
  .chips button { background:#f0e7ff; font-size:15px }
  .chips button span:last-child { font-size:21px }
  .tip { color:#6d5b7b; margin:4px 0 16px; font-size:15px; text-align:center; text-wrap:balance }
  .summary { padding:12px 16px; justify-content:space-between; border-radius:22px; background:#dff8ee }
  .summary strong { font:600 clamp(17px,4.6vw,23px) 'Fredoka Variable', sans-serif }
  .summary .primary { font-size:18px; padding:9px 18px }
  .summary span { max-width:52%; font-size:14px }
  .results { margin-top:14px; text-align:center; padding-bottom:8px; scroll-margin:90px; max-height:55svh; overflow-y:auto }
  .results small { display:block }
  .results strong { overflow-wrap:anywhere }
  .results>div { background:#fff6e4; padding:8px; border-radius:22px; flex:1 0 115px; max-width:200px }
  .results>div:nth-child(3n+2) { background:#f2ecff }
  .results>div:nth-child(3n) { background:#ffeaf3 }
  .results :global(.portrait) { width:100%; max-height:154px }
  @media(max-width:500px) {
    .filters { gap:8px 5px; margin-top:12px }
    .filters button { border-radius:14px; padding:6px 0 }
    .options { gap:5px; padding:14px 0 }
    .options button { font-size:15px; padding:6px 9px }
    .summary { padding:9px; border-radius:18px }
    .summary .primary { font-size:16px; padding:8px 12px }
    .tools { gap:2px }
    .tools button { font-size:14px; padding:5px }
    .results>div { flex-basis:80px }
    .tip { font-size:14px }
  }
  @media(prefers-reduced-motion:no-preference) {
    .filters button,.options button { transition:box-shadow .15s, border-color .15s, transform .15s }
    .filters button[aria-pressed=true] :global(svg) { animation:bounce .28s ease-out }
    .chips button, .results>div { animation:appear .2s ease-out }
    @keyframes bounce { 45% { transform:translateY(-3px) rotate(-9deg) } }
    @keyframes appear { from { opacity:0; transform:translateY(5px) } }
  }
</style>
