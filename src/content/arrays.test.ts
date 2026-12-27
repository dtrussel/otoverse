import { describe, expect, it } from 'vitest'
import { arrayParameters } from '../test/manifests'
import { deserialize } from '../domain/deepLink'
import { createViewerState } from '../domain/viewerState'
import { ARRAY_IDS, ARRAYS } from './arrays'
import { COCHLEA_STRUCTURE_IDS, DEFAULT_DISPLAY } from './cochleaStructures'
import { contactValues } from './contacts'
import { arrayContact, arrayManifest, CONTACT_COUNTS, placeOnSide } from './manifest'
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
    for (const { id } of arrays)
      for (const [name, { status, note }] of Object.entries(arrayParameters(id))) {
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

  it('gives the angle and place frequency of a contact in words', () => {
    const { contacts } = arrayManifest('lateral-wall-array')
    // 280 Hz and 11.5 kHz: worked out from the model when the array was specified.
    expect(contactValues(contacts[0]!)).toEqual({ angle: '558°', frequency: '280 Hz' })
    expect(contactValues(contacts.at(-1)!)).toEqual({ angle: '21°', frequency: '11.5 kHz' })
  })

  it('finds the contact a number stands for, on every array', () => {
    for (const { id, manifest } of arrays) {
      expect(CONTACT_COUNTS[id]).toBe(manifest.contacts.length)
      for (const contact of manifest.contacts)
        expect(arrayContact(id, contact.number)).toBe(contact)
      expect(arrayContact(id, manifest.contacts.length + 1)).toBeUndefined()
    }
  })

  it('says of every array which angles are measured; those of the lateral-wall array all are', () => {
    for (const { content } of arrays) expect(content.angles).toMatch(/measured/)
    expect(arrayParameters('lateral-wall-array').contact_angles).toMatchObject({
      status: 'sourced',
      values: arrayManifest('lateral-wall-array').contacts.map((c) => c.angle_deg),
    })
    expect(ARRAYS['lateral-wall-array'].angles).toMatch(/^All 12 angles are measured/)
  })

  it('says that only the deepest angle of the perimodiolar array is measured', () => {
    const { deepest_contact_angle, most_basal_contact_angle } =
      arrayParameters('perimodiolar-array')
    expect(deepest_contact_angle).toMatchObject({ status: 'sourced', value: 381 })
    expect(most_basal_contact_angle).toMatchObject({ status: 'illustrative' })
    expect(arrayManifest('perimodiolar-array').contacts[0]!.angle_deg).toBe(381)
    expect(ARRAYS['perimodiolar-array'].angles).toMatch(
      /^Only the deepest angle, 381°, is measured.* other 21 .*spaced evenly by us/,
    )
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
    const start = createViewerState(DEFAULT_DISPLAY, CONTACT_COUNTS)
    const link = 'v=1&sel=lateral-wall-array&op=scala-tympani:0.15&array=lateral-wall-array'
    const state = deserialize(link, start)
    expect(state.array).toBe('lateral-wall-array')
    expect(state.selected).toBe('lateral-wall-array')
    expect(state.display['scala-tympani'].opacity).toBe(0.15)
  })
})
