import { expect, test, vi } from 'vitest'
import { createEffects } from '../src/lib/effects'

test('V2-CP03 silenciar detiene efectos, no reproduce y reutiliza archivos locales', async () => {
  const tracks: Array<{ play: ReturnType<typeof vi.fn>, pause: ReturnType<typeof vi.fn>, currentTime: number, volume: number, onerror: null }> = []
  const make = vi.fn(() => {
    const track = { play: vi.fn(() => Promise.resolve()), pause: vi.fn(), currentTime: 0, volume: 1, onerror: null }
    tracks.push(track)
    return track
  })
  const error = vi.fn()
  const player = createEffects(make, error)
  player.setEnabled(false)
  player.play('tap')
  expect(make).not.toHaveBeenCalled()
  player.setEnabled(true)
  player.play('tap')
  expect(make).toHaveBeenCalledWith(import.meta.env.BASE_URL + 'art/effects/tap.wav')
  expect(tracks[0].volume).toBeLessThan(0.3)
  player.play('tap')
  expect(make).toHaveBeenCalledTimes(1)
  expect(tracks[0].pause).toHaveBeenCalled()
  player.play('reveal')
  expect(make).toHaveBeenLastCalledWith(import.meta.env.BASE_URL + 'art/effects/reveal.wav')
  player.setEnabled(false)
  expect(tracks[1].pause).toHaveBeenCalled()
  player.play('tap')
  expect(make).toHaveBeenCalledTimes(2)
  await Promise.resolve()
  expect(error).not.toHaveBeenCalled()
})

test('V2-CP03 falla controlada; una cancelación al silenciar no muestra error tardío', async () => {
  let reject: (error: Error) => void = () => {}
  const error = vi.fn()
  const player = createEffects(() => ({
    currentTime: 0, volume: 1, onerror: null, pause() {},
    play: () => new Promise<void>((_, fail) => { reject = fail }),
  }), error)
  player.play('tap')
  player.setEnabled(false)
  reject(new Error('Canceled'))
  await Promise.resolve()
  expect(error).not.toHaveBeenCalled()
  player.setEnabled(true)
  player.play('tap')
  reject(new Error('Missing audio'))
  await Promise.resolve()
  expect(error).toHaveBeenCalledTimes(1)
})
