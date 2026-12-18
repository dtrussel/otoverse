/**
 * The page background: a radial gradient behind the canvas. While post-processing runs, the
 * canvas is opaque and draws the same gradient itself (see Effects), so both share these values.
 */
export const BACKDROP = {
  inner: '#1b2536',
  outer: '#0b0f17',
  /** Centre of the gradient, as a fraction of the height from the top. */
  centerY: 0.35,
  /** Where the outer colour is reached, as a fraction of the farthest-corner distance. */
  extent: 0.7,
} as const

export const BACKDROP_CSS = `radial-gradient(ellipse at 50% ${BACKDROP.centerY * 100}%, ${BACKDROP.inner} 0%, ${BACKDROP.outer} ${BACKDROP.extent * 100}%)`
