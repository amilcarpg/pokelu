import { expect, test } from 'vitest'
import { joinRiddles, levels } from '../src/lib/riddles'
import demo from '../src/demo.json'
import sample from '../src/demo-riddles.json'
import catalog from '../../scripts/data/species.json'
import collection from '../../scripts/data/riddles.json'

test('CP04 verifica los 453 textos por ID y dificultad sin depender del orden', () => {
  const reversed = collection.entries.map(row => ({ ...row, riddles: [...row.riddles].reverse() })).reverse()
  const rows = joinRiddles(catalog, {...collection, entries: reversed})
  expect(rows).toHaveLength(151)
  for (const row of rows) {
    expect(row.riddles.map(r => r.difficulty)).toEqual(levels)
    expect(row.riddles).toEqual(collection.entries.find(entry => entry.id === row.id)?.riddles)
  }
})

test('CP04 rechaza errores de identidad, versión y nivel', () => {
  const bad = structuredClone(sample)
  expect(() => joinRiddles(demo, {...bad, catalogVersion: 'otra'})).toThrow()
  bad.entries[0].id = 2
  expect(() => joinRiddles(demo, bad)).toThrow()
  bad.entries[0].id = 1
  bad.entries[0].riddles[0].difficulty = 'Difícil'
  expect(() => joinRiddles(demo, bad)).toThrow()
})

test('RG03 rechaza pistas duplicadas o con el nombre de la respuesta', () => {
  const bad = structuredClone(sample)
  bad.entries[0].riddles[0].text = '¿Quién es MÍ-MO?'
  expect(() => joinRiddles(demo, bad)).toThrow()
  bad.entries[0].riddles[0].text = bad.entries[1].riddles[1].text
  expect(() => joinRiddles(demo, bad)).toThrow()
})
