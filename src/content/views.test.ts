import { describe, expect, it } from 'vitest'
import { cochleaManifest, manifestStructure } from './manifest'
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
