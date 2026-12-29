import demo from '../demo.json'
import clues from '../demo-riddles.json'
import { joinRiddles } from './riddles'
import { synonyms } from './vocabulary'

export const entries = joinRiddles(demo, clues)
export type Entry = typeof entries[number]

export function shuffle<T>(items: readonly T[]): T[] {
  const result = [...items]
  for (let i = result.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[result[i], result[j]] = [result[j], result[i]]
  }
  return result
}

export const dimensions = {
  colors: 'Color', types: 'Tipo', animals: 'Animal', traits: 'Rasgos',
  habitat: 'Hábitat', evolutionStage: 'Evolución', special: 'Especial', size: 'Tamaño'
}
export type Field = keyof typeof dimensions
export type Hint = { field: Field, value: string }

function values(row: Entry, field: Field) {
  const tags = field === 'traits' ? [...row.traits, row.shape] : [row[field]].flat()
  return tags.filter(tag => typeof tag === 'string' && tag.trim() !== '')
}
export const fields = Object.keys(dimensions) as Field[]
export const options = fields.flatMap(field =>
  [...new Set(entries.flatMap(row => values(row, field)))].map(value => ({field, value}))
)

export function matches(row: Entry, hints: Hint[]) {
  return fields.every(field => {
    const group = hints.filter(h => h.field === field)
    return !group.length || group.some(h => values(row, field).includes(h.value))
  })
}

function normalize(term: string) {
  return term.toLowerCase().trim().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ')
}

function indexOption(option: Hint) {
  const {field, value} = option
  const words = [value, dimensions[field] + ' ' + value, ...(synonyms[field]?.[value] ?? [])]
  return {option, words: words.map(normalize)}
}

const index = options.map(indexOption)
// Una palabra conocida puede no tener candidatos en el catálogo de muestra.
const dictionary = fields.flatMap(field =>
  Object.keys(synonyms[field]).map(value => indexOption({field, value}))
)

export function search(term: string, suggest = false) {
  const query = normalize(term)
  if (!query) return []
  const exact = index.filter(({words}) => words.includes(query))
  if (exact.length) return exact.map(({option}) => option)
  const known = dictionary.filter(({words}) => words.includes(query))
  if (known.length || !suggest || query.length < 2) return known.map(({option}) => option)
  return index.filter(({words}) => words.some(word => word.startsWith(query))).map(({option}) => option)
}
