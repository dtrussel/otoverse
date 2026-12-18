import { describe, expect, it } from 'vitest'
import { createFrameBudget } from './frameBudget'

/** Feeds frames `interval` ms apart, starting at `start`; returns the time of the last one. */
function run(
  budget: ReturnType<typeof createFrameBudget>,
  start: number,
  n: number,
  interval: number,
) {
  let t = start
  for (let i = 0; i < n; i++) budget.frame((t += interval))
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

  it('ignores the idle gaps of on-demand rendering', () => {
    // A static scene renders a single frame now and then: that is not a slow frame rate.
    const budget = createFrameBudget()
    for (let i = 1; i <= 200; i++) budget.frame(i * 3000)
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
