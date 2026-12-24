/** Tonotopy colours, low → high frequency: perceptually ordered, evenly spaced stops. */
export const TONOTOPY_STOPS = [
  '#3b2a6b',
  '#2f5fa8',
  '#1f9e9a',
  '#7cc45a',
  '#f2c84b',
  '#f07a3a',
  '#d63a4a',
] as const

/** The same scale as a CSS gradient, for the legend. The scene interpolates it in three.js. */
export const TONOTOPY_GRADIENT = `linear-gradient(90deg, ${TONOTOPY_STOPS.join(', ')})`
