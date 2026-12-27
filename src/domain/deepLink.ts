/**
 * Deep links: the shareable part of the explorer state, encoded in the URL hash.
 * Pure and generic over structure ids. Format and rationale: ADR-0004.
 *
 *   v=1&view=apical&sel=basilar-membrane&hide=a,b&show=c&op=a:0.15&labels=0&tono=1&sec=1&side=left&array=x&contact=5
 *
 * Only differences from the defaults are written; the default state is the empty string.
 * Ids and views are percent-encoded, so `&`, `,`, `:` and `=` stay separators.
 */
import { DEFAULT_EAR_SIDE, isEarSide } from './earSide'
import { isContact, type ViewerState } from './viewerState'
import { DEFAULT_VIEW, isViewId, SECTION_VIEWS } from './views'

const VERSION = '1'

const round2 = (v: number) => Math.round(v * 100) / 100
const enc = encodeURIComponent

export function serialize<Id extends string, ArrayId extends string = never>(
  state: ViewerState<Id, ArrayId>,
): string {
  const ids = Object.keys(state.defaults) as Id[]
  const hide = ids.filter((id) => state.defaults[id].visible && !state.display[id].visible)
  const show = ids.filter((id) => !state.defaults[id].visible && state.display[id].visible)
  const op = ids
    .filter((id) => round2(state.display[id].opacity) !== round2(state.defaults[id].opacity))
    .map((id) => `${enc(id)}:${round2(state.display[id].opacity)}`)

  const parts: string[] = []
  if (state.viewRequest.view !== DEFAULT_VIEW) parts.push(`view=${state.viewRequest.view}`)
  if (state.selected !== null) parts.push(`sel=${enc(state.selected)}`)
  if (hide.length) parts.push(`hide=${hide.map(enc).join(',')}`)
  if (show.length) parts.push(`show=${show.map(enc).join(',')}`)
  if (op.length) parts.push(`op=${op.join(',')}`)
  if (!state.showLabels) parts.push('labels=0')
  if (state.showTonotopy) parts.push('tono=1')
  if (state.showSection) parts.push('sec=1')
  if (state.side !== DEFAULT_EAR_SIDE) parts.push(`side=${state.side}`)
  if (state.array !== null) parts.push(`array=${enc(state.array)}`)
  if (state.contact !== null) parts.push(`contact=${state.contact}`)
  return parts.length ? [`v=${VERSION}`, ...parts].join('&') : ''
}

/**
 * Returns `base` with its shareable fields (view, selection, display, overlays, array) replaced by
 * the ones `hash` describes; whatever the link does not mention takes its default value.
 * Transient fields (hover, request nonces) are kept from `base`.
 *
 * Never throws: unknown keys, ids and views and malformed values are ignored, and an unknown
 * version reads as an empty link. A selected structure is always visible, an array is selected
 * only if it is the one shown, a contact only with its array, and a View in SECTION_VIEWS opens
 * with the section on unless the link sets `sec` itself.
 */
export function deserialize<Id extends string, ArrayId extends string = never>(
  hash: string,
  base: ViewerState<Id, ArrayId>,
): ViewerState<Id, ArrayId> {
  const params = parse(hash)
  const known = params.get('v') === VERSION
  const raw = (key: string) => (known ? (params.get(key) ?? '') : '')

  const isId = (v: string | null): v is Id => v !== null && Object.hasOwn(base.defaults, v)
  const list = (key: string) => raw(key).split(',').map(decode).filter(isId)
  const display = structuredClone(base.defaults)

  for (const id of list('hide')) display[id].visible = false
  for (const id of list('show')) display[id].visible = true
  for (const pair of raw('op').split(',')) {
    const [id = '', value = ''] = pair.split(':')
    const key = decode(id)
    const opacity = Number(value)
    if (isId(key) && value.trim() !== '' && Number.isFinite(opacity)) {
      display[key].opacity = Math.min(1, Math.max(0, opacity))
    }
  }

  const sel = decode(raw('sel'))
  if (isId(sel)) display[sel].visible = true
  const arrayId = decode(raw('array'))
  const array = (Object.keys(base.arrays) as ArrayId[]).find((id) => id === arrayId) ?? null
  const selected = isId(sel) ? sel : sel === array ? array : null

  const number = /^[1-9]\d*$/.test(raw('contact')) ? Number(raw('contact')) : null
  const contact =
    number !== null && array !== null && selected === array && isContact(number, base.arrays[array])
      ? number
      : null

  const side = raw('side')
  const decoded = decode(raw('view')) ?? ''
  const view = isViewId(decoded) ? decoded : DEFAULT_VIEW
  // A View that frames the cut face is never pointed at closed geometry: without `sec` the
  // section opens with it, as `requestView` does. Links the app writes always carry sec=1.
  const sectionImplied = known && !params.has('sec') && SECTION_VIEWS.has(view)

  return {
    ...base,
    selected,
    contact,
    display,
    array,
    arrayLoad: array === base.array ? base.arrayLoad : 'loading',
    showLabels: raw('labels') !== '0',
    showTonotopy: raw('tono') === '1',
    showSection: raw('sec') === '1' || sectionImplied,
    side: isEarSide(side) ? side : DEFAULT_EAR_SIDE,
    viewRequest: { ...base.viewRequest, view },
  }
}

/** Raw `key=value` pairs separated by `&`; the first occurrence of a key wins. */
function parse(hash: string): Map<string, string> {
  const params = new Map<string, string>()
  for (const part of hash.replace(/^#/, '').split('&')) {
    const eq = part.indexOf('=')
    if (eq <= 0) continue
    const key = part.slice(0, eq)
    if (!params.has(key)) params.set(key, part.slice(eq + 1))
  }
  return params
}

/** Percent-decodes one atom; malformed escapes read as nothing. */
function decode(atom: string): string | null {
  try {
    return decodeURIComponent(atom)
  } catch {
    return null
  }
}
