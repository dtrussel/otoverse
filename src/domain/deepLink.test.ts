import { describe, expect, it } from 'vitest'
import { deserialize, serialize } from './deepLink'
import { createViewerState, viewerReducer, type ViewerState } from './viewerState'

type Id = 'a' | 'b'
const fresh = () =>
  createViewerState<Id>({ a: { visible: true, opacity: 1 }, b: { visible: true, opacity: 0.4 } })

describe('deep link', () => {
  it('writes the section as sec=1', () => {
    const s = viewerReducer(fresh(), { type: 'toggleSection' })
    expect(serialize(s)).toBe('v=1&sec=1')
    expect(deserialize('v=1&sec=1', fresh()).showSection).toBe(true)
    expect(deserialize('v=1&sec=yes', fresh()).showSection).toBe(false)
  })

  it('writes the Section close-up view with its section', () => {
    const s = viewerReducer(fresh(), { type: 'requestView', view: 'section-detail' })
    expect(serialize(s)).toBe('v=1&view=section-detail&sec=1')
    const back = deserialize('v=1&view=section-detail&sec=1', fresh())
    expect(back.viewRequest.view).toBe('section-detail')
    expect(back.showSection).toBe(true)
  })

  it('opens a Section close-up link without sec on the cut, never on closed geometry', () => {
    const back = deserialize('v=1&view=section-detail', fresh())
    expect(back.viewRequest.view).toBe('section-detail')
    expect(back.showSection).toBe(true)
    expect(deserialize('v=1&view=apical', fresh()).showSection).toBe(false)
  })

  it('writes nothing for the default state', () => {
    expect(serialize(fresh())).toBe('')
  })

  it('writes only what differs from the defaults, version first', () => {
    let s = fresh()
    s = viewerReducer(s, { type: 'requestView', view: 'apical' })
    s = viewerReducer(s, { type: 'select', id: 'a' })
    s = viewerReducer(s, { type: 'toggleVisible', id: 'b' })
    s = viewerReducer(s, { type: 'setOpacity', id: 'a', opacity: 0.25 })
    s = viewerReducer(s, { type: 'toggleLabels' })
    s = viewerReducer(s, { type: 'toggleTonotopy' })
    expect(serialize(s)).toBe('v=1&view=apical&sel=a&hide=b&op=a:0.25&labels=0&tono=1')
  })

  it('rounds opacity to two decimals', () => {
    const s = viewerReducer(fresh(), { type: 'setOpacity', id: 'b', opacity: 0.123456 })
    expect(serialize(s)).toBe('v=1&op=b:0.12')
  })

  it('restores view, selection, display and overlays from a hash', () => {
    const s = deserialize('#v=1&view=apical&sel=a&hide=b&op=a:0.25&labels=0&tono=1', fresh())
    expect(s.viewRequest.view).toBe('apical')
    expect(s.selected).toBe('a')
    expect(s.display).toEqual({
      a: { visible: true, opacity: 0.25 },
      b: { visible: false, opacity: 0.4 },
    })
    expect(s.showLabels).toBe(false)
    expect(s.showTonotopy).toBe(true)
  })

  it('round-trips states built through explorer actions', () => {
    const hiddenByDefault = createViewerState<Id>({
      a: { visible: false, opacity: 1 },
      b: { visible: true, opacity: 0.4 },
    })
    const cases: [string, typeof hiddenByDefault][] = [
      ['opacity', viewerReducer(fresh(), { type: 'setOpacity', id: 'b', opacity: 0.85 })],
      ['labels', viewerReducer(fresh(), { type: 'toggleLabels' })],
      ['hide', viewerReducer(fresh(), { type: 'toggleVisible', id: 'a' })],
      ['select', viewerReducer(fresh(), { type: 'select', id: 'b' })],
      ['isolate', viewerReducer(fresh(), { type: 'isolate', id: 'b' })],
      ['view', viewerReducer(fresh(), { type: 'requestView', view: 'round-window' })],
      ['section', viewerReducer(fresh(), { type: 'toggleSection', view: 'section' })],
      [
        'tonotopy reveal',
        viewerReducer(fresh(), { type: 'toggleTonotopy', reveal: [{ id: 'a', maxOpacity: 0.15 }] }),
      ],
      [
        'show a default-hidden structure',
        viewerReducer(hiddenByDefault, { type: 'toggleVisible', id: 'a' }),
      ],
      [
        'select a default-hidden structure',
        viewerReducer(hiddenByDefault, { type: 'select', id: 'a' }),
      ],
    ]
    for (const [name, s] of cases) {
      const base = createViewerState(s.defaults)
      const back = deserialize(serialize(s), base)
      expect({ name, ...linked(back) }).toEqual({ name, ...linked(s) })
    }
  })

  it('ignores what it does not understand and keeps the rest', () => {
    const s = deserialize(
      'v=1&view=sideways&sel=zz&hide=zz,b,&op=a:abc,b:,zz:0.5,b&labels=maybe&foo=1&%E0%A4%A=1',
      fresh(),
    )
    expect(s.viewRequest.view).toBe('overview')
    expect(s.selected).toBeNull()
    expect(s.display).toEqual({
      a: { visible: true, opacity: 1 },
      b: { visible: false, opacity: 0.4 },
    })
    expect(s.showLabels).toBe(true)
  })

  it('clamps opacity into [0, 1]', () => {
    const s = deserialize('v=1&op=a:7,b:-2', fresh())
    expect(s.display.a.opacity).toBe(1)
    expect(s.display.b.opacity).toBe(0)
  })

  it('uses the first value of a repeated key', () => {
    expect(deserialize('v=1&view=basal&view=apical', fresh()).viewRequest.view).toBe('basal')
  })

  it('treats a missing or unknown version as an empty link', () => {
    for (const hash of ['view=apical', 'v=2&view=apical', 'v=1&view=api', 'garbage', '&&=&v']) {
      expect(() => deserialize(hash, fresh())).not.toThrow()
    }
    for (const hash of ['view=apical', 'v=2&view=apical', 'v=1&view=api', 'garbage', '&&=&v']) {
      expect(deserialize(hash, fresh())).toEqual(fresh())
    }
  })

  it('keeps a selected structure visible even if the link hides it', () => {
    const s = deserialize('v=1&sel=b&hide=a,b', fresh())
    expect(s.selected).toBe('b')
    expect(s.display.b.visible).toBe(true)
    expect(s.display.a.visible).toBe(false)
  })

  it('does not treat inherited object keys as structure ids', () => {
    const s = deserialize('v=1&sel=constructor&hide=__proto__,toString', fresh())
    expect(s.selected).toBeNull()
    expect(s.display).toEqual(fresh().display)
  })

  it('describes the whole shareable state, not a patch on the base', () => {
    let base = viewerReducer(fresh(), { type: 'toggleVisible', id: 'a' })
    base = viewerReducer(base, { type: 'select', id: 'b' })
    base = viewerReducer(base, { type: 'toggleLabels' })
    base = viewerReducer(base, { type: 'hover', id: 'a' })
    const s = deserialize('v=1&tono=1', base)
    expect(linked(s)).toEqual({ ...linked(fresh()), showTonotopy: true })
    // Transient, non-linked state is kept.
    expect(s.hovered).toBe('a')
    expect(deserialize('', base)).toEqual({
      ...base,
      ...fresh(),
      hovered: 'a',
      selections: 1,
    })
  })

  it('round-trips ids that contain separator characters', () => {
    type Odd = 'x:1' | 'y,2&z=#%'
    const odd = createViewerState<Odd>({
      'x:1': { visible: true, opacity: 1 },
      'y,2&z=#%': { visible: true, opacity: 1 },
    })
    let s = viewerReducer(odd, { type: 'select', id: 'y,2&z=#%' })
    s = viewerReducer(s, { type: 'toggleVisible', id: 'x:1' })
    s = viewerReducer(s, { type: 'setOpacity', id: 'y,2&z=#%', opacity: 0.5 })
    expect(linked(deserialize(serialize(s), odd))).toEqual(linked(s))
  })

  it('restores the default state from an empty hash', () => {
    expect(deserialize('', fresh())).toEqual(fresh())
    expect(deserialize('#', fresh())).toEqual(fresh())
  })
})

