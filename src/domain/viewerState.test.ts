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

describe('electrode array', () => {
  type Array = 'straight' | 'curved'
  const start = () =>
    createViewerState<Id, Array>(
      { a: { visible: true, opacity: 1 }, b: { visible: true, opacity: 0.4 } },
      { straight: 3, curved: 5 },
    )
  const reveal = [
    { id: 'a' as const, maxOpacity: 0.2 },
    { id: 'b' as const, maxOpacity: 0.5 },
  ]
  const chosen = () => viewerReducer(start(), { type: 'chooseArray', array: 'straight', reveal })

  it('is not shown until one is chosen', () => {
    expect(start().array).toBeNull()
  })

  it('opens the details of the chosen array and uncovers it, without moving the camera', () => {
    const s = chosen()
    expect(s.array).toBe('straight')
    expect(s.arrayLoad).toBe('loading')
    expect(s.selected).toBe('straight')
    expect(s.selections).toBe(1)
    expect(s.display.a.opacity).toBe(0.2)
    expect(s.display.b.opacity).toBe(0.4)
    expect(s.viewRequest).toEqual(start().viewRequest)
    expect(s.focusRequest).toBeNull()
  })

  it('stays while structures are selected, isolated, shown or reset', () => {
    let s = viewerReducer(chosen(), { type: 'select', id: 'a' })
    expect([s.array, s.selected]).toEqual(['straight', 'a'])
    s = viewerReducer(s, { type: 'isolate', id: 'b' })
    expect([s.array, s.selected, s.display.a.visible]).toEqual(['straight', 'b', false])
    s = viewerReducer(s, { type: 'showAll' })
    s = viewerReducer(s, { type: 'resetDisplay' })
    s = viewerReducer(s, { type: 'select', id: null })
    expect([s.array, s.selected]).toEqual(['straight', null])
  })

  it('brings its details back when it is selected or chosen again, leaving the display alone', () => {
    let s = viewerReducer(chosen(), { type: 'arrayLoad', array: 'straight', status: 'ready' })
    s = viewerReducer(s, { type: 'setOpacity', id: 'a', opacity: 0.9 })
    s = viewerReducer(s, { type: 'select', id: 'a' })
    for (const again of [
      { type: 'select', id: 'straight' },
      { type: 'chooseArray', array: 'straight', reveal },
    ] as const) {
      const back = viewerReducer(s, again)
      expect(back.selected).toBe('straight')
      expect(back.selections).toBeGreaterThan(s.selections)
      expect(back.display).toEqual(s.display)
      expect(back.arrayLoad).toBe('ready')
    }
  })

  it('cannot be selected while it is not shown', () => {
    expect(viewerReducer(chosen(), { type: 'select', id: 'curved' }).selected).toBe('straight')
  })

  it('goes with its selection and hover when None is chosen; opacities stay until Reset', () => {
    const hovered = viewerReducer(chosen(), { type: 'hover', id: 'straight' })
    const none = viewerReducer(hovered, { type: 'chooseArray', array: null })
    expect([none.array, none.selected, none.hovered]).toEqual([null, null, null])
    expect(none.display.a.opacity).toBe(0.2)
    expect(viewerReducer(none, { type: 'resetDisplay' }).display).toEqual(start().display)
  })

  it('leaves a selected structure selected when None is chosen', () => {
    const s = viewerReducer(chosen(), { type: 'select', id: 'a' })
    expect(viewerReducer(s, { type: 'chooseArray', array: null }).selected).toBe('a')
  })

  it('reports how loading went, for the array shown only', () => {
    const failed = viewerReducer(chosen(), {
      type: 'arrayLoad',
      array: 'straight',
      status: 'failed',
    })
    expect(failed.arrayLoad).toBe('failed')
    const other = viewerReducer(failed, { type: 'chooseArray', array: 'curved' })
    expect([other.arrayLoad, other.selected]).toEqual(['loading', 'curved'])
    const late = viewerReducer(other, { type: 'arrayLoad', array: 'straight', status: 'ready' })
    expect(late.arrayLoad).toBe('loading')
  })

  it('tries again when an array that failed to load is chosen again', () => {
    const failed = viewerReducer(chosen(), {
      type: 'arrayLoad',
      array: 'straight',
      status: 'failed',
    })
    const again = viewerReducer(failed, { type: 'chooseArray', array: 'straight' })
    expect(again.arrayLoad).toBe('loading')
  })

  describe('contact', () => {
    const contact = (id: Array, n: number) => ({ type: 'select', id, contact: n }) as const
    const third = () => viewerReducer(chosen(), contact('straight', 3))

    it('is selected with its array, whose details open', () => {
      const s = viewerReducer(
        viewerReducer(chosen(), { type: 'select', id: 'a' }),
        contact('straight', 2),
      )
      expect([s.selected, s.contact]).toEqual(['straight', 2])
      expect(s.selections).toBe(3)
    })

    it('is one the array has', () => {
      for (const n of [0, 4, 1.5])
        expect(viewerReducer(third(), contact('straight', n)).contact, String(n)).toBeNull()
      const curved = viewerReducer(chosen(), { type: 'chooseArray', array: 'curved' })
      expect(viewerReducer(curved, contact('curved', 5)).contact).toBe(5)
      expect(viewerReducer(third(), contact('curved', 1)).contact).toBe(3)
    })

    it('is cleared by selecting anything else, and by changing or removing the array', () => {
      for (const action of [
        { type: 'select', id: 'straight' },
        { type: 'select', id: 'a' },
        { type: 'select', id: null },
        { type: 'isolate', id: 'a' },
        { type: 'chooseArray', array: 'curved' },
        { type: 'chooseArray', array: null },
      ] as const)
        expect(viewerReducer(third(), action).contact, JSON.stringify(action)).toBeNull()
    })

    it('stays while the display, the section, the view or the ear changes', () => {
      for (const action of [
        { type: 'toggleSection', view: 'section' },
        { type: 'setSide', side: 'left' },
        { type: 'requestView', view: 'apical' },
        { type: 'toggleVisible', id: 'a' },
        { type: 'resetDisplay' },
        { type: 'hover', id: 'a' },
      ] as const)
        expect(viewerReducer(third(), action).contact, action.type).toBe(3)
    })

    it('is hovered apart from the rest of the array', () => {
      const over = viewerReducer(third(), { type: 'hover', id: 'straight', contact: 1 })
      expect([over.hovered, over.hoveredContact, over.contact]).toEqual(['straight', 1, 3])
      const body = viewerReducer(over, { type: 'hover', id: 'straight' })
      expect([body.hovered, body.hoveredContact]).toEqual(['straight', null])
      expect(viewerReducer(over, { type: 'hover', id: null }).hoveredContact).toBeNull()
      for (const array of ['curved', null] as const)
        expect(viewerReducer(over, { type: 'chooseArray', array }).hoveredContact).toBeNull()
    })
  })
})
