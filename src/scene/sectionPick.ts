import {
  Box3,
  BufferGeometry,
  DoubleSide,
  Mesh,
  MeshBasicMaterial,
  type Plane,
  type Ray,
  Raycaster,
  Vector3,
} from 'three'

const raycaster = new Raycaster()
const crossing = new Vector3()
const box = new Box3()
/** Stands in for each candidate while counting, so back faces count whatever its material. */
const idle = new BufferGeometry()
const probe = new Mesh(idle, new MeshBasicMaterial({ side: DoubleSide }))

/**
 * The structure whose cut face (drawn by SectionCaps) lies under `ray`, or null.
 *
 * The point where the ray crosses the plane is inside a closed mesh exactly when the ray, past
 * that point, crosses the mesh an odd number of times. That is the same test the stencil caps
 * draw with, so picking matches what is on screen. Meshes must be closed; their own material's
 * side does not matter, as the count uses a double-sided stand-in.
 */
export function cutFaceAt<Id extends string>(
  ray: Ray,
  plane: Plane,
  candidates: readonly { id: Id; mesh: Mesh }[],
): { id: Id; mesh: Mesh; point: Vector3; distance: number } | null {
  if (!ray.intersectPlane(plane, crossing)) return null
  const distance = ray.origin.distanceTo(crossing)
  raycaster.set(ray.origin, ray.direction)
  for (const { id, mesh } of candidates) {
    const geometry = mesh.geometry
    if (!geometry.boundingBox) geometry.computeBoundingBox()
    const bounds = geometry.boundingBox
    if (!bounds || !box.copy(bounds).applyMatrix4(mesh.matrixWorld).containsPoint(crossing))
      continue
    probe.geometry = geometry
    probe.matrixWorld.copy(mesh.matrixWorld)
    const beyond = raycaster
      .intersectObject(probe, false)
      .filter((hit) => hit.distance > distance).length
    if (beyond % 2 === 1) {
      probe.geometry = idle
      return { id, mesh, point: crossing.clone(), distance }
    }
  }
  // Let go of the last geometry, so the probe never keeps a disposed model alive.
  probe.geometry = idle
  return null
}
