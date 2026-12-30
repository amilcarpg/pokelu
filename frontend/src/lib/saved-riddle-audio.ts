declare const __SAVED_RIDDLE_AUDIO__: boolean

export const hasRiddleAudio = __SAVED_RIDDLE_AUDIO__
export const riddlePlaybackRate = 1.25

export function savedRiddleAudioUrl(id: number, level: number): string | undefined {
  if (!hasRiddleAudio || !Number.isInteger(id) || id < 1 || id > 151 || !Number.isInteger(level) || level < 0 || level > 2) return undefined
  const folder = import.meta.env.DEV ? 'src/assets/riddles/' : 'art/riddles/'
  return import.meta.env.BASE_URL + folder + String(id).padStart(3, '0') + '-' + ['easy', 'medium', 'hard'][level] + '.mp3'
}
