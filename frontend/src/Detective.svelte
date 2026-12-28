<script lang="ts">
  import { entries, fields, dimensions, matches, search, options, type Hint, type Field } from './lib/game'
  import Portrait from './Portrait.svelte'

  let field = $state<Field>('colors')
  let term = $state('')
  let history = $state<Hint[][]>([[]])
  const hints = $derived(history[history.length - 1])
  const candidates = $derived(entries.filter(row => matches(row, hints)))
  const choices = $derived(term.trim() ? search(term) : options.filter(h => h.field === field))
  let show = $state(false)

  function selected(option: Hint) {
    return hints.some(h => h.field === option.field && h.value === option.value)
  }
  function toggle(option: Hint) {
    show = false
    history.push(selected(option)
      ? hints.filter(h => h.field !== option.field || h.value !== option.value)
      : [...hints, option])
    term = ''
  }
</script>

<h3 aria-live="polite">{candidates.length} {candidates.length === 1 ? 'candidato' : 'candidatos'}</h3>
<div class="choices">
  <select aria-label="Filtro" bind:value={field} onchange={() => term = ''}>
    {#each fields as key}<option value={key}>{dimensions[key]}</option>{/each}
  </select>
  <input type="search" aria-label="Palabra clave" placeholder="Prueba con azul o gato" bind:value={term}/>
</div>
<div class="choices">
  {#each choices as option}
    <button aria-pressed={selected(option)} onclick={() => toggle(option)}>
      {term.trim() ? dimensions[option.field] + ' · ' : ''}{option.value}
    </button>
  {:else}
    <p>No conozco esa pista. Prueba otra palabra.</p>
  {/each}
</div>
<p>Del mismo filtro vale cualquiera. De filtros distintos deben cumplirse todas.</p>
<div class="choices">
  {#each hints as hint}
    <button onclick={() => toggle(hint)}>Quitar {hint.value} ×</button>
  {/each}
</div>
<div class="choices">
  <button disabled={history.length < 2} onclick={() => { history.pop(); show = false }}>Deshacer</button>
  <button disabled={!hints.length} onclick={() => { history.push([]); show = false; term = '' }}>Limpiar</button>
</div>
{#if candidates.length}
  <button class="primary" onclick={() => show = !show}>{show ? 'Ocultar' : candidates.length === 1 ? 'Revelar' : 'Ver candidatos'}</button>
  {#if show}
    <div class="choices">
      {#each candidates as row (row.id)}
        <div><Portrait {row}/><strong>{row.name}</strong></div>
      {/each}
    </div>
  {/if}
{:else}
  <p>No hay coincidencias. Quita una pista o pulsa Deshacer.</p>
{/if}
