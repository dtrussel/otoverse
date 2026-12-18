import { Color, Matrix3, Vector3 } from 'three'

/*
 * three.js' ACES filmic tone mapping (ShaderChunk `tonemapping_pars_fragment`, also used by the
 * postprocessing ToneMapping effect), on the CPU, with its inverse. Colours are linear sRGB;
 * exposure is three's default of 1.
 */

// Column-major, as the shader's mat3 constructors.
const INPUT = new Matrix3().fromArray([
  0.59719, 0.076, 0.0284, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777,
])
const OUTPUT = new Matrix3().fromArray([
  1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602,
])
const INPUT_INVERSE = INPUT.clone().invert()
const OUTPUT_INVERSE = OUTPUT.clone().invert()
const EXPOSURE_SCALE = 1 / 0.6

// RRTAndODTFit(v) = (v² + A·v − B) / (C·v² + D·v + E)
const A = 0.0245786
const B = 0.000090537
const C = 0.983729
const D = 0.432951
const E = 0.238081

const fit = (v: number) => (v * (v + A) - B) / (v * (C * v + D) + E)

/** Solves fit(v) = y for the non-negative root. */
function fitInverse(y: number): number {
  const a = 1 - y * C
  const b = A - y * D
  const c = -(B + y * E)
  return (-b + Math.sqrt(b * b - 4 * a * c)) / (2 * a)
}

const toVector = (c: Color) => new Vector3(c.r, c.g, c.b)
const toColor = (v: Vector3) => new Color().setRGB(v.x, v.y, v.z)

export function acesFilmic(color: Color): Color {
  const v = toVector(color).multiplyScalar(EXPOSURE_SCALE).applyMatrix3(INPUT)
  v.set(fit(v.x), fit(v.y), fit(v.z)).applyMatrix3(OUTPUT)
  return toColor(v.clampScalar(0, 1))
}

/** The colour that `acesFilmic` maps onto `color` (for colours inside its output range). */
export function beforeAcesFilmic(color: Color): Color {
  const v = toVector(color).applyMatrix3(OUTPUT_INVERSE)
  v.set(fitInverse(v.x), fitInverse(v.y), fitInverse(v.z))
  return toColor(v.applyMatrix3(INPUT_INVERSE).divideScalar(EXPOSURE_SCALE))
}
