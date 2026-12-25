/** Which ear is shown. The generated model is a right ear; the left one is its mirror image. */
export const EAR_SIDES = ['left', 'right'] as const
export type EarSide = (typeof EAR_SIDES)[number]

/** The side the generator models (docs/science/research/ear-side.md): shown as it is. */
export const DEFAULT_EAR_SIDE: EarSide = 'right'

export const isEarSide = (v: string): v is EarSide => (EAR_SIDES as readonly string[]).includes(v)

type Point = readonly [number, number, number]

/**
 * A point or direction of the generated model, as it lies on the given side. The mirror plane
 * holds the modiolar axis (+Y) and the round window (+X), so angles keep their origin.
 */
export function onSide([x, y, z]: Point, side: EarSide): [number, number, number] {
  return [x, y, side === DEFAULT_EAR_SIDE ? z : 0 - z]
}