/** The fields a deep link carries. */
function linked<Id extends string>(s: ViewerState<Id>) {
  return {
    view: s.viewRequest.view,
    selected: s.selected,
    display: s.display,
    showLabels: s.showLabels,
    showTonotopy: s.showTonotopy,
  }
}

describe('ear side in a link', () => {
  const state = () => createViewerState({ a: { visible: true, opacity: 1 } })

  it('is written only for the side that is not the default, and read back', () => {
    expect(serialize(state())).toBe('')
    const hash = serialize({ ...state(), side: 'left' as const })
    expect(hash).toBe('v=1&side=left')
    expect(deserialize(hash, state()).side).toBe('left')
  })

  it('is the default side in links without it, or with one it does not know', () => {
    const left = { ...state(), side: 'left' as const }
    for (const hash of ['', 'v=1&labels=0', 'v=1&side=both', 'v=1&side=', 'side=left'])
      expect(deserialize(hash, left).side, hash).toBe('right')
  })
})

describe('electrode array in a link', () => {
  const state = () =>
    createViewerState<Id, 'straight' | 'curved'>(
      { a: { visible: true, opacity: 1 }, b: { visible: true, opacity: 0.4 } },
      { straight: 3, curved: 5 },
    )
  const shown = () => viewerReducer(state(), { type: 'chooseArray', array: 'straight' })

  it('is written when one is shown, with its details, a structure or nothing selected', () => {
    const cases = [
      [shown(), 'v=1&sel=straight&array=straight'],
      [viewerReducer(shown(), { type: 'select', id: 'a' }), 'v=1&sel=a&array=straight'],
      [viewerReducer(shown(), { type: 'select', id: null }), 'v=1&array=straight'],
      [state(), ''],
    ] as const
    for (const [s, link] of cases) {
      expect(serialize(s)).toBe(link)
      const back = deserialize(link, state())
      expect([back.array, back.selected], link).toEqual([s.array, s.selected])
    }
  })

  it('is absent in links without it or with one it does not know', () => {
    for (const link of [
      'v=1&sel=a',
      'v=1&sel=a&array=zz',
      'v=1&sel=a&array=%E0%A4%A',
      'v=1&sel=a&array=',
    ]) {
      const back = deserialize(link, shown())
      expect([back.array, back.selected], link).toEqual([null, 'a'])
    }
  })

  it('selects an array only when the link shows it', () => {
    for (const link of ['v=1&sel=straight', 'v=1&sel=straight&array=curved'])
      expect(deserialize(link, state()).selected, link).toBeNull()
  })

  it('is not loaded again by a link to the same array', () => {
    const ready = viewerReducer(shown(), { type: 'arrayLoad', array: 'straight', status: 'ready' })
    expect(deserialize('v=1&array=straight', ready).arrayLoad).toBe('ready')
    expect(deserialize('v=1&array=curved', ready).arrayLoad).toBe('loading')
  })

  it('carries the selected contact, there and back', () => {
    const s = viewerReducer(shown(), { type: 'select', id: 'straight', contact: 3 })
    const link = 'v=1&sel=straight&array=straight&contact=3'
    expect(serialize(s)).toBe(link)
    const back = deserialize(link, state())
    expect([back.selected, back.contact]).toEqual(['straight', 3])
  })

  it('ignores a contact the selected array does not have, or that is malformed', () => {
    const links = [
      ...['0', '4', '-1', '1.5', '01', '1e0', ' 2', '%32%', 'two', '', '0x1'].map(
        (n) => `v=1&sel=straight&array=straight&contact=${n}`,
      ),
      'v=1&sel=straight&array=straight',
    ]
    for (const link of links) {
      const back = deserialize(link, shown())
      expect([back.array, back.selected, back.contact], link).toEqual([
        'straight',
        'straight',
        null,
      ])
    }
    expect(deserialize('v=1&sel=curved&array=curved&contact=4', state()).contact).toBe(4)
  })

  it('has a contact only while the details of its array are open', () => {
    for (const link of [
      'v=1&contact=2',
      'v=1&array=straight&contact=2',
      'v=1&sel=a&array=straight&contact=2',
      'v=1&sel=straight&contact=2',
    ])
      expect(deserialize(link, state()).contact, link).toBeNull()
  })
})
