import { describe, expect, it } from 'vitest'
import { DEFAULT_EAR_SIDE, isEarSide, onSide } from './earSide'

describe('ear side', () => {
  it('leaves the generated side as it is and mirrors the other', () => {
    expect(onSide([1, 2, 3], DEFAULT_EAR_SIDE)).toEqual([1, 2, 3])
    expect(onSide([1, 2, 3], 'left')).toEqual([1, 2, -3])
  })

  it('keeps the modiolar axis and the round window direction in place', () => {
    expect(onSide([0, 5, 0], 'left')).toEqual([0, 5, 0])
    expect(onSide([4, 0, 0], 'left')).toEqual([4, 0, 0])
  })

  it('recognises the two sides only', () => {
    expect(['left', 'right', 'Left', '', 'both'].map(isEarSide)).toEqual([
      true,
      true,
      false,
      false,
      false,
    ])
  })
})
