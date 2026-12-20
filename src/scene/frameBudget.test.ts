import { describe, expect, it } from 'vitest'
import { createFrameBudget, isSoftwareRenderer, type FrameBudget } from './frameBudget'

/**
 * Feeds `n` frames `interval` ms apart, starting at `start`, each requested by the frame before
 * it (continuous rendering); returns the time of the last one.
 */
function run(budget: FrameBudget, start: number, n: number, interval: number) {
  let t = start
  for (let i = 0; i < n; i++) budget.frame((t += interval), i > 0)
  return t
}

describe('frame budget', () => {
  it('keeps the effects while continuous rendering is smooth', () => {
    const budget = createFrameBudget()
    run(budget, 0, 300, 1000 / 60)
    expect(budget.overBudget).toBe(false)
  })

  it('drops the effects when continuous rendering is sustainedly slow', () => {
    const budget = createFrameBudget()
    run(budget, 0, 120, 1000 / 20)
    expect(budget.overBudget).toBe(true)
  })

  it('drops the effects when each frame takes seconds', () => {
    // A software rasterizer: the frames of a camera flight arrive seconds apart. They are
    // the slowest frames of all, not idle gaps.
    const budget = createFrameBudget()
    run(budget, 0, 40, 1800)
    expect(budget.overBudget).toBe(true)
  })

  it('ignores the idle gaps of on-demand rendering', () => {
    // A static scene renders a single frame now and then: that is not a slow frame rate.
    const budget = createFrameBudget()
    for (let i = 1; i <= 200; i++) budget.frame(i * 3000, false)
    expect(budget.overBudget).toBe(false)
  })

  it('ignores the gaps between short bursts of frames', () => {
    // A click renders one or two frames, a moment later the next click a few more.
    const budget = createFrameBudget()
    let t = 0
    for (let i = 0; i < 100; i++) t = run(budget, t + 200, 2, 1000 / 60)
    expect(budget.overBudget).toBe(false)
  })

  it('does not judge a short hiccup', () => {
    const budget = createFrameBudget()
    const t = run(budget, 0, 5, 80)
    run(budget, t, 200, 1000 / 60)
    expect(budget.overBudget).toBe(false)
  })

  it('stays dropped once over budget, so the look does not flicker', () => {
    const budget = createFrameBudget()
    const t = run(budget, 0, 120, 1000 / 20)
    run(budget, t, 600, 1000 / 60)
    expect(budget.overBudget).toBe(true)
  })
})

describe('software renderer', () => {
  it.each([
    'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)',
    'Google SwiftShader',
    'llvmpipe (LLVM 15.0.7, 256 bits)',
    'ANGLE (Mesa, llvmpipe (LLVM 17.0.6 256 bits), OpenGL 4.5)',
    'softpipe',
    'ANGLE (Microsoft, Microsoft Basic Render Driver Direct3D11 vs_5_0 ps_5_0, D3D11)',
  ])('recognises %s', (name) => {
    expect(isSoftwareRenderer(name)).toBe(true)
  })

  it.each([
    'ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 (0x00002504) Direct3D11 vs_5_0 ps_5_0, D3D11)',
    'ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)',
    'ANGLE (Apple, ANGLE Metal Renderer: Apple M1, Unspecified Version)',
    'Mali-G78',
    'Adreno (TM) 640',
    'WebKit WebGL',
    '',
  ])('treats %s as a GPU', (name) => {
    expect(isSoftwareRenderer(name)).toBe(false)
  })
})
