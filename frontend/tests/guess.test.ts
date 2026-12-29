import { afterEach, expect, it, vi } from 'vitest'
import { requestGuess } from '../src/lib/guess'

afterEach(() => vi.unstubAllGlobals())
it('validates IDs locally and sends only explicit clues and candidate IDs', async () => {
  const fetcher = vi.fn().mockResolvedValue(new Response(JSON.stringify({pokemonId:7, reason:'Tortuga azul'})))
  vi.stubGlobal('fetch', fetcher)
  const signal = new AbortController().signal
  expect((await requestGuess(['azul'], [7,8], signal, 'https://example.test')).pokemonId).toBe(7)
  expect(JSON.parse(fetcher.mock.calls[0][1].body)).toEqual({clues:['azul'],candidateIds:[7,8]})
  fetcher.mockResolvedValue(new Response(JSON.stringify({pokemonId:25,reason:'No permitido'})))
  await expect(requestGuess(['azul'], [7,8], signal, 'https://example.test')).rejects.toThrow('validar')
})
it('keeps unavailable and quota responses controlled', async () => {
  const signal = new AbortController().signal
  await expect(requestGuess(['azul'], [7], signal, '')).rejects.toThrow('no está conectado')
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('', {status:429})))
  await expect(requestGuess(['azul'], [7], signal, 'https://example.test')).rejects.toThrow('pausa')
})
