import { describe, expect, it } from 'vitest'
import { deserialize, serialize } from '../domain/deepLink'
import { createViewerState } from '../domain/viewerState'
import { COCHLEA_STRUCTURE_IDS, COCHLEA_STRUCTURES, DEFAULT_DISPLAY } from './cochleaStructures'
import { COCHLEA_MANIFEST } from '../test/manifests'
import { cochleaManifest, manifestDerived, placeOnSide } from './manifest'
import referencesDoc from '../../docs/science/references.md?raw'
import { REFERENCES } from './references'

/** The lines of a `## ` section of docs/science/references.md. */
function referencesSection(title: string): string[] {
  return (referencesDoc.split(`\n## ${title}\n`)[1]?.split('\n## ')[0] ?? '').split('\n')
}

/** The rows of docs/science/references.md's list: id → how it was verified (the cell's text). */
function documentedReferences(): Record<string, string> {
  const rows: Record<string, string> = {}
  for (const line of referencesSection('List')) {
    const cells = line.split('|').map((c) => c.trim())
    const id = cells[1] ?? ''
    if (!/^[a-z][a-z0-9]*$/.test(id) || id === 'id') continue
    rows[id] = cells[cells.length - 2] ?? ''
  }
  return rows
}

/** The rows of references.md's "Full text not read" table: id → [why, what rests on less]. */
function flaggedReferences(): Record<string, string[]> {
  const rows: Record<string, string[]> = {}
  for (const line of referencesSection('Full text not read')) {
    const cells = line.split('|').map((c) => c.trim())
    const id = cells[1] ?? ''
    if (!/^[a-z][a-z0-9]*$/.test(id)) continue
    rows[id] = cells.slice(2, -1)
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

  it('links every reference to its DOI or PubMed record, not to a search', () => {
    for (const ref of Object.values(REFERENCES))
      expect(ref.url).toMatch(/^https:\/\/(doi\.org\/10\.\S+|pubmed\.ncbi\.nlm\.nih\.gov\/\d+\/)$/)
  })

  it('flags, with a reason, every reference whose full text was not read', () => {
    const flagged = flaggedReferences()
    const notFullText = Object.values(REFERENCES)
      .filter((ref) => ref.verified !== 'values-from-full-text')
      .map((ref) => ref.id)
    expect(Object.keys(flagged).sort()).toEqual(notFullText.sort())
    for (const cells of Object.values(flagged)) {
      expect(cells).toHaveLength(2)
      for (const cell of cells) expect(cell.length).toBeGreaterThan(10)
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
    expect(COCHLEA_MANIFEST.frame.units).toBe('mm')
    for (const param of Object.values(COCHLEA_MANIFEST.parameters)) {
      expect(['sourced', 'qualitative', 'illustrative']).toContain(param.status)
    }
    for (const frames of Object.values(COCHLEA_MANIFEST.keyframes.parameters)) {
      expect(['sourced', 'qualitative', 'illustrative']).toContain(frames.status)
      expect(frames.values).toHaveLength(COCHLEA_MANIFEST.keyframes.angles_deg.length)
    }
  })

  it('shows the angular length the model was generated with', () => {
    // The app derives it from the turns, as the parameters stay out of its build.
    expect(Math.round(manifestDerived('turns') * 360)).toBe(
      COCHLEA_MANIFEST.parameters.angular_length.value,
    )
  })

  it("quotes the basilar membrane's modelled length as the generated model has it", () => {
    // The note says "about 34 mm": the manifest's length, rounded to the millimetre.
    const length = Math.round(manifestDerived('basilarMembraneLength_mm'))
    expect(COCHLEA_STRUCTURES['basilar-membrane'].geometry.note).toContain(
      `Its modelled length, about ${length} mm`,
    )
  })

  it("quotes the round window's fitted size as the generated model has it", () => {
    const long = manifestDerived('roundWindowLongAxisFittedToModel_mm')
    const short = manifestDerived('roundWindowShortAxisFittedToModel_mm')
    expect(COCHLEA_STRUCTURES['round-window'].geometry.note).toContain(
      `its size, about ${long} × ${short} mm`,
    )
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

describe('structures on either side', () => {
  it('mirrors anchors and bounds, with the bounds still in order', () => {
    for (const { id } of cochleaManifest.structures) {
      const right = placeOnSide(id, 'right')
      const left = placeOnSide(id, 'left')
      expect(right, id).toEqual(cochleaManifest.structures.find((s) => s.id === id))
      expect(left.anchor[2] + right.anchor[2], id).toBe(0)
      expect(left.bounds.min[2] + right.bounds.max[2], id).toBe(0)
      expect(left.bounds.max[2] + right.bounds.min[2], id).toBe(0)
    }
  })
})
