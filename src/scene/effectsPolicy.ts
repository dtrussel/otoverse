declare global {
  interface Window {
    /**
     * Test-only switch: `true` forces the post-processing effects on, whatever the renderer
     * and the frame budget say, so that the E2E tests (SwiftShader) still exercise
     * `Effects.tsx`. Set before the page's scripts run (Playwright `page.addInitScript`);
     * nothing in the app, the URL or the deep link sets it.
     */
    __otoverseForceEffects?: boolean
  }
}

/** Whether a test has forced the effects on (see `Window.__otoverseForceEffects`). */
export function effectsForced(): boolean {
  return typeof window !== 'undefined' && window.__otoverseForceEffects === true
}

export interface EffectsConditions {
  /** The user prefers reduced motion. */
  reducedMotion: boolean
  /** The browser renders WebGL in software (see `isSoftwareRenderer`). */
  software: boolean
  /** The frame budget found the effects too costly on this device. */
  overBudget: boolean
  /** A test forced the effects on (`effectsForced`). */
  forced: boolean
}

/**
 * Whether the post-processing effects are shown. They are off under reduced motion, on
 * software rasterizers (a deliberate plainer look, not a stopgap) and once over the frame
 * budget; a test can force them on regardless.
 */
export function effectsEnabled(c: EffectsConditions): boolean {
  if (c.forced) return true
  return !c.reducedMotion && !c.software && !c.overBudget
}
