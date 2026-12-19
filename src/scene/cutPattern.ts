import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'
import type { CutPattern, CutPatternKind } from '../content/cutPatterns'

export type { CutPattern, CutPatternKind }

/** The texture of a structure's cut face (`cutPattern` in its content). */
export function cutPattern(id: CochleaStructureId): CutPattern {
  return COCHLEA_STRUCTURES[id].cutPattern
}

/** Index of a pattern kind in the cap shader (`uCutPattern`). */
export const CUT_PATTERN_INDEX: Record<CutPatternKind, number> = {
  plain: 0,
  bone: 1,
  fibrous: 2,
  cellular: 3,
  fibres: 4,
}
