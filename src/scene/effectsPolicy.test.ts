import { describe, expect, it } from 'vitest'
import { effectsEnabled } from './effectsPolicy'

const normal = { reducedMotion: false, software: false, overBudget: false, forced: false }

describe('effectsEnabled', () => {
  it('shows the effects on a capable GPU', () => {
    expect(effectsEnabled(normal)).toBe(true)
  })

  it('keeps the plainer look under reduced motion, in software and over budget', () => {
    expect(effectsEnabled({ ...normal, reducedMotion: true })).toBe(false)
    expect(effectsEnabled({ ...normal, software: true })).toBe(false)
    expect(effectsEnabled({ ...normal, overBudget: true })).toBe(false)
  })

  it('shows the effects when a test forces them, even in software and over budget', () => {
    expect(effectsEnabled({ ...normal, forced: true, software: true, overBudget: true })).toBe(true)
  })
})
