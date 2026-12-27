import type { CutPattern, CutPatternKind } from '../content/cutPatterns'

export type { CutPattern, CutPatternKind }

/** Index of a pattern kind in the cap shader (`uCutPattern`). */
export const CUT_PATTERN_INDEX: Record<CutPatternKind, number> = {
  plain: 0,
  bone: 1,
  fibrous: 2,
  cellular: 3,
  fibres: 4,
}
