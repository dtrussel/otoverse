import { describe, expect, it } from 'vitest'
import {
  emphasis,
  emphasisOnPart,
  hasCutFace,
  hidesArray,
  isDrawn,
  isEmphasised,
  isLabelled,
  isProminent,
  isSingledOut,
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

describe('emphasis on the parts of an array', () => {
  const none = { selected: null, contact: null, hovered: null, hoveredContact: null }
  const id = 'lateral-wall-array' as const
  const body = { id, contact: null }
  const second = { id, contact: 2 }
  const third = { id, contact: 3 }

  it('is on all of them while the array is selected as a whole', () => {
    const state = { ...none, selected: id }
    for (const part of [body, second, third])
      expect(emphasisOnPart(part, state)).toEqual({ selected: id, hovered: null })
  })

  it('is on the selected contact and the one pointed at only', () => {
    const state = { selected: id, contact: 2, hovered: id, hoveredContact: 3 }
    expect(emphasisOnPart(body, state)).toEqual({ selected: null, hovered: null })
    expect(emphasisOnPart(second, state)).toEqual({ selected: id, hovered: null })
    expect(emphasisOnPart(third, state)).toEqual({ selected: null, hovered: id })
  })

  it('singles out a contact, not the whole array', () => {
    const state = { selected: id, contact: 2, hovered: id, hoveredContact: 3 }
    expect([body, second, third].map((p) => isSingledOut(p, state))).toEqual([false, true, true])
    const whole = { ...none, selected: id }
    expect([body, second].map((p) => isSingledOut(p, whole))).toEqual([false, false])
  })

  it('leaves structures alone', () => {
    const state = { ...none, selected: id, contact: 2, hovered: 'modiolus' as const }
    expect(emphasisOnPart({ id: 'modiolus', contact: null }, state).hovered).toBe('modiolus')
  })
})

describe('what hides an array behind it', () => {
  it('is not a see-through shell: the array is drawn over it, and picked through it', () => {
    expect(hidesArray({ visible: true, opacity: 0.2 })).toBe(false)
    expect(hidesArray({ visible: true, opacity: 0.5 })).toBe(false)
  })

  it('is a denser structure, though not opaque', () => {
    expect(hidesArray({ visible: true, opacity: 0.6 })).toBe(true)
    expect(hidesArray({ visible: true, opacity: 0.9 })).toBe(true)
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
