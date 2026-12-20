import { type Box3, Matrix4, type Plane, PlaneGeometry, Quaternion, Vector3 } from 'three'

/**
 * Orientation of a cap: in the plane, with local +Y along the modiolar axis (world +Y) where the
 * plane contains it, so nerve fibres in the texture run along the modiolus.
 */
export function capOrientation(plane: Plane): Quaternion {
  const normal = plane.normal.clone().normalize()
  const up = new Vector3(0, 1, 0).projectOnPlane(normal)
  if (up.lengthSq() < 1e-6) return new Quaternion().setFromUnitVectors(new Vector3(0, 0, 1), normal)
  up.normalize()
  const side = new Vector3().crossVectors(up, normal)
  return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(side, up, normal))
}

/**
 * The quad a cap is drawn with, in the cap's frame (origin at `plane.coplanarPoint`, oriented by
 * `capOrientation`): the rectangle of the plane that holds the structure's bounds, plus
 * `margin`. The stencil trims it to the cut face; the smaller it is, the fewer pixels are shaded
 * only to be thrown away, which a software renderer pays for in full. Its coordinates stay
 * those of the plane, so the cut pattern, computed from them, is the same as on a larger quad.
 */
export function capGeometry(bounds: Box3, plane: Plane, margin: number): PlaneGeometry {
  const origin = plane.coplanarPoint(new Vector3())
  const toCap = capOrientation(plane).invert()
  let minX = Infinity
  let minY = Infinity
  let maxX = -Infinity
  let maxY = -Infinity
  const corner = new Vector3()
  for (let i = 0; i < 8; i++) {
    corner
      .set(
        i & 1 ? bounds.max.x : bounds.min.x,
        i & 2 ? bounds.max.y : bounds.min.y,
        i & 4 ? bounds.max.z : bounds.min.z,
      )
      .sub(origin)
      .applyQuaternion(toCap)
    minX = Math.min(minX, corner.x)
    minY = Math.min(minY, corner.y)
    maxX = Math.max(maxX, corner.x)
    maxY = Math.max(maxY, corner.y)
  }
  const geometry = new PlaneGeometry(maxX - minX + 2 * margin, maxY - minY + 2 * margin)
  geometry.translate((minX + maxX) / 2, (minY + maxY) / 2, 0)
  return geometry
}
