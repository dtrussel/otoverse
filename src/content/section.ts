/**
 * The mid-modiolar section: a plane through the modiolar axis, 5° from the round window azimuth
 * (see SECTION_AZIMUTH_DEG in the generator), defined by the generator. Points on its negative
 * side are clipped away.
 */
import { cochleaManifest, manifestStructure, type Vec3 } from './manifest'

export const SECTION_PLANE = cochleaManifest.section

/** 1 µm: generated points on the plane are rounded to 0.1 µm and may fall just behind it. */
const ON_PLANE_MM = 1e-3

/** True for points the section keeps (on the plane or its positive side). */
export function isKeptBySection(point: Readonly<Vec3>): boolean {
  const [nx, ny, nz] = SECTION_PLANE.normal
  return nx * point[0] + ny * point[1] + nz * point[2] + SECTION_PLANE.constant >= -ON_PLANE_MM
}

/** Where a structure's label goes: on the cut face while the section is shown. */
export function labelAnchor(id: string, section: boolean): Vec3 {
  const s = manifestStructure(id)
  return section ? s.sectionAnchor : s.anchor
}
