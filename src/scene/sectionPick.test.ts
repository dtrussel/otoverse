import {
  BoxGeometry,
  DoubleSide,
  FrontSide,
  Mesh,
  MeshBasicMaterial,
  Plane,
  Ray,
  Vector3,
} from 'three'
import { describe, expect, it } from 'vitest'
import { cutFaceAt } from './sectionPick'

const cube = (x: number, side: typeof DoubleSide | typeof FrontSide = DoubleSide) => {
  const mesh = new Mesh(new BoxGeometry(2, 2, 2), new MeshBasicMaterial({ side }))
  mesh.position.x = x
  mesh.updateMatrixWorld()
  return mesh
}
// Keeps z >= 0; the camera looks from the clipped side.
const plane = new Plane(new Vector3(0, 0, 1), 0)
const candidates = [
  { id: 'left', mesh: cube(-3) },
  { id: 'right', mesh: cube(3) },
]
const rayAt = (x: number, y = 0.3) => new Ray(new Vector3(x, y, -10), new Vector3(0, 0, 1))

describe('cutFaceAt', () => {
  it('finds the closed mesh the ray crosses the plane in', () => {
    const hit = cutFaceAt(rayAt(3.4), plane, candidates)
    expect(hit?.id).toBe('right')
    expect(hit?.point.z).toBeCloseTo(0)
    expect(hit?.distance).toBeCloseTo(10)
    expect(cutFaceAt(rayAt(-2.5), plane, candidates)?.id).toBe('left')
  })

  it('finds nothing between the meshes or for a ray parallel to the plane', () => {
    expect(cutFaceAt(rayAt(0), plane, candidates)).toBeNull()
    const parallel = new Ray(new Vector3(-10, 0.3, -0.5), new Vector3(1, 0, 0))
    expect(cutFaceAt(parallel, plane, candidates)).toBeNull()
  })

  it('works for oblique rays', () => {
    const dir = new Vector3(0.2, 0.1, 1).normalize()
    const origin = new Vector3(3, 0, 0).addScaledVector(dir, -10)
    expect(cutFaceAt(new Ray(origin, dir), plane, candidates)?.id).toBe('right')
  })

  it('counts crossings whatever side the mesh is drawn with', () => {
    // A shell drawn front-side only must still be found: its back faces bound the cut face too.
    const front = [{ id: 'front', mesh: cube(3, FrontSide) }]
    expect(cutFaceAt(rayAt(3.4), plane, front)?.id).toBe('front')
  })
})
