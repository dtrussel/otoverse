import { Color } from 'three'
import {
  COCHLEA_STRUCTURES,
  type StructureContent,
  type Tissue,
} from '../content/cochleaStructures'

/** The contact selected or pointed at: amber, which no part of the model or the metal is near. */
export const SINGLED_OUT_COLOR = '#ff9d1e'

/** What a part is made of: a tissue, or a material of an electrode array. */
export type Substance = Tissue | 'silicone' | 'metal'

/** What the scene needs of a part's content; a structure's content holds all of it. */
export type PartLook = Pick<
  StructureContent,
  'color' | 'cutPattern' | 'cutFaceAs' | 'solidCutFace' | 'tonotopic'
> & { tissue: Substance }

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

const TINT: Record<Substance, Tint> = {
  bone: { saturationScale: 0.95, targetLightness: 0.84, lightnessBlend: 0.2 },
  fluid: { saturationScale: 0.9, targetLightness: 0.72, lightnessBlend: 0.15 },
  membrane: { saturationScale: 1, targetLightness: 0.62, lightnessBlend: 0.12 },
  'soft-tissue': { saturationScale: 0.7, targetLightness: 0.62, lightnessBlend: 0.25 },
  // Devices keep their key colour.
  silicone: { saturationScale: 1, targetLightness: 0, lightnessBlend: 0 },
  metal: { saturationScale: 1, targetLightness: 0, lightnessBlend: 0 },
}

/**
 * The surface colour of a structure. Emphasised (selected or hovered) structures show their key
 * colour at full strength; resting ones are tinted toward their tissue.
 */
export function surfaceColor(
  { color, tissue }: Pick<PartLook, 'color' | 'tissue'>,
  emphasised: boolean,
): string {
  if (emphasised) return color
  const { saturationScale, targetLightness, lightnessBlend } = TINT[tissue]
  const { h, s, l } = new Color(color).getHSL({ h: 0, s: 0, l: 0 })
  const lightness = l + (targetLightness - l) * lightnessBlend
  return `#${new Color().setHSL(h, s * saturationScale, lightness).getHexString()}`
}

/**
 * The colour of a structure's cut face in the section: at rest, that of the structure its
 * content names in `cutFaceAs` (the modiolus takes the otic capsule's: one bone, no seam).
 */
export function cutFaceColor(
  look: Pick<PartLook, 'color' | 'tissue' | 'cutFaceAs'>,
  emphasised: boolean,
): string {
  if (emphasised || !look.cutFaceAs) return surfaceColor(look, emphasised)
  return surfaceColor(COCHLEA_STRUCTURES[look.cutFaceAs], false)
}

/** Physically based material response per tissue (MeshPhysicalMaterial parameters). */
export interface TissueMaterial {
  roughness: number
  clearcoat: number
  clearcoatRoughness: number
  sheen: number
  sheenRoughness: number
  ior: number
  metalness?: number
}

export const TISSUE_MATERIAL: Record<Substance, TissueMaterial> = {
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
  // Smooth, slightly satin.
  silicone: {
    roughness: 0.4,
    clearcoat: 0.3,
    clearcoatRoughness: 0.3,
    sheen: 0,
    sheenRoughness: 1,
    ior: 1.41,
  },
  // Not fully metallic: the few lights of the studio would leave a pure metal mostly dark.
  metal: {
    roughness: 0.3,
    metalness: 0.6,
    clearcoat: 0,
    clearcoatRoughness: 0,
    sheen: 0,
    sheenRoughness: 1,
    ior: 1.5,
  },
}
