import { useReducer, type ReactNode } from 'react'
import type { ArrayId } from '../content/arrays'
import { DEFAULT_DISPLAY, type CochleaStructureId } from '../content/cochleaStructures'
import { CONTACT_COUNTS } from '../content/manifest'
import { deserialize } from '../domain/deepLink'
import { createViewerState, viewerReducer, type StructureDisplay } from '../domain/viewerState'
import { DispatchContext, StateContext } from './explorerStore'

/** The first render already matches a deep link, so the camera starts at the linked view. */
function initialState(defaults: Record<CochleaStructureId, StructureDisplay>) {
  return deserialize(window.location.hash, createViewerState(defaults, CONTACT_COUNTS))
}

export function ExplorerProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(
    viewerReducer<CochleaStructureId, ArrayId>,
    DEFAULT_DISPLAY,
    initialState,
  )
  return (
    <StateContext value={state}>
      <DispatchContext value={dispatch}>{children}</DispatchContext>
    </StateContext>
  )
}
