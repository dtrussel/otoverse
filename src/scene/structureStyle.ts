import { Color } from 'three'
import type { StructureDisplay } from '../domain/viewerState'

/** Emissive colour for selection and hover emphasis. */
export const HIGHLIGHT = new Color('#ffffff')

/** Shells fainter than this do not capture hover or clicks, and get no section cap. */
export const PICK_MIN_OPACITY = 0.2

/** Whether a structure is drawn at all. */
export const isDrawn = (d: StructureDisplay) => d.visible && d.opacity > 0.001

/**
 * Whether a structure's cut face is drawn while the section is shown. Faint shells get none, so
 * the cut face follows the same see-through rule as picking.
 */
export const hasSectionCap = (d: StructureDisplay) => isDrawn(d) && d.opacity >= PICK_MIN_OPACITY

/** Emissive intensity for the selected or hovered structure, given the strength for each. */
export function emphasis<Id>(
  id: Id,
  { selected, hovered }: { selected: Id | null; hovered: Id | null },
  strength: { selected: number; hovered: number },
): number {
  if (id === selected) return strength.selected
  return id === hovered ? strength.hovered : 0
}
