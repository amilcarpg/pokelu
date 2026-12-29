declare const __SAVED_NAME_AUDIO__: boolean

export function savedNameAudioUrl(id: number): string | undefined {
  if (!__SAVED_NAME_AUDIO__ || !Number.isInteger(id) || id < 1 || id > 151) return undefined
  return import.meta.env.BASE_URL + 'art/names/' + String(id).padStart(3, '0') + '.wav'
}
