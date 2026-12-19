/**
 * The texture a structure's section cap draws, in the spirit of a histological illustration:
 * - `plain`: no texture (fluid spaces).
 * - `bone`: mottled matrix with small dark lacunae.
 * - `fibrous`: wavy, roughly parallel collagen bundles (dense connective tissue).
 * - `cellular`: packed cells with darker nuclei.
 * - `fibres`: long, fine nerve fibres along the modiolar axis.
 *
 * Each structure names its pattern in its content (`cutPattern`); the scene draws it.
 */
export type CutPatternKind = 'plain' | 'bone' | 'fibrous' | 'cellular' | 'fibres'

export interface CutPattern {
  kind: CutPatternKind
  /** Feature size on the cut face (mm): lacuna spacing, fibre spacing or cell size. */
  scale: number
  /** How far the darkest marks darken the cap's colour (0–1). Kept low: subtle, not noisy. */
  strength: number
}

/*
 * Illustrative, not measured: the scales are picked so the texture reads on the model at the
 * Section view's zoom, near (but not at) the size of the real features. See
 * docs/science/cochlea-model.md.
 */
export const PLAIN: CutPattern = { kind: 'plain', scale: 1, strength: 0 }
export const BONE: CutPattern = { kind: 'bone', scale: 0.06, strength: 0.16 }
/** Thin fibrous sheets: their cut faces are narrow, the texture barely shows. */
export const FIBROUS: CutPattern = { kind: 'fibrous', scale: 0.035, strength: 0.14 }
