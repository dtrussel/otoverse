import type { CochleaStructureId } from '../content/cochleaStructures'

/**
 * The texture a section cap draws, in the spirit of a histological illustration:
 * - `plain`: no texture (fluid spaces).
 * - `bone`: mottled matrix with small dark lacunae.
 * - `fibrous`: wavy, roughly parallel collagen bundles (dense connective tissue).
 * - `cellular`: packed cells with darker nuclei.
 * - `fibres`: long, fine nerve fibres along the modiolar axis.
 */
export type CutPatternKind = 'plain' | 'bone' | 'fibrous' | 'cellular' | 'fibres'

export interface CutPattern {
  kind: CutPatternKind
  /** Feature size on the cut face (mm): lacuna spacing, fibre spacing or cell size. */
  scale: number
  /** How far the darkest marks darken the cap's colour (0–1). Kept low: subtle, not noisy. */
  strength: number
}

const PLAIN: CutPattern = { kind: 'plain', scale: 1, strength: 0 }

/*
 * Illustrative, not measured: the scales are picked so the texture reads on the model at the
 * Section view's zoom, near (but not at) the size of the real features. See
 * docs/science/cochlea-model.md.
 */
const BONE: CutPattern = { kind: 'bone', scale: 0.06, strength: 0.16 }
const FIBROUS: CutPattern = { kind: 'fibrous', scale: 0.035, strength: 0.14 }

const CUT_PATTERN: Record<CochleaStructureId, CutPattern> = {
  'scala-vestibuli': PLAIN,
  'scala-media': PLAIN,
  'scala-tympani': PLAIN,
  helicotrema: PLAIN,
  'otic-capsule': BONE,
  modiolus: BONE,
  'osseous-spiral-lamina': BONE,
  // Thin fibrous sheets: their cut faces are narrow, the texture barely shows.
  'basilar-membrane': FIBROUS,
  'round-window': FIBROUS,
  'spiral-ligament': FIBROUS,
  'spiral-limbus': FIBROUS,
  'stria-vascularis': { kind: 'cellular', scale: 0.012, strength: 0.16 },
  'organ-of-corti': { kind: 'cellular', scale: 0.01, strength: 0.16 },
  // An acellular gel: fine fibrils (collagen), faint.
  'tectorial-membrane': { kind: 'fibrous', scale: 0.012, strength: 0.08 },
  'spiral-ganglion': { kind: 'cellular', scale: 0.035, strength: 0.18 },
  'cochlear-nerve': { kind: 'fibres', scale: 0.02, strength: 0.14 },
}

/** The texture of a structure's cut face. */
export function cutPattern(id: CochleaStructureId): CutPattern {
  return CUT_PATTERN[id]
}

/** Index of a pattern kind in the cap shader (`uCutPattern`). */
export const CUT_PATTERN_INDEX: Record<CutPatternKind, number> = {
  plain: 0,
  bone: 1,
  fibrous: 2,
  cellular: 3,
  fibres: 4,
}
