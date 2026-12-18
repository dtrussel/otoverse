import { describe, expect, it } from 'vitest'
import { greenwoodFrequency } from '../domain/greenwood'
import { frequencyColor, tonotopicColors } from './tonotopy'

describe('tonotopy colours', () => {
  it('maps low and high frequencies to the ends of the scale', () => {
    expect(frequencyColor(greenwoodFrequency(0)).getHexString()).toBe('3b2a6b')
    expect(frequencyColor(greenwoodFrequency(1)).getHexString()).toBe('d63a4a')
    expect(frequencyColor(20000).getHexString()).not.toBe(frequencyColor(200).getHexString())
  })

  it('produces one RGB triple per vertex', () => {
    const colors = tonotopicColors([0, 0.5, 1])
    expect(colors).toHaveLength(9)
    for (const v of colors) expect(v).toBeGreaterThanOrEqual(0)
  })
})
