import { Box3, Plane, Vector3 } from 'three'
import { describe, expect, it } from 'vitest'
import { capGeometry, capOrientation } from './capGeometry'

/** Where a world point lands in the cap's own plane coordinates (the cut pattern's millimetres). */
function inCap(point: Vector3, plane: Plane) {
  const origin = plane.coplanarPoint(new Vector3())
  return point.clone().sub(origin).applyQuaternion(capOrientation(plane).invert())
}

describe('capGeometry', () => {
  it('covers only the part of the plane inside the bounds, in the cap frame', () => {
    const plane = new Plane(new Vector3(0, 0, 1), 0)
    const geometry = capGeometry(new Box3(new Vector3(1, 2, -1), new Vector3(3, 5, 1)), plane, 0)
    geometry.computeBoundingBox()
    const { min, max } = geometry.boundingBox ?? new Box3()
    expect([min.x, min.y, max.x, max.y]).toEqual([1, 2, 3, 5])
    expect([min.z, max.z]).toEqual([0, 0])
  })

  it('holds every point where an oblique plane cuts the bounds', () => {
    const plane = new Plane(new Vector3(1, 0.2, 0.6).normalize(), -0.4)
    const bounds = new Box3(new Vector3(-1, -2, -0.5), new Vector3(2, 1.5, 3))
    const geometry = capGeometry(bounds, plane, 0)
    geometry.computeBoundingBox()
    const rect = geometry.boundingBox ?? new Box3()
    let inside = 0
    for (let i = 0; i < 2000; i++) {
      const p = new Vector3(Math.random(), Math.random(), Math.random())
        .multiply(bounds.getSize(new Vector3()))
        .add(bounds.min)
      plane.projectPoint(p, p)
      if (!bounds.containsPoint(p)) continue
      inside++
      const q = inCap(p, plane)
      expect(Math.abs(q.z)).toBeLessThan(1e-9)
      expect(q.x).toBeGreaterThanOrEqual(rect.min.x - 1e-9)
      expect(q.x).toBeLessThanOrEqual(rect.max.x + 1e-9)
      expect(q.y).toBeGreaterThanOrEqual(rect.min.y - 1e-9)
      expect(q.y).toBeLessThanOrEqual(rect.max.y + 1e-9)
    }
    expect(inside).toBeGreaterThan(100)
  })

  it('adds the margin on every side', () => {
    const plane = new Plane(new Vector3(0, 0, 1), 0)
    const geometry = capGeometry(new Box3(new Vector3(0, 0, -1), new Vector3(1, 1, 1)), plane, 0.25)
    geometry.computeBoundingBox()
    const { min, max } = geometry.boundingBox ?? new Box3()
    expect([min.x, min.y, max.x, max.y]).toEqual([-0.25, -0.25, 1.25, 1.25])
  })
})
