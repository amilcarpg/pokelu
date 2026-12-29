export const levels = ['Fácil', 'Intermedia', 'Difícil'] as const
type Collection<T> = { schemaVersion: number, catalogVersion: string, entries: T[] }
type Group = { id: number, riddles: {difficulty: string, text: string}[] }

function normalized(text: string) {
  return text.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '')
}

export function joinRiddles<T extends {id: number, name: string}>(
  catalog: Collection<T>, clues: Collection<Group>
) {
  if (catalog.schemaVersion !== 1 || clues.schemaVersion !== 1 ||
      !catalog.catalogVersion || catalog.catalogVersion !== clues.catalogVersion) {
    throw new Error('Versiones incompatibles')
  }
  const byId = new Map(clues.entries.map(group => [group.id, group.riddles]))
  if (!catalog.entries.length || byId.size !== clues.entries.length ||
      byId.size !== catalog.entries.length) throw new Error('Colección incompleta o duplicada')

  const seen = new Set<string>()
  return catalog.entries.map(row => {
    const group = byId.get(row.id)
    byId.delete(row.id)
    if (!Number.isInteger(row.id) || !group || group.length !== levels.length) {
      throw new Error('Faltan pistas para el ID ' + row.id)
    }
    const riddles = levels.map(difficulty => {
      const text = group.find(clue => clue.difficulty === difficulty)?.text?.trim()
      const key = normalized(text ?? '')
      if (!text || !key || key.includes(normalized(row.name)) || seen.has(key)) {
        throw new Error('Pista inválida para el ID ' + row.id)
      }
      seen.add(key)
      return {difficulty, text}
    })
    return {...row, riddles}
  })
}
