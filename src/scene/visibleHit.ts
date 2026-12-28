import type { StructureDisplay } from '../domain/viewerState'
import { hidesArray, isProminent } from './structureStyle'

/** Room for the thickest array, seen across: a contact further behind is on another turn. */
const ARRAY_DEPTH_MM = 1

/**
 * What the user means among the hits under the pointer, nearest first: the nearest one, past
 * hidden structures and faint shells. An electrode array lies inside shells and is thin, so it is
 * also picked through those that are see-through, though they can be picked themselves. Its own
 * silicone is clear: a contact seen through it, on its far side too, is what is meant.
 */
export function visibleHit<
  Hit extends {
    display: StructureDisplay
    array: boolean
    contact: number | null
    distance: number
  },
>(hits: readonly Hit[]): Hit | null {
  const seen = hits.filter((h) => isProminent(h.display))
  const blocked = seen.findIndex((h) => !h.array && hidesArray(h.display))
  const inSight = blocked < 0 ? seen : seen.slice(0, blocked)
  const array = inSight.find((h) => h.array)
  if (!array) return seen[0] ?? null
  const within = (h: Hit) => h.distance - array.distance < ARRAY_DEPTH_MM
  return inSight.find((h) => h.contact !== null && within(h)) ?? array
}
