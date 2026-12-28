import { Color } from 'three'
import { isArrayId, type PartId } from '../content/arrays'
import { COCHLEA_STRUCTURES } from '../content/cochleaStructures'
import { TONOTOPY_STOPS } from '../content/tonotopyScale'
import { frequencyFromBase, greenwoodFrequency } from '../domain/greenwood'

const STOPS = TONOTOPY_STOPS.map((c) => new Color(c))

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
 * (`tonotopic` in its content), from the hit's uv.x; null on any other part.
 */
export function probeFrequency(id: PartId, uvX: number): number | null {
  return !isArrayId(id) && COCHLEA_STRUCTURES[id].tonotopic ? frequencyFromBase(uvX) : null
}
