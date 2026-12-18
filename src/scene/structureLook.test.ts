import { Color } from 'three'
import { describe, expect, it } from 'vitest'
import type { Tissue } from '../content/cochleaStructures'
import { surfaceColor } from './structureLook'

const hsl = (hex: string) => new Color(hex).getHSL({ h: 0, s: 0, l: 0 })

describe('structure look', () => {
  // The scala tympani key colour, a saturated blue.
  const key = '#6b9edb'
  const look = (tissue: Tissue) => ({ color: key, tissue })

  it('shows the key colour at full strength on a selected or hovered structure', () => {
    expect(surfaceColor(look('fluid'), true)).toBe(key)
    expect(surfaceColor(look('bone'), true)).toBe(key)
  })

  it('tints a resting structure toward its tissue while keeping the key hue', () => {
    const resting = surfaceColor(look('bone'), false)
    expect(resting).not.toBe(key)
    // Ivory bone: the resting colour is lighter and less saturated than the key colour...
    expect(hsl(resting).s).toBeLessThan(hsl(key).s)
    expect(hsl(resting).l).toBeGreaterThan(hsl(key).l)
    // ...but still reads as the same colour as the dot in the structures panel.
    expect(Math.abs(hsl(resting).h - hsl(key).h)).toBeLessThan(0.03)
  })

  it('gives each tissue its own resting colour', () => {
    const looks = (['bone', 'fluid', 'membrane', 'soft-tissue'] as const).map((t) =>
      surfaceColor(look(t), false),
    )
    expect(new Set(looks).size).toBe(4)
  })
})
