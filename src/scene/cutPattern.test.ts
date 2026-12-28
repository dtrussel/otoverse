import { describe, expect, it } from 'vitest'
import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'

const cutPattern = (id: CochleaStructureId) => COCHLEA_STRUCTURES[id].cutPattern
const ids = Object.keys(COCHLEA_STRUCTURES) as CochleaStructureId[]

describe('cut-face pattern', () => {
  it('leaves fluid spaces plain', () => {
    for (const id of ids.filter((i) => COCHLEA_STRUCTURES[i].tissue === 'fluid')) {
      expect(cutPattern(id).kind).toBe('plain')
    }
  })

  it('gives bone a lamellar grain', () => {
    for (const id of ['otic-capsule', 'modiolus', 'osseous-spiral-lamina'] as const) {
      expect(cutPattern(id).kind).toBe('bone')
    }
  })

  it('tells the soft tissues apart as in a histological illustration', () => {
    expect(cutPattern('spiral-ligament').kind).toBe('fibrous')
    expect(cutPattern('spiral-limbus').kind).toBe('fibrous')
    expect(cutPattern('stria-vascularis').kind).toBe('cellular')
    expect(cutPattern('spiral-ganglion').kind).toBe('cellular')
    expect(cutPattern('cochlear-nerve').kind).toBe('fibres')
  })

  it('draws ganglion cell bodies larger than the cells of the stria', () => {
    expect(cutPattern('spiral-ganglion').scale).toBeGreaterThan(
      cutPattern('stria-vascularis').scale,
    )
  })

  it('keeps every pattern subtle, so the key colour still reads', () => {
    for (const id of ids) {
      const { kind, strength } = cutPattern(id)
      expect(strength).toBeGreaterThanOrEqual(0)
      expect(strength).toBeLessThanOrEqual(0.3)
      if (kind === 'plain') expect(strength).toBe(0)
      else expect(strength).toBeGreaterThan(0)
    }
  })
})
