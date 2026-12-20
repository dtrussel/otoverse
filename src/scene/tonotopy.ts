import { Color } from 'three'
import { COCHLEA_STRUCTURES, type CochleaStructureId } from '../content/cochleaStructures'
import { frequencyFromBase, greenwoodFrequency } from '../domain/greenwood'

/** Perceptually ordered stops (low → high frequency). */
const STOPS: Color[] = [
  '#3b2a6b',
  '#2f5fa8',
  '#1f9e9a',
  '#7cc45a',
  '#f2c84b',
  '#f07a3a',
  '#d63a4a',
].map((c) => new Color(c))

const LOG_MIN = Math.log10(greenwoodFrequency(0))
const LOG_MAX = Math.log10(greenwoodFrequency(1))

/** Colour for a frequency, on a log scale across the Greenwood range. */
export function frequencyColor(hz: number, target = new Color()): Color {
  const t = Math.min(1, Math.max(0, (Math.log10(hz) - LOG_MIN) / (LOG_MAX - LOG_MIN)))
  const scaled = t * (STOPS.length - 1)
  const i = Math.min(STOPS.length - 2, Math.floor(scaled))
  const [from, to] = STOPS.slice(i, i + 2) as [Color, Color]
  return target.copy(from).lerp(to, scaled - i)
}

/** CSS gradient matching frequencyColor, low → high. */
export const TONOTOPY_GRADIENT = `linear-gradient(90deg, ${STOPS.map((c) => `#${c.getHexString()}`).join(', ')})`

/** Vertex colours for a mesh whose uv.x is the fraction along the partition from the base. */
export function tonotopicColors(uvX: readonly number[]): Float32Array {
  const out = new Float32Array(uvX.length * 3)
  const c = new Color()
  uvX.forEach((x, i) => {
    frequencyColor(frequencyFromBase(x), c)
    out.set([c.r, c.g, c.b], i * 3)
  })
  return out
}

/**
 * The characteristic frequency under the pointer on a structure that carries the tonotopic map
 * (`tonotopic` in its content), from the hit's uv.x; null on any other structure.
 */
export function probeFrequency(id: CochleaStructureId, uvX: number): number | null {
  return COCHLEA_STRUCTURES[id].tonotopic ? frequencyFromBase(uvX) : null
}
