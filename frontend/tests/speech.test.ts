import { expect, test, vi } from 'vitest'
import { createReader, localSpanishVoice } from '../src/lib/speech'

const voice = (lang: string, localService: boolean) => ({ lang, localService }) as SpeechSynthesisVoice

test('V2-CP01 solo permite voces locales españolas', () => {
  expect(localSpanishVoice([voice('es-ES', false), voice('en-US', true)])).toBeUndefined()
  const local = voice('es-MX', true)
  expect(localSpanishVoice([voice('es-ES', false), local])).toBe(local)
})

test('V2-CP01 ausencia de API, voces tardías, reemplazo, cancelación y error', () => {
  const make = (text: string) => ({ text }) as SpeechSynthesisUtterance
  const error = vi.fn()
  expect(createReader(undefined, make).read('Pista', error)).toBe('unavailable')
  const speak = vi.fn()
  const cancel = vi.fn()
  let voices: SpeechSynthesisVoice[] = []
  const reader = createReader({ getVoices: () => voices, speak, cancel } as unknown as SpeechSynthesis, make)
  expect(reader.read('Pista', error)).toBe('unavailable')
  expect(speak).not.toHaveBeenCalled()
  voices = [voice('es-ES', true)]
  expect(reader.read('Pista', error)).toBe('started')
  const first = speak.mock.calls[0][0] as SpeechSynthesisUtterance
  expect(first.text).toBe('Pista')
  expect(first.voice).toBe(voices[0])
  expect(reader.read('Respuesta', error)).toBe('started')
  first.onerror?.({ error: 'network' } as SpeechSynthesisErrorEvent)
  expect(error).not.toHaveBeenCalled()
  const second = speak.mock.calls[1][0] as SpeechSynthesisUtterance
  second.onerror?.({ error: 'network' } as SpeechSynthesisErrorEvent)
  expect(error).toHaveBeenCalledTimes(1)
  reader.stop()
  expect(cancel).toHaveBeenCalledTimes(4)
})

test('V2-CP01 errores síncronos del servicio no bloquean el juego', () => {
  const reader = createReader({
    cancel() { throw new Error('No service') },
    getVoices() { throw new Error('No service') },
  } as unknown as SpeechSynthesis, () => { throw new Error('No utterance') })
  expect(reader.read('Pista', vi.fn())).toBe('failed')
  expect(() => reader.stop()).not.toThrow()
})
