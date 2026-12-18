/**
 * Greenwood frequency-position function for the human cochlea
 * (Greenwood 1990): F = A * (10^(a*x) - k), with x the relative distance
 * from the apex (0 = apex, 1 = base), A = 165.4 Hz, a = 2.1, k = 0.88.
 *
 * The function is defined along the organ of Corti. Otoverse applies it along
 * the modelled basilar membrane by relative length, which is an approximation.
 */
export const GREENWOOD_HUMAN = { A: 165.4, a: 2.1, k: 0.88 } as const

export function greenwoodFrequency(xFromApex: number, c = GREENWOOD_HUMAN): number {
  const x = Math.min(1, Math.max(0, xFromApex))
  return c.A * (10 ** (c.a * x) - c.k)
}

/** Inverse: relative distance from the apex for a frequency in Hz. */
export function greenwoodPosition(frequencyHz: number, c = GREENWOOD_HUMAN): number {
  return Math.log10(frequencyHz / c.A + c.k) / c.a
}

/** Frequency at a fraction along the partition measured from the base. */
export function frequencyFromBase(fractionFromBase: number): number {
  return greenwoodFrequency(1 - fractionFromBase)
}

export function formatFrequency(hz: number): string {
  if (hz >= 1000) {
    const khz = hz / 1000
    return `${khz >= 10 ? khz.toFixed(1) : khz.toFixed(2)} kHz`
  }
  return `${Math.round(hz)} Hz`
}
