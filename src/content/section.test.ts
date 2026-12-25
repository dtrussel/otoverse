import { describe, expect, it } from 'vitest'
import { COCHLEA_STRUCTURE_IDS } from './cochleaStructures'
import { structureOnSide } from './manifest'
import { EAR_SIDES } from '../domain/earSide'
import { isKeptBySection, labelAnchor } from './section'
import { cameraPose } from './views'

describe.each(EAR_SIDES)('mid-modiolar section of a %s ear', (side) => {
  const kept = (p: readonly [number, number, number]) => isKeptBySection(p, side)

  it('contains the modiolar axis', () => {
    expect(kept([0, -5, 0])).toBe(true)
    expect(kept([0, 5, 0])).toBe(true)
  })

  it('keeps one half of the model and clips the other', () => {
    const rw = structureOnSide('round-window', side).anchor
    expect(kept(rw)).toBe(true)
    expect(kept([-rw[0], rw[1], -rw[2]])).toBe(false)
  })

  it('frames the cut face from the clipped side', () => {
    for (const id of ['section', 'section-detail'] as const) {
      expect(kept(cameraPose(id, side).position), id).toBe(false)
      expect(kept(cameraPose(id, side).target), id).toBe(true)
    }
  })

  it('places every label on the kept side while the section is shown', () => {
    for (const id of COCHLEA_STRUCTURE_IDS) {
      expect(kept(labelAnchor(id, true, side)), id).toBe(true)
    }
  })

  it('uses the ordinary anchors without the section', () => {
    for (const id of COCHLEA_STRUCTURE_IDS) {
      expect(labelAnchor(id, false, side)).toEqual(structureOnSide(id, side).anchor)
    }
  })
})
