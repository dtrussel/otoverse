import { describe, expect, it } from 'vitest'
import { COCHLEA_STRUCTURE_IDS } from './cochleaStructures'
import { manifestStructure } from './manifest'
import { isKeptBySection, labelAnchor } from './section'
import { CAMERA_VIEWS } from './views'

describe('mid-modiolar section', () => {
  it('contains the modiolar axis', () => {
    expect(isKeptBySection([0, -5, 0])).toBe(true)
    expect(isKeptBySection([0, 5, 0])).toBe(true)
  })

  it('keeps one half of the model and clips the other', () => {
    const rw = manifestStructure('round-window').anchor
    expect(isKeptBySection(rw)).toBe(true)
    expect(isKeptBySection([-rw[0], rw[1], -rw[2]])).toBe(false)
  })

  it('frames the cut face from the clipped side', () => {
    expect(isKeptBySection(CAMERA_VIEWS.section.position)).toBe(false)
    expect(isKeptBySection(CAMERA_VIEWS.section.target)).toBe(true)
  })

  it('places every label on the kept side while the section is shown', () => {
    for (const id of COCHLEA_STRUCTURE_IDS) {
      expect(isKeptBySection(labelAnchor(id, true)), id).toBe(true)
    }
  })

  it('uses the ordinary anchors without the section', () => {
    for (const id of COCHLEA_STRUCTURE_IDS) {
      expect(labelAnchor(id, false)).toEqual(manifestStructure(id).anchor)
    }
  })
})
