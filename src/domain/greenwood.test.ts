import { describe, expect, it } from 'vitest'
import {
  formatFrequency,
  frequencyFromBase,
  greenwoodFrequency,
  greenwoodPosition,
} from './greenwood'

describe('greenwoodFrequency', () => {
  it('spans the human hearing range from apex to base', () => {
    expect(greenwoodFrequency(0)).toBeCloseTo(165.4 * (1 - 0.88), 6)
    expect(greenwoodFrequency(1)).toBeCloseTo(165.4 * (10 ** 2.1 - 0.88), 6)
    expect(greenwoodFrequency(0)).toBeLessThan(25)
    expect(greenwoodFrequency(1)).toBeGreaterThan(20000)
  })

  it('increases monotonically towards the base', () => {
    const samples = Array.from({ length: 21 }, (_, i) => greenwoodFrequency(i / 20))
    samples.slice(1).forEach((f, i) => expect(f).toBeGreaterThan(samples[i]!))
  })

  it('clamps positions outside the cochlea', () => {
    expect(greenwoodFrequency(-1)).toBe(greenwoodFrequency(0))
    expect(greenwoodFrequency(2)).toBe(greenwoodFrequency(1))
  })

  it('is inverted by greenwoodPosition', () => {
    for (const x of [0.1, 0.35, 0.5, 0.9]) {
      expect(greenwoodPosition(greenwoodFrequency(x))).toBeCloseTo(x, 9)
    }
  })

  it('maps the basal end of the partition to high frequencies', () => {
    expect(frequencyFromBase(0)).toBeGreaterThan(frequencyFromBase(1))
  })
})

describe('formatFrequency', () => {
  it.each([
    [440, '440 Hz'],
    [1000, '1.00 kHz'],
    [4123, '4.12 kHz'],
    [20677, '20.7 kHz'],
  ])('formats %d', (hz, text) => expect(formatFrequency(hz)).toBe(text))
})
