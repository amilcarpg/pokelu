export type Effect = 'tap' | 'reveal'
type EffectAudio = Pick<HTMLAudioElement, 'play' | 'pause' | 'currentTime' | 'volume' | 'onerror'>

export function createEffects(makeAudio: (source: string) => EffectAudio, onError: () => void) {
  let enabled = true
  let current: EffectAudio | undefined
  let generation = 0
  const tracks = new Map<Effect, EffectAudio>()

  function stop() {
    generation++
    const active = current
    current = undefined
    if (active) {
      try { active.pause(); active.currentTime = 0 } catch { /* Optional audio never blocks play. */ }
    }
  }

  return {
    stop,
    setEnabled(value: boolean) {
      enabled = value
      if (!value) stop()
    },
    play(effect: Effect) {
      if (!enabled) return
      stop()
      const request = generation
      try {
        let track = tracks.get(effect)
        if (!track) {
          track = makeAudio(import.meta.env.BASE_URL + 'art/effects/' + effect + '.wav')
          track.volume = 0.18
          tracks.set(effect, track)
        }
        current = track
        const fail = () => {
          if (request === generation && enabled) { tracks.delete(effect); onError() }
        }
        track.onerror = fail
        void track.play().catch(fail)
      } catch {
        if (request === generation && enabled) onError()
      }
    },
  }
}
