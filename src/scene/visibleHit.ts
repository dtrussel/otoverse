import type { StructureDisplay } from '../domain/viewerState'
import { isProminent } from './structureStyle'

/** Shells up to this opacity show an array behind them clearly enough to pick it. */
const SEE_THROUGH_OPACITY = 0.5

/**
 * What the user means among the hits under the pointer, nearest first: the nearest one, past
 * hidden structures and faint shells. An electrode array lies inside shells and is thin, so it is
 * also picked through those that are see-through, though they can be picked themselves.
 */
export function visibleHit<Hit extends { display: StructureDisplay; array: boolean }>(
  hits: readonly Hit[],
): Hit | null {
  const seen = hits.filter((h) => isProminent(h.display))
  const blocked = seen.findIndex((h) => !h.array && h.display.opacity > SEE_THROUGH_OPACITY)
  const inSight = blocked < 0 ? seen : seen.slice(0, blocked)
  return inSight.find((h) => h.array) ?? seen[0] ?? null
}
