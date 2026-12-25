import { describe, expect, it } from 'vitest'
import { createViewerState, viewerReducer } from './viewerState'

type Id = 'a' | 'b'
const initial = () =>
  createViewerState<Id>({ a: { visible: true, opacity: 1 }, b: { visible: true, opacity: 0.4 } })

describe('viewerReducer', () => {
  it('selects and deselects structures', () => {
    const s = viewerReducer(initial(), { type: 'select', id: 'a' })
    expect(s.selected).toBe('a')
    expect(viewerReducer(s, { type: 'select', id: null }).selected).toBeNull()
  })

  it('reveals a hidden structure when it is selected', () => {
    const hidden = viewerReducer(initial(), { type: 'toggleVisible', id: 'b' })
    expect(hidden.display.b.visible).toBe(false)
    expect(viewerReducer(hidden, { type: 'select', id: 'b' }).display.b.visible).toBe(true)
  })

  it('clears the selection when the selected structure is hidden', () => {
    const s = viewerReducer(initial(), { type: 'select', id: 'a' })
    expect(viewerReducer(s, { type: 'toggleVisible', id: 'a' }).selected).toBeNull()
  })

  it('clamps opacity to [0, 1]', () => {
    expect(
      viewerReducer(initial(), { type: 'setOpacity', id: 'a', opacity: 3 }).display.a.opacity,
    ).toBe(1)
    expect(
      viewerReducer(initial(), { type: 'setOpacity', id: 'a', opacity: -1 }).display.a.opacity,
    ).toBe(0)
  })

  it('isolates a structure and can show all again', () => {
    const iso = viewerReducer(initial(), { type: 'isolate', id: 'b' })
    expect(iso.display.a.visible).toBe(false)
    expect(iso.display.b.visible).toBe(true)
    expect(iso.selected).toBe('b')
    const all = viewerReducer(iso, { type: 'showAll' })
    expect(all.display.a.visible).toBe(true)
  })

  it('resets display settings to the defaults without mutating them', () => {
    let s = viewerReducer(initial(), { type: 'setOpacity', id: 'b', opacity: 0.9 })
    s = viewerReducer(s, { type: 'toggleVisible', id: 'a' })
    s = viewerReducer(s, { type: 'resetDisplay' })
    expect(s.display).toEqual(initial().display)
    expect(s.defaults.b.opacity).toBe(0.4)
  })

  it('issues a fresh request each time a view is chosen', () => {
    const one = viewerReducer(initial(), { type: 'requestView', view: 'apical' })
    const two = viewerReducer(one, { type: 'requestView', view: 'apical' })
    expect(two.viewRequest.view).toBe('apical')
    expect(two.viewRequest.nonce).toBeGreaterThan(one.viewRequest.nonce)
  })

  it('turns the section on for a view that shows it, and leaves it on for the others', () => {
    const detail = viewerReducer(initial(), { type: 'requestView', view: 'section-detail' })
    expect(detail.showSection).toBe(true)
    expect(detail.viewRequest).toEqual({ view: 'section-detail', nonce: 1 })
    const apical = viewerReducer(detail, { type: 'requestView', view: 'apical' })
    expect(apical.showSection).toBe(true)
    expect(viewerReducer(initial(), { type: 'requestView', view: 'apical' }).showSection).toBe(
      false,
    )
  })

  it('caps the opacity of every covering structure when tonotopy turns on', () => {
    const reveal = [
      { id: 'a' as const, maxOpacity: 0.2 },
      { id: 'b' as const, maxOpacity: 0.3 },
    ]
    const both = viewerReducer(initial(), { type: 'toggleTonotopy', reveal })
    expect(both.display.a.opacity).toBe(0.2)
    expect(both.display.b.opacity).toBe(0.3)
  })

  it('caps the opacity of a covering structure when tonotopy turns on', () => {
    const reveal = [{ id: 'a' as const, maxOpacity: 0.2 }]
    const on = viewerReducer(initial(), { type: 'toggleTonotopy', reveal })
    expect(on.showTonotopy).toBe(true)
    expect(on.display.a.opacity).toBe(0.2)
    const raised = viewerReducer(on, { type: 'setOpacity', id: 'a', opacity: 0.9 })
    const off = viewerReducer(raised, { type: 'toggleTonotopy', reveal })
    expect(off.showTonotopy).toBe(false)
    expect(off.display.a.opacity).toBe(0.9)
  })

  it('turns the section on and frames it, and off without moving the camera', () => {
    const on = viewerReducer(initial(), { type: 'toggleSection', view: 'section' })
    expect(on.showSection).toBe(true)
    expect(on.viewRequest).toEqual({ view: 'section', nonce: 1 })
    const off = viewerReducer(on, { type: 'toggleSection', view: 'section' })
    expect(off.showSection).toBe(false)
    expect(off.viewRequest).toBe(on.viewRequest)
    expect(viewerReducer(initial(), { type: 'toggleSection' }).viewRequest.nonce).toBe(0)
  })

  it('returns the same object for a no-op hover', () => {
    const s = initial()
    expect(viewerReducer(s, { type: 'hover', id: null })).toBe(s)
  })

  it('restores a deep link as a whole state, not a patch', () => {
    let s = viewerReducer(initial(), { type: 'toggleVisible', id: 'a' })
    s = viewerReducer(s, { type: 'toggleLabels' })
    s = viewerReducer(s, { type: 'restoreLink', hash: '#v=1&sel=b&tono=1' })
    expect(s.selected).toBe('b')
    expect(s.showTonotopy).toBe(true)
    expect(s.display.a.visible).toBe(true)
    expect(s.showLabels).toBe(true)
  })

  it('moves the camera when a deep link is restored, even to the same view', () => {
    const one = viewerReducer(initial(), { type: 'restoreLink', hash: 'v=1&view=basal' })
    const two = viewerReducer(one, { type: 'restoreLink', hash: 'v=1&view=basal' })
    expect(two.viewRequest.view).toBe('basal')
    expect(two.viewRequest.nonce).toBeGreaterThan(one.viewRequest.nonce)
    expect(one.viewRequest.nonce).toBeGreaterThan(initial().viewRequest.nonce)
  })

  it('forgets a focus request once a view is asked for, so that a scene still loading shows the view', () => {
    const focused = viewerReducer(initial(), { type: 'focus', id: 'a' })
    expect(focused.focusRequest?.id).toBe('a')
    for (const later of [
      { type: 'requestView', view: 'apical' },
      { type: 'toggleSection', view: 'section' },
      { type: 'restoreLink', hash: '#v=1&view=basal' },
    ] as const) {
      expect(viewerReducer(focused, later).focusRequest).toBeNull()
    }
  })

  it('keeps the focus request when the section is toggled without asking for a view', () => {
    const focused = viewerReducer(initial(), { type: 'focus', id: 'a' })
    const on = viewerReducer(focused, { type: 'toggleSection' })
    expect(on.focusRequest).toBe(focused.focusRequest)
    const off = viewerReducer(on, { type: 'toggleSection', view: 'section' })
    expect(off.focusRequest).toBe(focused.focusRequest)
  })

  it('issues a fresh focus request after a view, even for the same structure', () => {
    const one = viewerReducer(initial(), { type: 'focus', id: 'a' })
    const view = viewerReducer(one, { type: 'requestView', view: 'apical' })
    const two = viewerReducer(view, { type: 'focus', id: 'a' })
    expect(two.focusRequest?.id).toBe('a')
    expect(two.focusRequest).not.toBe(one.focusRequest)
  })

  it('tells each choice of a structure apart, also of the one already selected', () => {
    const one = viewerReducer(initial(), { type: 'select', id: 'a' })
    const two = viewerReducer(one, { type: 'select', id: 'a' })
    expect(two.selected).toBe('a')
    expect(two.selections).toBeGreaterThan(one.selections)
    expect(viewerReducer(two, { type: 'select', id: null }).selections).toBe(two.selections)
  })
})

describe('ear side', () => {
  const defaults = { a: { visible: true, opacity: 1 } }

  it('starts on the modelled side and changes without asking for a view', () => {
    const s = createViewerState(defaults)
    expect(s.side).toBe('right')
    const left = viewerReducer(s, { type: 'setSide', side: 'left' })
    expect(left).toEqual({ ...s, side: 'left' })
    expect(left.viewRequest).toBe(s.viewRequest)
  })
})
