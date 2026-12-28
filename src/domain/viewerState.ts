/**
 * Explorer state: what is selected, visible and how opaque each structure is.
 * Pure and framework-free so it can be unit tested and reused by future scenes.
 */
import { deserialize } from './deepLink'
import { DEFAULT_EAR_SIDE, type EarSide } from './earSide'
import { DEFAULT_VIEW, SECTION_VIEWS, type ViewId } from './views'

export interface StructureDisplay {
  visible: boolean
  opacity: number
}

/** Whether the file of the array shown has arrived: the scene loads it once it is chosen. */
export type ArrayLoad = 'loading' | 'ready' | 'failed'

/**
 * `Id` are the scene's structures, `ArrayId` the electrode arrays it can show: one at a time, in
 * addition to the structures. An array is selected and hovered like a structure, but has no
 * Display of its own.
 */
export interface ViewerState<Id extends string = string, ArrayId extends string = never> {
  /** A structure, or the array shown. */
  selected: NoInfer<Id | ArrayId> | null
  /** The contact selected on the array, by its number (1 is the deepest); only with its array. */
  contact: number | null
  /** Bumped each time a structure is chosen, also the selected one again. */
  selections: number
  hovered: NoInfer<Id | ArrayId> | null
  hoveredContact: number | null
  display: Record<Id, StructureDisplay>
  defaults: Record<Id, StructureDisplay>
  /** The arrays there are to choose from, each with its number of contacts. */
  arrays: Readonly<Record<ArrayId, number>>
  /** The electrode array shown, if any. */
  array: ArrayId | null
  /** Says nothing while no array is shown. */
  arrayLoad: ArrayLoad
  /** The 3D scene could not be shown: nothing loads an array then. Lasts until a reload. */
  sceneFailed: boolean
  showLabels: boolean
  showTonotopy: boolean
  /** Clips the model with the mid-modiolar plane (the classic cross-section). */
  showSection: boolean
  /** The ear shown: the model as generated, or its mirror image. */
  side: EarSide
  /** Bumped on every view request so re-selecting the same view still animates. */
  viewRequest: { view: ViewId; nonce: number }
  /** Null once a view is asked for: of the two, the camera follows the latest. */
  focusRequest: { id: Id; nonce: number } | null
}

/** Structures to make more see-through, where they are not already. */
type Reveal<Id> = readonly { id: Id; maxOpacity: number }[]

export type ViewerAction<Id extends string = string, ArrayId extends string = never> =
  /** Without a `contact`, an array is selected (or hovered) as a whole. */
  | { type: 'select'; id: NoInfer<Id | ArrayId> | null; contact?: number | null }
  | { type: 'hover'; id: NoInfer<Id | ArrayId> | null; contact?: number | null }
  | { type: 'toggleVisible'; id: Id }
  | { type: 'setOpacity'; id: Id; opacity: number }
  | { type: 'isolate'; id: Id }
  | { type: 'showAll' }
  | { type: 'resetDisplay' }
  | { type: 'toggleLabels' }
  /** `reveal` caps the opacity of structures that would hide the map when turning it on. */
  | { type: 'toggleTonotopy'; reveal?: Reveal<Id> }
  /**
   * Shows an array in place of any other and selects it, or removes it (null). `reveal` caps the
   * opacity of the structures that cover it. The array already shown is only selected again, and
   * loaded again if that had failed.
   */
  | { type: 'chooseArray'; array: ArrayId | null; reveal?: Reveal<Id> }
  /** How loading an array went; ignored when another one is shown by then. */
  | { type: 'arrayLoad'; array: ArrayId; status: ArrayLoad }
  | { type: 'sceneFailed' }
  /** `view` is requested when the section turns on, to frame the cut face. */
  | { type: 'toggleSection'; view?: ViewId }
  | { type: 'setSide'; side: EarSide }
  /** A view in SECTION_VIEWS also turns the section on. */
  | { type: 'requestView'; view: ViewId }
  | { type: 'focus'; id: Id }
  /** Replaces the shareable state with the one a deep link describes (see `deepLink.ts`). */
  | { type: 'restoreLink'; hash: string }

export function createViewerState<Id extends string, ArrayId extends string = never>(
  defaults: Record<Id, StructureDisplay>,
  arrays: Readonly<Record<ArrayId, number>> = {} as Record<ArrayId, number>,
): ViewerState<Id, ArrayId> {
  return {
    selected: null,
    contact: null,
    selections: 0,
    hovered: null,
    hoveredContact: null,
    display: structuredClone(defaults),
    defaults,
    arrays,
    array: null,
    arrayLoad: 'loading',
    sceneFailed: false,
    showLabels: true,
    showTonotopy: false,
    showSection: false,
    side: DEFAULT_EAR_SIDE,
    viewRequest: { view: DEFAULT_VIEW, nonce: 0 },
    focusRequest: null,
  }
}

