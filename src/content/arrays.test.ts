import { describe, expect, it } from 'vitest'
import { deserialize } from '../domain/deepLink'
import { createViewerState } from '../domain/viewerState'
import { ARRAY_IDS, ARRAYS } from './arrays'
import { COCHLEA_STRUCTURE_IDS, DEFAULT_DISPLAY } from './cochleaStructures'
import { arrayManifest, placeOnSide } from './manifest'
import { REFERENCES } from './references'
import { isKeptBySection, labelAnchor } from './section'

const arrays = ARRAY_IDS.map((id) => ({ id, content: ARRAYS[id], manifest: arrayManifest(id) }))

describe('electrode array content', () => {
  it('offers only arrays that were generated, under their own ids', () => {
    for (const { id, content, manifest } of arrays) {
      expect(content.id).toBe(id)
      expect(manifest.id).toBe(id)
      expect(COCHLEA_STRUCTURE_IDS as readonly string[]).not.toContain(id)
    }
  })

  it('shows every array as illustrative, with references that exist', () => {
    for (const { content } of arrays) {
      expect(content.geometry.status).toBe('illustrative')
      expect(content.geometry.note.length).toBeGreaterThan(20)
      expect(content.references.length).toBeGreaterThan(0)
      for (const ref of content.references) expect(REFERENCES).toHaveProperty(ref)
    }
  })

  it('records provenance for every array parameter', () => {
    for (const { manifest } of arrays)
      for (const [name, { status, note }] of Object.entries(manifest.parameters)) {
        expect(['sourced', 'qualitative', 'illustrative'], name).toContain(status)
        expect(note.length, name).toBeGreaterThan(10)
      }
  })

  it('numbers the contacts from the apex', () => {
    for (const { manifest } of arrays) {
      const { contacts } = manifest
      expect(contacts.map((c) => c.number)).toEqual(contacts.map((_, i) => i + 1))
      const angles = contacts.map((c) => c.angle_deg)
      expect(angles).toEqual([...angles].sort((a, b) => b - a))
    }
  })

  it('states the number and depth of the contacts as generated', () => {
    for (const { content, manifest } of arrays) {
      const text = content.details.join(' ')
      expect(text).toContain(`${manifest.contacts.length} contacts`)
      expect(text).toContain(`${manifest.contacts[0]!.angle_deg}°`)
    }
  })

  it('says of the perimodiolar array which one angle is measured, and that it is a composite', () => {
    const { note } = ARRAYS['perimodiolar-array'].geometry
    expect(note).toMatch(/only the angle of its deepest contact is measured/i)
    expect(note).toMatch(/other 21 .*spaced evenly by us/i)
    expect(note).toMatch(/two different devices/i)
  })

  it('does not rank the arrays', () => {
    for (const { content } of arrays)
      expect(JSON.stringify(content)).not.toMatch(/better|best|superior|advantage|prefer/i)
  })

  it('names no product', () => {
    for (const { content } of arrays)
      expect(JSON.stringify({ ...content, references: [] })).not.toMatch(
        /flex ?(24|26|28|soft)|contour|hifocus|med-?el|cochlear (ltd|limited)|advanced bionics|nucleus/i,
      )
  })

  it('labels an array on the part the section keeps, mirrored on the left ear', () => {
    for (const { id, manifest } of arrays) {
      for (const side of ['left', 'right'] as const)
        expect(isKeptBySection(labelAnchor(id, true, side), side)).toBe(true)
      const left = placeOnSide(id, 'left')
      expect(left.anchor[2]).toBe(-manifest.anchor[2])
      expect(left.bounds.min[2]).toBe(-manifest.bounds.max[2])
    }
  })

  it('is restored from a link, with the opacities the link writes for what covers it', () => {
    const start = createViewerState(DEFAULT_DISPLAY, ARRAY_IDS)
    const link = 'v=1&sel=lateral-wall-array&op=scala-tympani:0.15&array=lateral-wall-array'
    const state = deserialize(link, start)
    expect(state.array).toBe('lateral-wall-array')
    expect(state.selected).toBe('lateral-wall-array')
    expect(state.display['scala-tympani'].opacity).toBe(0.15)
  })
})
