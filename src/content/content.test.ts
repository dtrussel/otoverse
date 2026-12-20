import { describe, expect, it } from 'vitest'
import { deserialize, serialize } from '../domain/deepLink'
import { createViewerState } from '../domain/viewerState'
import { COCHLEA_STRUCTURE_IDS, COCHLEA_STRUCTURES, DEFAULT_DISPLAY } from './cochleaStructures'
import { cochleaManifest } from './manifest'
import referencesDoc from '../../docs/science/references.md?raw'
import { REFERENCES } from './references'

/** The rows of docs/science/references.md's list: id → how it was verified (the cell's text). */
function documentedReferences(): Record<string, string> {
  const rows: Record<string, string> = {}
  for (const line of referencesDoc.split('\n')) {
    const cells = line.split('|').map((c) => c.trim())
    const id = cells[1] ?? ''
    if (!/^[a-z][a-z0-9]*$/.test(id) || id === 'id') continue
    rows[id] = cells[cells.length - 2] ?? ''
  }
  return rows
}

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

  it('lists every documented reference in the bibliography, verified as documented', () => {
    const documented = documentedReferences()
    expect(Object.keys(documented).sort()).toEqual(Object.keys(REFERENCES).sort())
    // A row may give levels per value ("values-from-abstract (96 %); values-from-full-text …").
    for (const [id, ref] of Object.entries(REFERENCES))
      expect(documented[id]).toContain(ref.verified)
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
    for (const frames of Object.values(cochleaManifest.keyframes.parameters)) {
      expect(['sourced', 'qualitative', 'illustrative']).toContain(frames.status)
      expect(frames.values).toHaveLength(cochleaManifest.keyframes.angles_deg.length)
    }
  })

  it('restores deep links written before a structure was added unchanged', () => {
    // Links only record differences from the defaults: a new structure keeps its default.
    const links = [
      'v=1&view=apical&sel=basilar-membrane&hide=modiolus,round-window&op=scala-vestibuli:0.6&tono=1',
      'v=1&view=section&op=modiolus:0.5&labels=0&sec=1',
    ]
    for (const link of links) {
      const state = deserialize(link, createViewerState(DEFAULT_DISPLAY))
      expect(state.display['otic-capsule']).toEqual(DEFAULT_DISPLAY['otic-capsule'])
      expect(serialize(state)).toBe(link)
    }
  })
})
