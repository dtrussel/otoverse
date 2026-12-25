import { onSide, type EarSide } from '../domain/earSide'
import raw from './generated/cochlea-manifest.json'

export type Vec3 = [number, number, number]

export interface ManifestStructure {
  id: string
  meshName: string
  anchor: Vec3
  /** Where the label goes while the mid-modiolar section is shown: on the kept side. */
  sectionAnchor: Vec3
  bounds: { min: Vec3; max: Vec3 }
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

export const cochleaManifest = raw as unknown as CochleaManifest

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

/** The same on either ear: its places mirrored with the model for the other side. */
export function structureOnSide(id: string, side: EarSide): ManifestStructure {
  const s = manifestStructure(id)
  const a = onSide(s.bounds.min, side)
  const b = onSide(s.bounds.max, side)
  return {
    ...s,
    anchor: onSide(s.anchor, side),
    sectionAnchor: onSide(s.sectionAnchor, side),
    bounds: {
      min: [a[0], a[1], Math.min(a[2], b[2])],
      max: [b[0], b[1], Math.max(a[2], b[2])],
    },
  }
}
