import { isArrayId, type PartId } from '../content/arrays'
import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'
import type { StructureDisplay } from '../domain/viewerState'

/** Shells fainter than this do not capture hover or clicks, and get no section cap. */
export const PICK_MIN_OPACITY = 0.2

const ALWAYS_SHOWN: StructureDisplay = { visible: true, opacity: 1 }

/** The Display of a part. The array has none of its own: while it is shown, it is opaque. */
export const displayOf = (
  display: Record<CochleaStructureId, StructureDisplay>,
  id: PartId,
): StructureDisplay => (isArrayId(id) ? ALWAYS_SHOWN : display[id])

/** Whether a structure is drawn at all. */
export const isDrawn = (d: StructureDisplay) => d.visible && d.opacity > 0.001

/**
 * Whether a structure is solid enough to get a cut face while the section is shown, or an
 * outline when selected. Faint shells get neither: they follow the same see-through rule as
 * picking.
 */
export const isProminent = (d: StructureDisplay) => isDrawn(d) && d.opacity >= PICK_MIN_OPACITY

/**
 * Whether a structure gets a cut face while the section is shown: when it is prominent, or at
 * any opacity when its content asks for a solid cut face (bone that should read as bone).
 */
export const hasCutFace = (d: StructureDisplay, { solidCutFace }: { solidCutFace?: boolean }) =>
  isDrawn(d) && (solidCutFace === true || isProminent(d))

/** Up to this opacity, a shell shows an array behind it. */
export const SEE_THROUGH_OPACITY = 0.5

/**
 * Whether a structure hides an array that lies behind it. Several faint shells in front of each
 * other would veil it almost entirely, so an array is drawn over those, and picked through them
 * (`visibleHit`).
 */
export const hidesArray = (d: StructureDisplay) => d.opacity > SEE_THROUGH_OPACITY

/** Which structures stand out: the selected one and the hovered one. */
export interface Emphasis<Id> {
  selected: Id | null
  hovered: Id | null
}

type PartEmphasis = Emphasis<PartId> & { contact: number | null; hoveredContact: number | null }

/** Whether a part is the one contact selected or pointed at: it then stands out from its array. */
export const isSingledOut = (
  part: { id: PartId; contact: number | null },
  { selected, contact, hovered, hoveredContact }: PartEmphasis,
): boolean =>
  part.contact !== null &&
  ((part.id === selected && part.contact === contact) ||
    (part.id === hovered && part.contact === hoveredContact))

/**
 * What of the selection and the hover falls on one part of the model: with one contact of an array
 * selected or pointed at, on that contact only.
 */
export function emphasisOnPart(
  part: { id: PartId; contact: number | null },
  state: PartEmphasis,
): Emphasis<PartId> {
  const meant = (id: PartId | null, contact: number | null) =>
    id === part.id && (contact === null || contact === part.contact) ? id : null
  return {
    selected: meant(state.selected, state.contact),
    hovered: meant(state.hovered, state.hoveredContact),
  }
}

/** Whether a structure is the selected or the hovered one. */
export function isEmphasised<Id>(id: Id, { selected, hovered }: Emphasis<Id>): boolean {
  return id === selected || id === hovered
}

/** Emissive intensity (in the key colour) for the selected or hovered structure. */
export function emphasis<Id>(
  id: Id,
  { selected, hovered }: Emphasis<Id>,
  strength: { selected: number; hovered: number },
): number {
  if (id === selected) return strength.selected
  return id === hovered ? strength.hovered : 0
}

/**
 * Whether a structure's label is shown. Micro-structures (organ of Corti, tectorial membrane)
 * are too small to label at the scale of the whole cochlea: they are labelled in the Section
 * close-up, and wherever they are selected or hovered.
 */
export function isLabelled(
  id: PartId,
  { visible, closeUp, ...emphasised }: { visible: boolean; closeUp: boolean } & Emphasis<PartId>,
): boolean {
  if (!visible) return false
  if (isArrayId(id)) return true
  return !COCHLEA_STRUCTURES[id].micro || closeUp || isEmphasised(id, emphasised)
}
