/**
 * Deep links: the shareable part of the explorer state, encoded in the URL hash.
 * Pure and generic over structure ids. Format and rationale: ADR-0004.
 *
 *   v=1&view=apical&sel=basilar-membrane&hide=a,b&show=c&op=a:0.15&labels=0&tono=1
 *
 * Only differences from the defaults are written; the default state is the empty string.
 */
import type { ViewerState } from './viewerState'
import { isViewId } from './views'

const VERSION = '1'

const round2 = (v: number) => Math.round(v * 100) / 100

export function serialize<Id extends string>(state: ViewerState<Id>): string {
  const ids = Object.keys(state.defaults) as Id[]
  const hide = ids.filter((id) => state.defaults[id].visible && !state.display[id].visible)
  const show = ids.filter((id) => !state.defaults[id].visible && state.display[id].visible)
  const op = ids
    .filter((id) => round2(state.display[id].opacity) !== round2(state.defaults[id].opacity))
    .map((id) => `${id}:${round2(state.display[id].opacity)}`)

  const parts: string[] = []
  if (state.viewRequest.view !== 'overview') parts.push(`view=${state.viewRequest.view}`)
  if (state.selected !== null) parts.push(`sel=${state.selected}`)
  if (hide.length) parts.push(`hide=${hide.join(',')}`)
  if (show.length) parts.push(`show=${show.join(',')}`)
  if (op.length) parts.push(`op=${op.join(',')}`)
  if (!state.showLabels) parts.push('labels=0')
  if (state.showTonotopy) parts.push('tono=1')
  return parts.length ? [`v=${VERSION}`, ...parts].join('&') : ''
}

/**
 * Applies whatever it understands from `hash` onto `base`. Never throws: unknown keys, ids,
 * views and versions and malformed numbers are ignored. A selected structure is always visible.
 */
export function deserialize<Id extends string>(
  hash: string,
  base: ViewerState<Id>,
): ViewerState<Id> {
  const params = parse(hash)
  if (params.get('v') !== VERSION) return base

  const isId = (v: string): v is Id => Object.hasOwn(base.defaults, v)
  const list = (key: string) => (params.get(key) ?? '').split(',').filter(isId)
  const display = structuredClone(base.display)

  for (const id of list('hide')) display[id].visible = false
  for (const id of list('show')) display[id].visible = true
  for (const pair of (params.get('op') ?? '').split(',')) {
    const [id = '', value = ''] = pair.split(':')
    const opacity = Number(value)
    if (isId(id) && value.trim() !== '' && Number.isFinite(opacity)) {
      display[id].opacity = Math.min(1, Math.max(0, opacity))
    }
  }

  const sel = params.get('sel') ?? ''
  const selected = isId(sel) ? sel : null
  if (selected) display[selected].visible = true

  const view = params.get('view') ?? ''

  return {
    ...base,
    selected,
    display,
    showLabels: params.get('labels') !== '0',
    showTonotopy: params.get('tono') === '1',
    viewRequest: { ...base.viewRequest, view: isViewId(view) ? view : 'overview' },
  }
}

/** `key=value` pairs separated by `&`; the first occurrence of a key wins. */
function parse(hash: string): Map<string, string> {
  const params = new Map<string, string>()
  for (const part of hash.replace(/^#/, '').split('&')) {
    const eq = part.indexOf('=')
    if (eq <= 0) continue
    const key = part.slice(0, eq)
    if (params.has(key)) continue
    try {
      params.set(key, decodeURIComponent(part.slice(eq + 1)))
    } catch {
      // Malformed percent-encoding: ignore this pair.
    }
  }
  return params
}
