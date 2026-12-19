import { Color } from 'three'
import {
  COCHLEA_STRUCTURES,
  type CochleaStructureId,
  type StructureContent,
  type Tissue,
} from '../content/cochleaStructures'

/**
 * How a resting structure departs from its key colour: the hue is kept, so the model still
 * matches the colour dots in the structures panel, while saturation and lightness move toward
 * the look of the tissue (ivory bone, pale fluid, …).
 */
interface Tint {
  /** Factor applied to the key colour's saturation. */
  saturationScale: number
  /** Lightness the tissue pulls toward (HSL, 0–1). */
  targetLightness: number
  /** How far the lightness moves from the key colour toward the target (0–1). */
  lightnessBlend: number
}

const TINT: Record<Tissue, Tint> = {
  bone: { saturationScale: 0.95, targetLightness: 0.84, lightnessBlend: 0.2 },
  fluid: { saturationScale: 0.9, targetLightness: 0.72, lightnessBlend: 0.15 },
  membrane: { saturationScale: 1, targetLightness: 0.62, lightnessBlend: 0.12 },
  'soft-tissue': { saturationScale: 0.7, targetLightness: 0.62, lightnessBlend: 0.25 },
}

/**
 * The surface colour of a structure. Emphasised (selected or hovered) structures show their key
 * colour at full strength; resting ones are tinted toward their tissue.
 */
export function surfaceColor(
  { color, tissue }: Pick<StructureContent, 'color' | 'tissue'>,
  emphasised: boolean,
): string {
  if (emphasised) return color
  const { saturationScale, targetLightness, lightnessBlend } = TINT[tissue]
  const { h, s, l } = new Color(color).getHSL({ h: 0, s: 0, l: 0 })
  const lightness = l + (targetLightness - l) * lightnessBlend
  return `#${new Color().setHSL(h, s * saturationScale, lightness).getHexString()}`
}

/**
 * Structures whose cut face, at rest, takes another's colour. The modiolus and the otic capsule
 * are one continuous bone: in the section they read as one face, without a seam. Selected or
 * hovered, the modiolus still shows its own colour.
 */
const CUT_FACE_AS: Partial<Record<CochleaStructureId, CochleaStructureId>> = {
  modiolus: 'otic-capsule',
}

/** The colour of a structure's cut face in the section. */
export function cutFaceColor(id: CochleaStructureId, emphasised: boolean): string {
  if (emphasised) return surfaceColor(COCHLEA_STRUCTURES[id], true)
  return surfaceColor(COCHLEA_STRUCTURES[CUT_FACE_AS[id] ?? id], false)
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
  // Matte, slightly dusty compact bone: no gloss, so the gentle relief of its surface reads as
  // soft light and shade rather than as sharp highlights on a machined shell.
  bone: {
    roughness: 0.86,
    clearcoat: 0,
    clearcoatRoughness: 0.6,
    sheen: 0.45,
    sheenRoughness: 0.85,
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
