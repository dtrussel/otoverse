import { describe, expect, it } from 'vitest'
import { emphasis, isDrawn, isEmphasised, isProminent } from './structureStyle'

describe('structure style', () => {
  it('treats only drawn, non-faint structures as prominent (cut face, outline)', () => {
    expect(isProminent({ visible: true, opacity: 0.28 })).toBe(true)
    // Tonotopy makes the scala media see-through: its cut face must not hide the map.
    expect(isProminent({ visible: true, opacity: 0.15 })).toBe(false)
    expect(isDrawn({ visible: true, opacity: 0.15 })).toBe(true)
    expect(isProminent({ visible: false, opacity: 1 })).toBe(false)
  })

  it('emphasises a structure that is selected or hovered', () => {
    expect(isEmphasised('a', { selected: 'a', hovered: null })).toBe(true)
    expect(isEmphasised('a', { selected: 'b', hovered: 'a' })).toBe(true)
    expect(isEmphasised('a', { selected: 'b', hovered: 'c' })).toBe(false)
  })

  it('emphasises the selection over the hover', () => {
    const strength = { selected: 0.3, hovered: 0.1 }
    expect(emphasis('a', { selected: 'a', hovered: 'a' }, strength)).toBe(0.3)
    expect(emphasis('a', { selected: 'b', hovered: 'a' }, strength)).toBe(0.1)
    expect(emphasis('a', { selected: null, hovered: null }, strength)).toBe(0)
  })
})
