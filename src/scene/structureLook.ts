import { Color } from 'three'
import type { Tissue } from '../content/cochleaStructures'

/**
 * How a resting structure departs from its key colour: the hue is kept, so the model still
 * matches the colour dots in the structures panel, while saturation and lightness move toward
 * the look of the tissue (ivory bone, pale fluid, …).
 */
const TINT: Record<Tissue, { saturation: number; lightness: number; toward: number }> = {
  bone: { saturation: 0.95, lightness: 0.84, toward: 0.2 },
  fluid: { saturation: 0.9, lightness: 0.72, toward: 0.15 },
  membrane: { saturation: 1, lightness: 0.62, toward: 0.12 },
  'soft-tissue': { saturation: 0.7, lightness: 0.62, toward: 0.25 },
}

/**
 * The surface colour of a structure. Emphasised (selected or hovered) structures show their key
 * colour at full strength; resting ones are tinted toward their tissue.
 */
export function surfaceColor(key: string, tissue: Tissue, emphasised: boolean): string {
  if (emphasised) return key
  const { saturation, lightness, toward } = TINT[tissue]
  const { h, s, l } = new Color(key).getHSL({ h: 0, s: 0, l: 0 })
  return `#${new Color().setHSL(h, s * saturation, l + (lightness - l) * toward).getHexString()}`
}

/** Physically based material response per tissue (MeshPhysicalMaterial parameters). */
export interface TissueMaterial {
  roughness: number
  clearcoat: number
  clearcoatRoughness: number
  sheen: number
  sheenRoughness: number
  ior: number
}

export const TISSUE_MATERIAL: Record<Tissue, TissueMaterial> = {
  // Matte, slightly dusty compact bone.
  bone: {
    roughness: 0.78,
    clearcoat: 0.05,
    clearcoatRoughness: 0.6,
    sheen: 0.35,
    sheenRoughness: 0.8,
    ior: 1.5,
  },
  // Glassy fluid: sharp highlights on a smooth wet surface.
  fluid: {
    roughness: 0.18,
    clearcoat: 1,
    clearcoatRoughness: 0.08,
    sheen: 0.2,
    sheenRoughness: 0.4,
    ior: 1.33,
  },
  // Thin, moist membranes: soft sheen.
  membrane: {
    roughness: 0.45,
    clearcoat: 0.5,
    clearcoatRoughness: 0.25,
    sheen: 0.6,
    sheenRoughness: 0.5,
    ior: 1.4,
  },
  // Soft tissue: velvety, moist.
  'soft-tissue': {
    roughness: 0.55,
    clearcoat: 0.35,
    clearcoatRoughness: 0.3,
    sheen: 0.8,
    sheenRoughness: 0.45,
    ior: 1.4,
  },
}
