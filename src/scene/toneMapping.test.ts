import { Color } from 'three'
import { describe, expect, it } from 'vitest'
import { acesFilmic, beforeAcesFilmic } from './toneMapping'

const channels = (c: Color) => [c.r, c.g, c.b]

describe('ACES filmic tone mapping', () => {
  it('darkens dark colours, the reason the backdrop needs compensating', () => {
    const dark = new Color().setRGB(0.01, 0.015, 0.03)
    for (const [out, input] of channels(acesFilmic(dark)).map((v, i) => [v, channels(dark)[i]])) {
      expect(out).toBeLessThan(input ?? 0)
    }
  })

  it('finds the colour that tone maps to a given page colour', () => {
    for (const hex of ['#1b2536', '#0b0f17', '#404a5c', '#000000']) {
      const target = new Color(hex)
      const mapped = acesFilmic(beforeAcesFilmic(target))
      channels(mapped).forEach((v, i) => expect(v).toBeCloseTo(channels(target)[i] ?? NaN, 5))
    }
  })
})
