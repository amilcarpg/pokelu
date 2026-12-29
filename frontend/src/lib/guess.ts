export type Guess = { pokemonId: number | null; reason: string }
export const detectiveApi = import.meta.env.VITE_DETECTIVE_API_URL?.replace(/\/$/, '') ?? ''

export async function requestGuess(clues: string[], candidateIds: number[], signal: AbortSignal,
  endpoint = detectiveApi): Promise<Guess> {
  if (!endpoint) throw new Error('Detective con IA no está conectado. Puedes usar las palabras clave y los filtros.')
  let response: Response
  try {
    response = await fetch(endpoint + '/detective/guess', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({clues, candidateIds}), signal
    })
  } catch (error) {
    if (signal.aborted) throw error
    throw new Error('No se pudo conectar. Puedes reintentar o usar los filtros sin conexión.')
  }
  if (!response.ok) {
    throw new Error(response.status === 429
      ? 'Detective necesita una pausa. Prueba más tarde o usa los filtros.'
      : 'Detective con IA no está disponible. Puedes reintentar o usar los filtros.')
  }
  const value: unknown = await response.json()
  if (!value || typeof value !== 'object' || !('pokemonId' in value) || !('reason' in value)
    || (value.pokemonId !== null && (!Number.isInteger(value.pokemonId) || !candidateIds.includes(value.pokemonId as number)))
    || typeof value.reason !== 'string' || !value.reason.trim() || value.reason.length > 240) {
    throw new Error('No se pudo validar la propuesta. Añade otra pista o reintenta.')
  }
  return value as Guess
}
