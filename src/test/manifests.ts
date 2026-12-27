/** The generated manifests in full, with the provenance the app leaves out of its build. */
import type { ArrayId } from '../content/arrays'
import cochlea from '../content/generated/cochlea-manifest.json'

export interface Parameter {
  status: string
  note: string
  value?: number
  values?: number[]
}

export const COCHLEA_MANIFEST = cochlea

const arrays = import.meta.glob<{ id: string; parameters: Record<string, Parameter> }>(
  '../content/generated/*-array-manifest.json',
  { eager: true, import: 'default' },
)

export function arrayParameters(id: ArrayId): Record<string, Parameter> {
  const found = Object.values(arrays).find((m) => m.id === id)
  if (!found) throw new Error(`No generated manifest for "${id}"`)
  return found.parameters
}
