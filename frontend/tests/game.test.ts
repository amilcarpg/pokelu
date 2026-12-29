import { expect, test } from 'vitest'
import { shuffle, matches, search, entries, fields, options } from '../src/lib/game'

test('CP01 conserva 151 elementos únicos', () => {
  const ids = Array.from({length:151}, (_,i) => i + 1)
  expect(shuffle(ids).sort((a,b) => a-b)).toEqual(ids)
})
test('CP05 OR por dimensión, AND entre dimensiones', () => {
  const colors = [...search('azul'), ...search('rosa')]
  expect(entries.filter(row => matches(row, colors))).toHaveLength(2)
  expect(entries.filter(row => matches(row, [...colors, ...search('gato')]))).toEqual([entries[1]])
  expect(entries.filter(row => matches(row, [...colors, ...search('ave')]))).toHaveLength(0)
})
test('CP07 términos completos, sinónimos y ambigüedad', () => {
  expect(search(' PAJARO ')).toEqual(search('ave'))
  expect(search('paja')).toEqual([])
  expect(search('volador')).toHaveLength(2)
  expect(search('  CON   OREJAS largas  ')).toEqual(search('orejudo'))
  expect(search('paja', true)).toEqual(search('ave'))
  expect(search('me gusta el gato')).toEqual([])
  expect(search('inexistente', true)).toEqual([])
  expect(search('forma redonda')).toEqual([{field:'traits',value:'redonda'}])
  expect(search('felino')).toEqual(search('michi'))
})

test('CP05 las ocho dimensiones tienen valores accesibles por el buscador', () => {
  expect(fields).toHaveLength(8)
  for (const field of fields) {
    const available = options.filter(o => o.field === field)
    expect(available.length).toBeGreaterThan(0)
    for (const option of available) {
      expect(search(option.value)).toContainEqual(option)
      expect(entries.some(row => matches(row,[option]))).toBe(true)
    }
  }
})

test('CP07 una pista conocida puede no tener candidatos', () => {
  for (const term of ['caballo','fuego','grande']) {
    const hints = search(term)
    expect(hints).toHaveLength(1)
    expect(entries.filter(row => matches(row,hints))).toEqual([])
  }
})
