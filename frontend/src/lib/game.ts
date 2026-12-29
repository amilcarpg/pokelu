import demo from '../demo.json'
import clues from '../demo-riddles.json'
import { joinRiddles } from './riddles'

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

const values = (row: Entry, field: Field) => [row[field]].flat()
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

const synonyms: Record<string, string[]> = {
  ave: ['pájaro'], gato: ['felino'], rosa: ['rosado'], pequeño: ['chico'],
  aire: ['volador'], alas: ['volador']
}
function normalize(term: string) {
  return term.toLowerCase().trim().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
}

export function search(term: string) {
  return options.filter(({value}) =>
    [value, ...synonyms[value] ?? []].some(word => normalize(word) === normalize(term)))
}
