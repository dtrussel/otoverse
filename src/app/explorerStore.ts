import { createContext, use, type Dispatch } from 'react'
import type { ArrayId } from '../content/arrays'
import type { CochleaStructureId } from '../content/cochleaStructures'
import type { ViewerAction, ViewerState } from '../domain/viewerState'
import { PICK_MIN_OPACITY, SEE_THROUGH_OPACITY } from '../scene/structureStyle'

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
 * just keep theirs, and with them the picture of the three scalae. The denser structures between
 * the turns stay as solid as an array can still be drawn over, and picked through.
 */
export const arrayAction = (array: ArrayId | null): ExplorerAction => ({
  type: 'chooseArray',
  array,
  reveal: [
    { id: 'scala-tympani', maxOpacity: 0.15 },
    { id: 'spiral-ligament', maxOpacity: 0.15 },
    { id: 'scala-vestibuli', maxOpacity: PICK_MIN_OPACITY },
    { id: 'scala-media', maxOpacity: PICK_MIN_OPACITY },
    { id: 'osseous-spiral-lamina', maxOpacity: SEE_THROUGH_OPACITY },
    { id: 'spiral-limbus', maxOpacity: SEE_THROUGH_OPACITY },
    { id: 'stria-vascularis', maxOpacity: SEE_THROUGH_OPACITY },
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
