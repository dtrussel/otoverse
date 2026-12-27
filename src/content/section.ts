/**
 * The mid-modiolar section: a plane through the modiolar axis, 5° from the round window azimuth
 * (see SECTION_AZIMUTH_DEG in the generator), defined by the generator. Points on its negative
 * side are clipped away.
 */
import { onSide, type EarSide } from '../domain/earSide'
import { cochleaManifest, placeOnSide, type Vec3 } from './manifest'

/** The plane on the given ear; mirroring keeps its distance from the origin. */
export function sectionPlane(side: EarSide): { normal: Vec3; constant: number } {
  const { normal, constant } = cochleaManifest.section
  return { normal: onSide(normal, side), constant }
}

/** 1 µm: generated points on the plane are rounded to 0.1 µm and may fall just behind it. */
const ON_PLANE_MM = 1e-3

/** True for points the section keeps (on the plane or its positive side). */
export function isKeptBySection(point: Readonly<Vec3>, side: EarSide): boolean {
  const { normal, constant } = sectionPlane(side)
  const [nx, ny, nz] = normal
  return nx * point[0] + ny * point[1] + nz * point[2] + constant >= -ON_PLANE_MM
}

/** Where the label of a structure or an array goes: on the cut face while the section is shown. */
export function labelAnchor(id: string, section: boolean, side: EarSide): Vec3 {
  const s = placeOnSide(id, side)
  return section ? s.sectionAnchor : s.anchor
}
