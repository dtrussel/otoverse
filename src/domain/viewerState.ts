/**
 * Explorer state: what is selected, visible and how opaque each structure is.
 * Pure and framework-free so it can be unit tested and reused by future scenes.
 */
import { deserialize } from './deepLink'
import type { ViewId } from './views'

export type { ViewId } from './views'

export interface StructureDisplay {
  visible: boolean
  opacity: number
}

export interface ViewerState<Id extends string = string> {
  selected: Id | null
  hovered: Id | null
  display: Record<Id, StructureDisplay>
  defaults: Record<Id, StructureDisplay>
  showLabels: boolean
  showTonotopy: boolean
  /** Bumped on every view request so re-selecting the same view still animates. */
  viewRequest: { view: ViewId; nonce: number }
  focusRequest: { id: Id; nonce: number } | null
}

export type ViewerAction<Id extends string = string> =
  | { type: 'select'; id: Id | null }
  | { type: 'hover'; id: Id | null }
  | { type: 'toggleVisible'; id: Id }
  | { type: 'setOpacity'; id: Id; opacity: number }
  | { type: 'isolate'; id: Id }
  | { type: 'showAll' }
  | { type: 'resetDisplay' }
  | { type: 'toggleLabels' }
  /** `reveal` caps the opacity of a structure that would hide the map when turning it on. */
  | { type: 'toggleTonotopy'; reveal?: { id: Id; maxOpacity: number } }
  | { type: 'requestView'; view: ViewId }
  | { type: 'focus'; id: Id }
  /** Replaces the shareable state with the one a deep link describes (see `deepLink.ts`). */
  | { type: 'restoreLink'; hash: string }

export function createViewerState<Id extends string>(
  defaults: Record<Id, StructureDisplay>,
): ViewerState<Id> {
  return {
    selected: null,
    hovered: null,
    display: structuredClone(defaults),
    defaults,
    showLabels: true,
    showTonotopy: false,
    viewRequest: { view: 'overview', nonce: 0 },
    focusRequest: null,
  }
}

const clamp01 = (v: number) => Math.min(1, Math.max(0, v))

function mapDisplay<Id extends string>(
  display: Record<Id, StructureDisplay>,
  fn: (id: Id, d: StructureDisplay) => StructureDisplay,
): Record<Id, StructureDisplay> {
  const next = {} as Record<Id, StructureDisplay>
  for (const id of Object.keys(display) as Id[]) next[id] = fn(id, display[id])
  return next
}

export function viewerReducer<Id extends string>(
  state: ViewerState<Id>,
  action: ViewerAction<Id>,
): ViewerState<Id> {
  switch (action.type) {
    case 'select': {
      const id = action.id
      if (id === null) return { ...state, selected: null }
      // Selecting a hidden structure reveals it: selection must be visible.
      const display = state.display[id].visible
        ? state.display
        : { ...state.display, [id]: { ...state.display[id], visible: true } }
      return { ...state, selected: id, display }
    }
    case 'hover':
      return state.hovered === action.id ? state : { ...state, hovered: action.id }
    case 'toggleVisible': {
      const current = state.display[action.id]
      const visible = !current.visible
      return {
        ...state,
        display: { ...state.display, [action.id]: { ...current, visible } },
        selected: !visible && state.selected === action.id ? null : state.selected,
      }
    }
    case 'setOpacity':
      return {
        ...state,
        display: {
          ...state.display,
          [action.id]: { ...state.display[action.id], opacity: clamp01(action.opacity) },
        },
      }
    case 'isolate':
      return {
        ...state,
        selected: action.id,
        display: mapDisplay(state.display, (id, d) => ({ ...d, visible: id === action.id })),
      }
    case 'showAll':
      return { ...state, display: mapDisplay(state.display, (_, d) => ({ ...d, visible: true })) }
    case 'resetDisplay':
      return { ...state, display: structuredClone(state.defaults) }
    case 'toggleLabels':
      return { ...state, showLabels: !state.showLabels }
    case 'toggleTonotopy': {
      const showTonotopy = !state.showTonotopy
      const r = action.reveal
      if (!showTonotopy || !r || state.display[r.id].opacity <= r.maxOpacity) {
        return { ...state, showTonotopy }
      }
      return {
        ...state,
        showTonotopy,
        display: { ...state.display, [r.id]: { ...state.display[r.id], opacity: r.maxOpacity } },
      }
    }
    case 'requestView':
      return {
        ...state,
        viewRequest: { view: action.view, nonce: state.viewRequest.nonce + 1 },
      }
    case 'focus':
      return {
        ...state,
        focusRequest: { id: action.id, nonce: (state.focusRequest?.nonce ?? 0) + 1 },
      }
    case 'restoreLink': {
      const restored = deserialize(action.hash, createViewerState(state.defaults))
      return {
        ...restored,
        hovered: state.hovered,
        viewRequest: { view: restored.viewRequest.view, nonce: state.viewRequest.nonce + 1 },
      }
    }
  }
}
