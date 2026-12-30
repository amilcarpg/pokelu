import { audioRange } from './audio-range'
declare const self: ServiceWorkerGlobalScope & {
  __WB_MANIFEST: { url:string, revision:string }[]
}

const scope = self.registration.scope
const files = self.__WB_MANIFEST.map(file => ({
  ...file, url: new URL(file.url, scope).href
}))
  .filter((file, i, list) => list.findIndex(other => other.url === file.url) === i)
type Asset = typeof files[number]
const prefix = 'pokelu-v1-' + scope
async function digest(data: ArrayBuffer) {
  const bytes = new Uint8Array(await crypto.subtle.digest('SHA-256', data))
  return Array.from(bytes, b => b.toString(16).padStart(2,'0')).join('')
}
const version = digest(new TextEncoder().encode(JSON.stringify(files)).buffer)
  .then(hash => prefix + hash)

async function verified(cache: Cache, file: Asset, inspection = false) {
  const response = await cache.match(file.url)
  if (response && await digest(await response.clone().arrayBuffer()) === file.revision) {
    return response
  }
  if (response) {
    await cache.delete(file.url)
    if (inspection) throw new Error('Copia local dañada')
  }
  const fresh = await fetch(file.url, {cache: 'no-store'})
  if (!fresh.ok || await digest(await fresh.clone().arrayBuffer()) !== file.revision) {
    throw new Error('Recurso incompleto o de otra versión')
  }
  await cache.put(file.url, fresh.clone())
  return fresh
}

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(await version)
    for (const file of files.filter(f => !f.url.includes('/art/'))) await verified(cache, file)
  })())
})

async function report(done: number, error = false) {
  for (const client of await self.clients.matchAll()) {
    client.postMessage({ type:'progress', done, total:files.length, error })
  }
}
let pending: Promise<void> | undefined
async function prepare() {
  let done = 0
  try {
    const cache = await caches.open(await version)
    let next = 0
    let failed = false
    async function download() {
      while (!failed && next < files.length) {
        const file = files[next++]
        try {
          await verified(cache, file, true)
          if (!failed) await report(++done)
        } catch {
          failed = true
        }
      }
    }
    await Promise.all(Array.from({length: 4}, download))
    if (failed) await report(done, true)
  } catch {
    await report(done, true)
  }
}
function verifyAll() {
  pending ??= prepare().finally(() => pending = undefined)
  return pending
}
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const active = await version
    for (const key of await caches.keys()) {
      if (key.startsWith(prefix) && key !== active) await caches.delete(key)
    }
    await self.clients.claim()
    await verifyAll()
  })())
})
self.addEventListener('message', event => {
  if (event.data === 'verify') event.waitUntil(verifyAll())
})
self.addEventListener('fetch', event => {
  const request = event.request
  if (request.method !== 'GET') return
  const url = new URL(request.url)
  if (request.mode === 'navigate' && url.pathname === new URL(scope).pathname) {
    url.href = new URL('index.html', scope).href
  }
  const file = files.find(entry => entry.url === url.href)
  if (file) event.respondWith((async () => {
    try {
      const response = await verified(await caches.open(await version), file)
      return /\.(wav|mp3)$/.test(file.url) ? audioRange(response, request.headers.get('Range')) : response
    } catch {
      await report(0, true)
      return Response.error()
    }
  })())
})
