import { onSide, type EarSide } from '../domain/earSide'
import type { ArrayId } from './arrays'
import raw from './generated/cochlea-manifest.json'
import rawLateralWallArray from './generated/lateral-wall-array-manifest.json'
import rawPerimodiolarArray from './generated/perimodiolar-array-manifest.json'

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

export interface ManifestParameter {
  value: number
  unit: string
  status: 'sourced' | 'qualitative' | 'illustrative'
  note: string
}

/** A quantity that varies along the spiral: values at `keyframes.angles_deg`. */
export interface ManifestKeyframes {
  values: number[]
  unit: string
  status: 'sourced' | 'qualitative' | 'illustrative'
  note: string
}

export interface CochleaManifest {
  generator: { script: string; version: string }
  asset: { path: string; sha256: string; bytes: number }
  frame: Record<string, string>
  parameters: Record<string, ManifestParameter>
  keyframes: { angles_deg: number[]; parameters: Record<string, ManifestKeyframes> }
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
}

/** A single `value`, or several `values`: at `angles_deg` if given, else one per contact. */
export interface ArrayParameter extends Omit<ManifestParameter, 'value'> {
  value?: number
  values?: number[]
  angles_deg?: number[]
}

/** An electrode array: an asset of its own, in the cochlea's frame. */
export interface ArrayManifest extends ManifestPlace {
  generator: { script: string; version: string }
  asset: { path: string; sha256: string; bytes: number }
  contacts: ManifestContact[]
  parameters: Record<string, ArrayParameter>
  derived: Record<string, number>
}

export const cochleaManifest = raw as unknown as CochleaManifest

const ARRAY_MANIFESTS: Record<ArrayId, ArrayManifest> = {
  'lateral-wall-array': rawLateralWallArray as unknown as ArrayManifest,
  'perimodiolar-array': rawPerimodiolarArray as unknown as ArrayManifest,
}

export const arrayManifest = (id: ArrayId): ArrayManifest => ARRAY_MANIFESTS[id]

export function manifestParameter(name: string): ManifestParameter {
  const value = cochleaManifest.parameters[name]
  if (!value) throw new Error(`Parameter "${name}" is missing from the generated manifest`)
  return value
}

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
