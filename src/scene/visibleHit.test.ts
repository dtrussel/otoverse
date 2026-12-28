import { describe, expect, it } from 'vitest'
import { visibleHit } from './visibleHit'

const hit = (
  name: string,
  opacity: number,
  { visible = true, array = false, contact = null as number | null, distance = 0 } = {},
) => ({
  name,
  display: { visible, opacity },
  array,
  contact,
  distance,
})
const array = hit('array', 1, { array: true })
const picked = (...hits: ReturnType<typeof hit>[]) => visibleHit(hits)?.name ?? null

describe('what lies under the pointer', () => {
  it('is the nearest structure, past hidden ones and faint shells', () => {
    expect(picked(hit('near', 1), hit('far', 1))).toBe('near')
    expect(picked(hit('hidden', 1, { visible: false }), hit('faint', 0.15), hit('far', 0.3))).toBe(
      'far',
    )
    expect(picked(hit('faint', 0.15))).toBeNull()
  })

  it('is the array seen through a see-through shell', () => {
    expect(picked(hit('shell', 0.28), array)).toBe('array')
    expect(picked(hit('shell', 0.28), hit('hidden', 1, { visible: false }), array)).toBe('array')
  })

  it('is not the array behind something opaque, seen or not through a shell', () => {
    expect(picked(hit('bone', 1), array)).toBe('bone')
    expect(picked(hit('shell', 0.28), hit('bone', 1), array)).toBe('shell')
    expect(picked(hit('dense', 0.85), array)).toBe('dense')
  })

  it("is the contact seen through the array's silicone, but not one on another turn", () => {
    const contact = (distance: number) => hit('contact', 1, { array: true, contact: 5, distance })
    expect(picked(array, contact(0.7))).toBe('contact')
    expect(picked(hit('shell', 0.28), array, contact(0.7))).toBe('contact')
    expect(picked(array, contact(2))).toBe('array')
    expect(picked(array, hit('bone', 1, { distance: 0.5 }), contact(0.7))).toBe('array')
  })
})
