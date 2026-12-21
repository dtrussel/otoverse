import { describe, expect, it } from 'vitest'
import { cochleaManifest, manifestStructure } from './manifest'
import { SECTION_VIEWS, VIEW_IDS } from '../domain/views'
import { CAMERA_VIEWS } from './views'

const sub = (a: number[], b: number[]) => a.map((x, i) => x - (b[i] ?? 0))
const dot = (a: number[], b: number[]) => a.reduce((s, x, i) => s + x * (b[i] ?? 0), 0)
const norm = (a: number[]) => Math.sqrt(dot(a, a))

describe('camera views', () => {
  it('frames the round window from the middle-ear side of its membrane', () => {
    const view = CAMERA_VIEWS['round-window']
    const { centre, normal } = cochleaManifest.roundWindow
    expect(view.target).toEqual(manifestStructure('round-window').anchor)
    expect(norm(sub(view.target, centre))).toBeLessThan(0.05)
    const eye = sub(view.position, view.target)
    // Looking at its outer face, within 45° of square on, from far enough to see the base round it.
    expect(dot(eye, normal) / norm(eye)).toBeGreaterThan(Math.cos(Math.PI / 4))
    expect(norm(eye)).toBeGreaterThan(6)
    expect(norm(eye)).toBeLessThan(15)
  })
})

describe('view narrations', () => {
  const narrations = VIEW_IDS.map((id) => CAMERA_VIEWS[id].narration)

  it('describes every view in full sentences, for screen readers', () => {
    for (const id of VIEW_IDS) {
      const { narration, description } = CAMERA_VIEWS[id]
      expect(narration, id).toMatch(/^[A-Z].*\.$/s)
      // More than the button's tooltip: what can be seen from there.
      expect(narration.length, id).toBeGreaterThan(description.length + 40)
    }
  })

  it('gives each view its own description', () => {
    expect(new Set(narrations).size).toBe(VIEW_IDS.length)
  })

  it('tells a screen-reader user when a view shows the cut face', () => {
    for (const id of [...SECTION_VIEWS, 'section' as const]) {
      expect(CAMERA_VIEWS[id].narration, id).toMatch(/section|cut face/i)
    }
  })
})
