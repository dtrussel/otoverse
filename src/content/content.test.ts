import { describe, expect, it } from 'vitest'
import { COCHLEA_STRUCTURE_IDS, COCHLEA_STRUCTURES } from './cochleaStructures'
import { cochleaManifest } from './manifest'
import { REFERENCES } from './references'

describe('cochlea content', () => {
  it('describes exactly the structures present in the generated model', () => {
    const meshIds = cochleaManifest.structures.map((s) => s.id).sort()
    expect([...COCHLEA_STRUCTURE_IDS].sort()).toEqual(meshIds)
  })

  it('cites only references that exist in the bibliography', () => {
    for (const s of Object.values(COCHLEA_STRUCTURES)) {
      for (const ref of s.references) expect(REFERENCES).toHaveProperty(ref)
    }
  })

  it('declares the geometric status of every structure', () => {
    for (const s of Object.values(COCHLEA_STRUCTURES)) {
      expect(['research-informed', 'illustrative']).toContain(s.geometry.status)
      expect(s.geometry.note.length).toBeGreaterThan(20)
    }
  })

  it('names a fluid exactly for the fluid structures', () => {
    for (const s of Object.values(COCHLEA_STRUCTURES)) {
      expect(s.fluid !== undefined).toBe(s.tissue === 'fluid')
    }
  })

  it('uses millimetres and records provenance for every model parameter', () => {
    expect(cochleaManifest.frame.units).toBe('mm')
    for (const param of Object.values(cochleaManifest.parameters)) {
      expect(['sourced', 'qualitative', 'illustrative']).toContain(param.status)
    }
  })
})
