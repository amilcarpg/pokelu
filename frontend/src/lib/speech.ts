export type SpeechResult = 'started' | 'unavailable' | 'failed'

export function localSpanishVoice(voices: readonly SpeechSynthesisVoice[]) {
  return voices.find(voice => voice.localService && /^es(?:[-_]|$)/i.test(voice.lang))
}

export function createReader(
  synth: SpeechSynthesis | undefined,
  makeUtterance: (text: string) => SpeechSynthesisUtterance,
) {
  let generation = 0
  function stop() {
    generation++
    try { synth?.cancel() } catch { /* Unavailable device service; text remains usable. */ }
  }
  return {
    stop,
    read(text: string, onError: () => void): SpeechResult {
      stop()
      if (!synth) return 'unavailable'
      const current = generation
      try {
        const voice = localSpanishVoice(synth.getVoices())
        if (!voice) return 'unavailable'
        const utterance = makeUtterance(text)
        utterance.voice = voice
        utterance.lang = voice.lang
        utterance.rate = 0.9
        utterance.onerror = event => {
          if (current === generation && event.error !== 'canceled' && event.error !== 'interrupted') onError()
        }
        synth.speak(utterance)
        return 'started'
      } catch {
        return 'failed'
      }
    },
  }
}
