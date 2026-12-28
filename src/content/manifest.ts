import { onSide, type EarSide } from '../domain/earSide'
import type { ArrayId } from './arrays'
import * as cochlea from './manifests/cochlea'
import * as lateralWallArray from './manifests/lateral-wall-array'
import * as perimodiolarArray from './manifests/perimodiolar-array'

export type Vec3 = [number, number, number]

/** What the scene needs to know to label or frame something: a structure or an array. */
export interface ManifestPlace {
  id: string
  meshName: string
  anchor: Vec3
  /** Where the label goes while the mid-modiolar section is shown: on the kept side. */
  sectionAnchor: Vec3
  bounds: { min: Vec3; max: Vec3 }
}

export interface ManifestStructure extends ManifestPlace {
  triangles: number
}

/**
 * What the app uses of the generated manifest. The parameters with their provenance notes stay out
 * of the build (`manifests/`); the tests read them from the generated file.
 */
export interface CochleaManifest {
  asset: { path: string; sha256: string; bytes: number }
  derived: Record<string, number>
  /** The mid-modiolar section plane: points with normal · p + constant < 0 are clipped. */
  section: { normal: Vec3; constant: number }
  /** The round window membrane's centre and its unit normal towards the middle ear. */
  roundWindow: { centre: Vec3; normal: Vec3 }
  structures: ManifestStructure[]
}

/** One stimulating surface of an array. */
export interface ManifestContact {
  /** From the apex: 1 is the deepest. */
  number: number
  meshName: string
  angle_deg: number
  /** The middle of the contact, on the array's centre line. */
  position: Vec3
  /** Where it lies along the basilar membrane, from the base (`frequencyFromBase`). */
  basilarMembraneFraction: number
  /** Middle of its plate, or of the one facing the modiolus if it is a pair. */
  platePosition: Vec3
}

/** An electrode array: an asset of its own, in the cochlea's frame. */
export interface ArrayManifest extends ManifestPlace {
  asset: { path: string; sha256: string; bytes: number }
  contacts: ManifestContact[]
}

export const cochleaManifest = cochlea as unknown as CochleaManifest

const ARRAY_MANIFESTS: Record<ArrayId, ArrayManifest> = {
  'lateral-wall-array': lateralWallArray as unknown as ArrayManifest,
  'perimodiolar-array': perimodiolarArray as unknown as ArrayManifest,
}

export const arrayManifest = (id: ArrayId): ArrayManifest => ARRAY_MANIFESTS[id]

/** How many contacts each array has. */
export const CONTACT_COUNTS = Object.fromEntries(
  Object.values(ARRAY_MANIFESTS).map((m) => [m.id, m.contacts.length]),
) as Record<ArrayId, number>

/** The contact of this number (1 is the deepest). */
export const arrayContact = (id: ArrayId, number: number): ManifestContact | undefined =>
  arrayManifest(id).contacts.find((c) => c.number === number)

export function manifestDerived(name: string): number {
  const value = cochleaManifest.derived[name]
  if (value === undefined) throw new Error(`Derived metric "${name}" is missing from the manifest`)
  return value
}

export function manifestStructure(id: string): ManifestStructure {
  const s = cochleaManifest.structures.find((x) => x.id === id)
  if (!s) throw new Error(`Structure "${id}" is missing from the generated manifest`)
  return s
}

/** A structure or an array on either ear: its places mirrored with the model for the other side. */
export function placeOnSide(id: string, side: EarSide): ManifestPlace {
  const place = Object.values(ARRAY_MANIFESTS).find((x) => x.id === id) ?? manifestStructure(id)
  const a = onSide(place.bounds.min, side)
  const b = onSide(place.bounds.max, side)
  return {
    ...place,
    anchor: onSide(place.anchor, side),
    sectionAnchor: onSide(place.sectionAnchor, side),
    bounds: {
      min: [a[0], a[1], Math.min(a[2], b[2])],
      max: [b[0], b[1], Math.max(a[2], b[2])],
    },
  }
}
