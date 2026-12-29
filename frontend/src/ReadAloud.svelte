<script lang="ts">
  import { onMount } from 'svelte'
  import { createReader } from './lib/speech'
  import { savedNameAudioUrl } from './lib/saved-name-audio'

  let { text, label, id, autoplay = false, controls = true }: {
    text: string, label: string, id: number, autoplay?: boolean, controls?: boolean
  } = $props()
  let reader: ReturnType<typeof createReader> | undefined
  let message = $state('')
  let audio = $state<HTMLAudioElement>()
  const source = $derived(savedNameAudioUrl(id))
  let playbackRequest = 0
  let loadingTimer: ReturnType<typeof setTimeout> | undefined

  function clearLoadingTimer() {
    clearTimeout(loadingTimer)
    loadingTimer = undefined
  }

  function stop() {
    playbackRequest++
    clearLoadingTimer()
    reader?.stop()
    if (audio) {
      audio.pause()
      audio.currentTime = 0
    }
  }

  function playbackFailed() {
    stop()
    message = 'No se pudo reproducir el nombre. Puedes volver a intentarlo.'
  }

  onMount(() => {
    reader = createReader(
      'speechSynthesis' in window ? window.speechSynthesis : undefined,
      text => new SpeechSynthesisUtterance(text),
    )
    return stop
  })

  $effect(() => {
    void text
    void id
    message = ''
    stop()
    if (autoplay) void read()
    return stop
  })

  async function read() {
    if (source && audio) {
      stop()
      const current = playbackRequest
      message = 'Cargando el nombre…'
      // Some media services never reject play() after a failed network request.
      loadingTimer = setTimeout(() => {
        if (current === playbackRequest) playbackFailed()
      }, 5000)
      try {
        if (audio.error) audio.load()
        await audio.play()
        if (current === playbackRequest) {
          clearLoadingTimer()
          message = ''
        }
      } catch {
        if (current === playbackRequest) playbackFailed()
      }
      return
    }
    const result = reader?.read(text, () => message = 'No se pudo leer. Puedes volver a intentarlo.')
    message = result === 'started' ? '' : result === 'failed'
      ? 'No se pudo leer. Puedes volver a intentarlo.'
      : 'No hay una voz local en español disponible. Puedes instalarla en tu dispositivo y volver a intentarlo.'
  }
</script>

{#if controls}
<div class="choices">
  <button onclick={read}>{label}</button>
  <button onclick={() => { stop(); message = '' }}>Detener lectura</button>
</div>
{/if}
{#if source}
  <audio bind:this={audio} src={source} preload="none" onerror={playbackFailed}></audio>
{/if}
<p role="status">{message}</p>
