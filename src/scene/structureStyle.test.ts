import { describe, expect, it } from 'vitest'
import {
  emphasis,
  hasCutFace,
  isDrawn,
  isEmphasised,
  isLabelled,
  isProminent,
} from './structureStyle'

describe('structure style', () => {
  it('treats only drawn, non-faint structures as prominent (cut face, outline)', () => {
    expect(isProminent({ visible: true, opacity: 0.28 })).toBe(true)
    // Tonotopy makes the scala media see-through: its cut face must not hide the map.
    expect(isProminent({ visible: true, opacity: 0.15 })).toBe(false)
    expect(isDrawn({ visible: true, opacity: 0.15 })).toBe(true)
    expect(isProminent({ visible: false, opacity: 1 })).toBe(false)
  })

  it('gives a cut face to prominent structures, and to solid ones at any opacity', () => {
    const faint = { visible: true, opacity: 0.15 }
    expect(hasCutFace(faint, { solidCutFace: false })).toBe(false)
    // Faint bone still reads as bone in section: the canals show as tunnels in it.
    expect(hasCutFace(faint, { solidCutFace: true })).toBe(true)
    expect(hasCutFace({ visible: true, opacity: 0.28 }, { solidCutFace: false })).toBe(true)
    expect(hasCutFace({ visible: false, opacity: 1 }, { solidCutFace: true })).toBe(false)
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

describe('isLabelled', () => {
  const rest = { visible: true, closeUp: false, selected: null, hovered: null }

  it('labels visible structures, not hidden ones', () => {
    expect(isLabelled('modiolus', rest)).toBe(true)
    expect(isLabelled('modiolus', { ...rest, visible: false })).toBe(false)
  })

  it('labels the micro-structures in the Section close-up, or when selected or hovered', () => {
    for (const id of ['organ-of-corti', 'tectorial-membrane'] as const) {
      expect(isLabelled(id, rest)).toBe(false)
      expect(isLabelled(id, { ...rest, closeUp: true })).toBe(true)
      expect(isLabelled(id, { ...rest, selected: id })).toBe(true)
      expect(isLabelled(id, { ...rest, hovered: id })).toBe(true)
      expect(isLabelled(id, { ...rest, closeUp: true, visible: false })).toBe(false)
    }
  })
})
