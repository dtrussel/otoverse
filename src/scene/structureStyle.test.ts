import { describe, expect, it } from 'vitest'
import { emphasis, hasSectionCap, isDrawn } from './structureStyle'

describe('structure style', () => {
  it('caps only cut faces of structures that are drawn and not faint', () => {
    expect(hasSectionCap({ visible: true, opacity: 0.28 })).toBe(true)
    // Tonotopy makes the scala media see-through: its cut face must not hide the map.
    expect(hasSectionCap({ visible: true, opacity: 0.15 })).toBe(false)
    expect(isDrawn({ visible: true, opacity: 0.15 })).toBe(true)
    expect(hasSectionCap({ visible: false, opacity: 1 })).toBe(false)
  })

  it('emphasises the selection over the hover', () => {
    const strength = { selected: 0.3, hovered: 0.1 }
    expect(emphasis('a', { selected: 'a', hovered: 'a' }, strength)).toBe(0.3)
    expect(emphasis('a', { selected: 'b', hovered: 'a' }, strength)).toBe(0.1)
    expect(emphasis('a', { selected: null, hovered: null }, strength)).toBe(0)
  })
})
