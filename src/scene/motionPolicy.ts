export interface CameraMoveConditions {
  /** The user prefers reduced motion (`prefers-reduced-motion: reduce`). */
  reducedMotion: boolean
  /** The move sets up the view the page opens with, not one the user asked for since. */
  initial: boolean
}

/**
 * How the camera reaches a new pose: a smooth flight, or a jump straight to it. The view the
 * page opens with is a jump; so is every move under reduced motion, where a flight around the
 * model is exactly the large-scale motion the preference asks to avoid (WCAG 2.3.3).
 */
export function cameraTransition(c: CameraMoveConditions): 'animate' | 'jump' {
  return c.reducedMotion || c.initial ? 'jump' : 'animate'
}
