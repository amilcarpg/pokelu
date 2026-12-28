<script lang="ts">
  import { onMount } from 'svelte'
  let status = $state('')
  let failed = $state(false)
  let update = $state(false)
  let registration: ServiceWorkerRegistration | undefined

  async function prepare() {
    status = 'Preparando la demo sin conexión…'
    failed = false
    try {
      registration = await navigator.serviceWorker.register(import.meta.env.BASE_URL + 'sw.js')
      update = !!registration.waiting
      registration.onupdatefound = () => {
        const worker = registration?.installing
        if (worker) worker.onstatechange = () => {
          if (worker.state === 'installed' && navigator.serviceWorker.controller) update = true
          if (worker.state === 'redundant' && !registration?.active) showError()
        }
      }
      if (registration.installing) registration.onupdatefound(new Event('updatefound'))
      const ready = await navigator.serviceWorker.ready
      ready.active?.postMessage('verify')
    } catch { showError() }
  }

  function showError() {
    status = 'Faltan recursos para jugar sin conexión.'
    failed = true
  }

  onMount(() => {
    if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return
    const receive = ({data}: MessageEvent) => {
      if (data?.type !== 'progress') return
      if (data.error) return showError()
      failed = false
      status = data.done === data.total ? 'Demo lista sin conexión' :
        'Guardando la demo · ' + data.done + ' de ' + data.total
    }
    navigator.serviceWorker.addEventListener('message', receive)
    void prepare()
    return () => {
      navigator.serviceWorker.removeEventListener('message', receive)
      if (registration) registration.onupdatefound = null
    }
  })
</script>
<div role="status">{status}</div>
{#if failed}<button onclick={prepare}>Reintentar descarga</button>{/if}
{#if update}<p>Hay una actualización. Cierra todas las pestañas de Poke Lu y vuelve a abrir.</p>{/if}
