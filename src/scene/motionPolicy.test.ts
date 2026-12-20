import { describe, expect, it } from 'vitest'
import { cameraTransition } from './motionPolicy'

describe('cameraTransition', () => {
  it('flies the camera to a view the user asks for', () => {
    expect(cameraTransition({ reducedMotion: false, initial: false })).toBe('animate')
  })

  it('jumps to the view the page opens with, so a deep link does not fly in', () => {
    expect(cameraTransition({ reducedMotion: false, initial: true })).toBe('jump')
  })

  it('jumps whenever the user prefers reduced motion', () => {
    expect(cameraTransition({ reducedMotion: true, initial: false })).toBe('jump')
    expect(cameraTransition({ reducedMotion: true, initial: true })).toBe('jump')
  })
})
