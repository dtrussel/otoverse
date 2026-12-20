import { createContext, use, type Dispatch } from 'react'
import type { CochleaStructureId } from '../content/cochleaStructures'
import type { ViewerAction, ViewerState } from '../domain/viewerState'

export type ExplorerState = ViewerState<CochleaStructureId>
export type ExplorerAction = ViewerAction<CochleaStructureId>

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
