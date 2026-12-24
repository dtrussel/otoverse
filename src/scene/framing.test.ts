import { describe, expect, it } from 'vitest'
import { viewDistanceScale, viewShift } from './framing'

describe('viewDistanceScale', () => {
  it('keeps the framing beside the side panels on wide viewports', () => {
    expect(viewDistanceScale({ width: 1440, height: 900 })).toBe(1)
    expect(viewDistanceScale({ width: 1920, height: 1080 })).toBe(1)
    expect(viewDistanceScale({ width: 1024, height: 768 })).toBeCloseTo(1.406, 3)
    expect(viewDistanceScale({ width: 768, height: 1024 })).toBeCloseTo(1.875, 3)
  })

  it('moves back on a phone until the width holds what a desktop shows between its panels, and the labels', () => {
    // A vertical field of view: at the same distance, the width shown is height-units × aspect.
    const shown = (w: number, h: number) => viewDistanceScale({ width: w, height: h }) * (w / h)
    expect(shown(390, 844)).toBeCloseTo(1.1, 5)
    expect(shown(360, 640)).toBeCloseTo(1.1, 5)
  })

  it('never moves closer than the view itself', () => {
    expect(viewDistanceScale({ width: 740, height: 360 })).toBe(1)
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
