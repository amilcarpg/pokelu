import { expect, test } from 'vitest'
import { audioRange } from '../worker/audio-range'

test('V2-CP01 audio offline: rangos de Safari, sufijo y solicitud completa', async () => {
  const source = () => new Response(new Uint8Array([1, 2, 3, 4, 5]), { headers: { 'Content-Type': 'audio/wav' } })
  const complete = await audioRange(source(), null)
  expect(complete.status).toBe(200)
  const head = await audioRange(source(), 'bytes=0-1')
  expect(head.status).toBe(206)
  expect(head.headers.get('Content-Range')).toBe('bytes 0-1/5')
  expect([...new Uint8Array(await head.arrayBuffer())]).toEqual([1, 2])
  const tail = await audioRange(source(), 'bytes=-2')
  expect([...new Uint8Array(await tail.arrayBuffer())]).toEqual([4, 5])
  expect((await audioRange(source(), 'bytes=2-')).headers.get('Content-Length')).toBe('3')
  for (const range of ['bytes=9-', 'bytes=3-1', 'bytes=-0', 'bytes=-', 'bytes=0-1,3-4']) {
    expect((await audioRange(source(), range)).status).toBe(416)
  }
})
