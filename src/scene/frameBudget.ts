/** Frames further apart than this are idle gaps of on-demand rendering, not slow frames. */
const IDLE_GAP_MS = 250
/** Continuous frame intervals judged together. */
const WINDOW = 60
/** Below this median frame rate during continuous rendering, the effects are dropped. */
const MIN_FPS = 40

/**
 * Decides whether the post-processing effects cost too much on this device. Unlike a plain
 * frames-per-second counter it only judges continuous rendering (orbiting, camera
 * transitions): with `frameloop="demand"` a static scene renders rarely, which is not slow.
 * Once over budget it stays there, so the look does not flicker between two states.
 */
export interface FrameBudget {
  /** Whether the effects cost too much; once true, stays true. */
  readonly overBudget: boolean
  /** Report a rendered frame at time `now` (ms). */
  frame(now: number): void
}

export function createFrameBudget(): FrameBudget {
  let last: number | null = null
  const intervals: number[] = []
  const budget = {
    overBudget: false,
    frame(now: number) {
      const gap = last === null ? Infinity : now - last
      last = now
      if (budget.overBudget || gap > IDLE_GAP_MS) return
      intervals.push(gap)
      if (intervals.length > WINDOW) intervals.shift()
      if (intervals.length < WINDOW) return
      const median = [...intervals].sort((a, b) => a - b)[WINDOW / 2] ?? 0
      budget.overBudget = median > 1000 / MIN_FPS
    },
  }
  return budget
}
