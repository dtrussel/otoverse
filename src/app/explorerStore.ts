import { createContext, use, type Dispatch } from 'react'
import { ARRAYS, type ArrayId } from '../content/arrays'
import type { CochleaStructureId } from '../content/cochleaStructures'
import type { ViewerAction, ViewerState } from '../domain/viewerState'

export type ExplorerState = ViewerState<CochleaStructureId, ArrayId>
export type ExplorerAction = ViewerAction<CochleaStructureId, ArrayId>

export const StateContext = createContext<ExplorerState | null>(null)
export const DispatchContext = createContext<Dispatch<ExplorerAction> | null>(null)

/**
 * Turning tonotopy on makes the duct above the basilar membrane see-through, and the tectorial
 * membrane over the organ of Corti (which carries the frequency map too) faint.
 */
export const TONOTOPY_ACTION: ExplorerAction = {
  type: 'toggleTonotopy',
  reveal: [
    { id: 'scala-media', maxOpacity: 0.15 },
    { id: 'tectorial-membrane', maxOpacity: 0.2 },
  ],
}

/**
 * Shows an electrode array (or none) and makes what covers the scala tympani, where every array
 * lies, more see-through. The scala itself and the ligament around it become faint enough to get
 * no cut face, so that the section shows the array running on inside; the two chambers above
 * just keep theirs (`PICK_MIN_OPACITY`), and with them the picture of the three scalae.
 */
export const arrayAction = (array: ArrayId | null): ExplorerAction => ({
  type: 'chooseArray',
  array,
  reveal: [
    { id: 'scala-tympani', maxOpacity: 0.15 },
    { id: 'spiral-ligament', maxOpacity: 0.15 },
    { id: 'scala-vestibuli', maxOpacity: 0.2 },
    { id: 'scala-media', maxOpacity: 0.2 },
    // Just faint enough for an array to be drawn over them, and picked through them.
    ...((array && ARRAYS[array].coveredBy) ?? []).map((id) => ({ id, maxOpacity: 0.5 })),
  ],
})

/** Turning the section on frames its cut face. */
export const SECTION_ACTION: ExplorerAction = { type: 'toggleSection', view: 'section' }

export function useExplorer(): ExplorerState {
  const value = use(StateContext)
  if (!value) throw new Error('useExplorer must be used inside <ExplorerProvider>')
  return value
}

export function useExplorerDispatch(): Dispatch<ExplorerAction> {
  const value = use(DispatchContext)
  if (!value) throw new Error('useExplorerDispatch must be used inside <ExplorerProvider>')
  return value
}
