import type { MeshStandardMaterial, WebGLProgramParametersWithUniforms } from 'three'
import { CUT_PATTERN_INDEX, type CutPattern } from './cutPattern'

/**
 * Procedural tissue textures for the section caps (see `cutPattern`). Computed in the cap's
 * plane, in millimetres, with local +Y along the modiolar axis. Cheap: a few hashes and one
 * 3×3 cell search per cap pixel; no texture files. Marks fade to their mean tone where they
 * would be smaller than about two pixels, so a zoomed-out section does not shimmer.
 */
const PATTERN_GLSL = /* glsl */ `
uniform int uCutPattern;
uniform float uCutScale;
uniform float uCutStrength;
varying vec2 vCut;

vec2 cutHash2(vec2 p) {
  p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
  return fract(sin(p) * 43758.5453);
}

float cutNoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = cutHash2(i).x;
  float b = cutHash2(i + vec2(1.0, 0.0)).x;
  float c = cutHash2(i + vec2(0.0, 1.0)).x;
  float d = cutHash2(i + vec2(1.0, 1.0)).x;
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// Distances to the nearest and second-nearest jittered cell centre (Worley noise).
vec2 cutCells(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  float d1 = 8.0;
  float d2 = 8.0;
  for (int y = -1; y <= 1; y++) {
    for (int x = -1; x <= 1; x++) {
      vec2 g = vec2(float(x), float(y));
      vec2 o = g + 0.15 + 0.7 * cutHash2(i + g) - f;
      float d = dot(o, o);
      if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) { d2 = d; }
    }
  }
  return sqrt(vec2(d1, d2));
}

// How much to darken the cap here (0 = not at all, 1 = by the full strength).
float cutMark(vec2 mm) {
  vec2 q = mm / uCutScale;
  float mottle = cutNoise(q * 0.3);
  if (uCutPattern == 1) {
    // Bone: mottled matrix, small elongated lacunae.
    vec2 c = cutCells(q * vec2(1.0, 0.6));
    float lacuna = 1.0 - smoothstep(0.1, 0.2, c.x);
    return 0.35 * mottle + lacuna;
  }
  if (uCutPattern == 2) {
    // Fibrous: wavy, roughly parallel bundles.
    float y = q.y + 0.6 * cutNoise(vec2(q.x * 0.25, q.y * 0.5));
    float line = smoothstep(0.55, 1.0, 0.5 + 0.5 * sin(6.2832 * y));
    return 0.3 * mottle + 0.75 * line;
  }
  if (uCutPattern == 3) {
    // Cellular: pale cell borders, darker nuclei.
    vec2 c = cutCells(q);
    float border = 1.0 - smoothstep(0.0, 0.1, c.y - c.x);
    float nucleus = 1.0 - smoothstep(0.16, 0.26, c.x);
    return 0.2 * mottle + 0.45 * border + nucleus;
  }
  if (uCutPattern == 4) {
    // Nerve fibres: long, fine, broken lines along the modiolar axis.
    float x = q.x + 0.5 * cutNoise(vec2(q.x * 0.3, q.y * 0.08));
    float line = smoothstep(0.6, 1.0, 0.5 + 0.5 * sin(6.2832 * x));
    float breaks = smoothstep(0.25, 0.6, cutNoise(vec2(q.x * 1.0, q.y * 0.15)));
    return 0.25 * mottle + 0.8 * line * breaks;
  }
  return 0.0;
}
`

const VERTEX_GLSL = /* glsl */ `
#include <begin_vertex>
vCut = position.xy;
`

const FRAGMENT_GLSL = /* glsl */ `
#include <color_fragment>
if (uCutPattern != 0) {
  float pixels = uCutScale / max(length(fwidth(vCut)), 1e-6);
  float detail = smoothstep(2.0, 5.0, pixels);
  float mark = mix(0.35, cutMark(vCut), detail);
  diffuseColor.rgb *= 1.0 - uCutStrength * clamp(mark, 0.0, 1.0);
}
`

/**
 * Adds the tissue texture to a section cap's material. The program is shared by every cap (the
 * pattern is a uniform), so the texture adds no shader compiles per structure.
 */
export function applyCutPattern(material: MeshStandardMaterial, pattern: CutPattern): void {
  const uniforms = {
    uCutPattern: { value: CUT_PATTERN_INDEX[pattern.kind] },
    uCutScale: { value: pattern.scale },
    uCutStrength: { value: pattern.strength },
  }
  material.onBeforeCompile = (shader: WebGLProgramParametersWithUniforms) => {
    Object.assign(shader.uniforms, uniforms)
    shader.vertexShader = `varying vec2 vCut;\n${shader.vertexShader}`.replace(
      '#include <begin_vertex>',
      VERTEX_GLSL,
    )
    shader.fragmentShader = `${PATTERN_GLSL}\n${shader.fragmentShader}`.replace(
      '#include <color_fragment>',
      FRAGMENT_GLSL,
    )
  }
  material.customProgramCacheKey = () => 'section-cap-pattern'
}