/** Whether an array of `count` contacts has one of this number. */
export const isContact = (contact: number, count: number) =>
  Number.isInteger(contact) && contact >= 1 && contact <= count

const clamp01 = (v: number) => Math.min(1, Math.max(0, v))

function mapDisplay<Id extends string>(
  display: Record<Id, StructureDisplay>,
  fn: (id: Id, d: StructureDisplay) => StructureDisplay,
): Record<Id, StructureDisplay> {
  const next = {} as Record<Id, StructureDisplay>
  for (const id of Object.keys(display) as Id[]) next[id] = fn(id, display[id])
  return next
}

/** The display with the opacity of the `reveal` structures capped; the same if none was above. */
function revealed<Id extends string>(
  display: Record<Id, StructureDisplay>,
  reveal: Reveal<Id> = [],
): Record<Id, StructureDisplay> {
  const capped = reveal.filter((r) => display[r.id].opacity > r.maxOpacity)
  if (capped.length === 0) return display
  const next = { ...display }
  for (const r of capped) next[r.id] = { ...next[r.id], opacity: r.maxOpacity }
  return next
}

export function viewerReducer<Id extends string, ArrayId extends string = never>(
  state: ViewerState<Id, ArrayId>,
  action: ViewerAction<NoInfer<Id>, NoInfer<ArrayId>>,
): ViewerState<Id, ArrayId> {
  const isStructure = (id: Id | ArrayId): id is Id => Object.hasOwn(state.defaults, id)

  switch (action.type) {
    case 'select': {
      const id = action.id
      if (id === null) return { ...state, selected: null, contact: null }
      if (!isStructure(id)) {
        // An array has nothing to select while it is not shown.
        if (id !== state.array) return state
        const n = action.contact ?? null
        const contact = n !== null && isContact(n, state.arrays[id]) ? n : null
        return { ...state, selected: id, contact, selections: state.selections + 1 }
      }
      // Selecting a hidden structure reveals it: selection must be visible.
      const display = state.display[id].visible
        ? state.display
        : { ...state.display, [id]: { ...state.display[id], visible: true } }
      return {
        ...state,
        selected: id,
        contact: null,
        selections: state.selections + 1,
        display,
      }
    }
    case 'hover': {
      const { id, contact = null } = action
      if (state.hovered === id && state.hoveredContact === contact) return state
      return { ...state, hovered: id, hoveredContact: contact }
    }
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
        contact: null,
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
      if (!showTonotopy) return { ...state, showTonotopy }
      return { ...state, showTonotopy, display: revealed(state.display, action.reveal) }
    }
    case 'chooseArray': {
      const { array } = action
      if (array === null) {
        const without = (id: Id | ArrayId | null) => (id === state.array ? null : id)
        return {
          ...state,
          array,
          selected: without(state.selected),
          contact: null,
          hovered: without(state.hovered),
          hoveredContact: null,
        }
      }
      const chosen = {
        ...state,
        array,
        selected: array,
        contact: null,
        hoveredContact: null,
        selections: state.selections + 1,
      }
      if (array !== state.array) {
        return {
          ...chosen,
          arrayLoad: 'loading',
          display: revealed(state.display, action.reveal),
        }
      }
      return state.arrayLoad === 'failed' ? { ...chosen, arrayLoad: 'loading' } : chosen
    }
    case 'arrayLoad':
      return action.array === state.array ? { ...state, arrayLoad: action.status } : state
    case 'sceneFailed':
      return { ...state, sceneFailed: true }
    case 'toggleSection': {
      const showSection = !state.showSection
      if (!showSection || !action.view) return { ...state, showSection }
      return {
        ...state,
        showSection,
        viewRequest: { view: action.view, nonce: state.viewRequest.nonce + 1 },
        focusRequest: null,
      }
    }
    case 'setSide':
      return { ...state, side: action.side }
    case 'requestView':
      return {
        ...state,
        showSection: state.showSection || SECTION_VIEWS.has(action.view),
        viewRequest: { view: action.view, nonce: state.viewRequest.nonce + 1 },
        focusRequest: null,
      }
    case 'focus':
      return {
        ...state,
        focusRequest: { id: action.id, nonce: (state.focusRequest?.nonce ?? 0) + 1 },
      }
    case 'restoreLink': {
      const restored = deserialize(action.hash, state)
      return {
        ...restored,
        viewRequest: { ...restored.viewRequest, nonce: state.viewRequest.nonce + 1 },
        focusRequest: null,
      }
    }
  }
}
