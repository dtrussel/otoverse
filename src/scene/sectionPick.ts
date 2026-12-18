import { Box3, type Mesh, type Plane, type Ray, Raycaster, Vector3 } from 'three'

const raycaster = new Raycaster()
const crossing = new Vector3()
const box = new Box3()

/**
 * The structure whose cut face (drawn by SectionCaps) lies under `ray`, or null.
 *
 * The point where the ray crosses the plane is inside a closed mesh exactly when the ray, past
 * that point, crosses the mesh an odd number of times. That is the same test the stencil caps
 * draw with, so picking matches what is on screen. Meshes must be closed and use a double-sided
 * material, so that the raycaster reports back faces too.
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
    const beyond = raycaster
      .intersectObject(mesh, false)
      .filter((hit) => hit.distance > distance).length
    if (beyond % 2 === 1) return { id, mesh, point: crossing.clone(), distance }
  }
  return null
}
