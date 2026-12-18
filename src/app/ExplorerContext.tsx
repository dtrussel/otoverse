import { useReducer, type ReactNode } from 'react'
import { DEFAULT_DISPLAY, type CochleaStructureId } from '../content/cochleaStructures'
import { createViewerState, viewerReducer } from '../domain/viewerState'
import { DispatchContext, StateContext } from './explorerStore'

export function ExplorerProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(
    viewerReducer<CochleaStructureId>,
    DEFAULT_DISPLAY,
    createViewerState,
  )
  return (
    <StateContext value={state}>
      <DispatchContext value={dispatch}>{children}</DispatchContext>
    </StateContext>
  )
}
