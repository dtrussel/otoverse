/** Continuous frame intervals judged together. */
const WINDOW = 30
/** Below this median frame rate during continuous rendering, the effects are dropped. */
const MIN_FPS = 40

/**
 * Decides whether the post-processing effects cost too much on this device. Unlike a plain
 * frames-per-second counter it only judges continuous rendering (orbiting, camera
 * transitions): with `frameloop="demand"` a static scene renders rarely, which is not slow.
 * Whether rendering was continuous is told, not guessed from the interval: on a slow device
 * the frames of a camera flight are seconds apart, and those are the frames that matter most.
 * Once over budget it stays there, so the look does not flicker between two states.
 */
export interface FrameBudget {
  /** Whether the effects cost too much; once true, stays true. */
  readonly overBudget: boolean
  /**
   * Report a frame rendered at time `now` (ms). `continued`: the previous frame had already
   * requested this one, so the interval between them is the time a frame took.
   */
  frame(now: number, continued: boolean): void
}

export function createFrameBudget(): FrameBudget {
  let last: number | null = null
  const intervals: number[] = []
  const budget = {
    overBudget: false,
    frame(now: number, continued: boolean) {
      const interval = last === null ? null : now - last
      last = now
      if (budget.overBudget || !continued || interval === null) return
      intervals.push(interval)
      if (intervals.length > WINDOW) intervals.shift()
      if (intervals.length < WINDOW) return
      const median = [...intervals].sort((a, b) => a - b)[WINDOW / 2] ?? 0
      budget.overBudget = median > 1000 / MIN_FPS
    },
  }
  return budget
}

/**
 * Whether a WebGL renderer name (`UNMASKED_RENDERER_WEBGL`) is a software rasterizer: the
 * browser's fallback on blocklisted GPUs, virtual machines and remote desktops (and headless CI).
 * There a single frame of the full post-processing takes seconds, too long to wait for the
 * frame budget to notice.
 */
export function isSoftwareRenderer(renderer: string): boolean {
  return /swiftshader|llvmpipe|softpipe|basic render driver/i.test(renderer)
}
