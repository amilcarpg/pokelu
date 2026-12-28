import { expect, test } from 'vitest'
import { shuffle, matches, search, entries } from '../src/lib/game'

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
})
