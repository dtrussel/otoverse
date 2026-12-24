import { describe, expect, it } from 'vitest'
import { focusDistance, focusTarget, viewDistanceScale, viewShift } from './framing'

describe('viewDistanceScale', () => {
  const wide = (width: number, height: number) =>
    viewDistanceScale({ width, height, layout: 'wide' })
  const narrow = (width: number, height: number) =>
    viewDistanceScale({ width, height, layout: 'narrow' })

  it('keeps the framing beside the side panels on wide viewports', () => {
    expect(wide(1440, 900)).toBe(1)
    expect(wide(1920, 1080)).toBe(1)
    expect(wide(1024, 768)).toBeCloseTo(1.406, 3)
    expect(wide(768, 1024)).toBeCloseTo(1.875, 3)
  })

  it('moves back on a phone until the width holds what a desktop shows between its panels, and the labels', () => {
    // A vertical field of view: at the same distance, the width shown is height-units × aspect.
    expect(narrow(390, 844) * (390 / 844)).toBeCloseTo(1.1, 5)
    expect(narrow(360, 640) * (360 / 640)).toBeCloseTo(1.1, 5)
  })

  it('never moves closer than the view itself', () => {
    expect(narrow(740, 360)).toBe(1)
  })

  it('follows the layout it is told, not a width of its own', () => {
    // With a larger default font the bottom sheet is already shown at 900 px.
    expect(narrow(900, 700)).toBe(1)
    expect(wide(900, 700)).toBeCloseTo(1.6, 3)
  })
})

describe('focusDistance', () => {
  /** Millimetres that a height (px) of the picture shows at a distance: the camera's fov is 35°. */
  const shown = (px: number, distance: number, height: number) =>
    2 * distance * Math.tan((17.5 * Math.PI) / 180) * (px / height)

  it('depends only on the size of the structure in the wide layout', () => {
    for (const [width, height] of [
      [1440, 900],
      [1024, 768],
    ] as const) {
      const at = (span: number) =>
        focusDistance(span, { width, height, layout: 'wide', insets: null })
      expect(at(8)).toBeCloseTo(12.8, 5)
      expect(at(1)).toBe(6)
      expect(at(20)).toBe(22)
    }
  })

  it.each([
    ['sheet closed', 390, 844, { top: 150, bottom: 160 }],
    ['sheet open', 390, 844, { top: 150, bottom: 460 }],
    ['sheet open on a small phone', 360, 640, { top: 150, bottom: 340 }],
  ])(
    'fits the structure between the sides and the controls of a phone: %s',
    (_, width, height, insets) => {
      const span = 9
      const distance = focusDistance(span, { width, height, layout: 'narrow', insets })
      expect(shown(width, distance, height)).toBeGreaterThan(span)
      expect(shown(height - insets.top - insets.bottom, distance, height)).toBeGreaterThan(span)
    },
  )

  it('stays finite when the controls leave no room', () => {
    const insets = { top: 200, bottom: 400 }
    const distance = focusDistance(9, { width: 320, height: 568, layout: 'narrow', insets })
    expect(Number.isFinite(distance)).toBe(true)
    expect(distance).toBeGreaterThan(0)
  })
})

describe('focusTarget', () => {
  const bounds = { min: [-4, -1, -3], max: [6, 5, 3] } as const
  const anchor = [-4, 0, 0] as const

  it("is the structure's label anchor in the wide layout", () => {
    expect(focusTarget({ bounds, anchor, layout: 'wide' })).toEqual([-4, 0, 0])
  })

  it('is the middle of the structure in the narrow layout, where one side would overflow', () => {
    expect(focusTarget({ bounds, anchor, layout: 'narrow' })).toEqual([1, 2, 0])
  })
})

describe('viewShift', () => {
  it('is nothing without covered edges', () => {
    expect(viewShift(null)).toBe(0)
    expect(viewShift({ top: 80, bottom: 80 })).toBe(0)
  })

  it('moves the picture up by half of what the bottom covers more than the top', () => {
    expect(viewShift({ top: 100, bottom: 500 })).toBe(200)
    expect(viewShift({ top: 100, bottom: 60 })).toBe(-20)
  })
})
