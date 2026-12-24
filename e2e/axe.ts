import AxeBuilder from '@axe-core/playwright'
import { expect, type Page } from '@playwright/test'

/**
 * WCAG 2.1 A and AA, the level the atlas commits to, plus axe's best practices (landmarks,
 * headings). See docs/architecture.md, Accessibility. Together they hold every rule axe runs by
 * default.
 */
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']

/**
 * No violations, and nothing left for review except colour contrast: axe cannot see through
 * the WebGL canvas to tell the colour behind translucent text, so a11y.spec.ts checks contrast
 * against the worst scene instead (`expectReadableOnAnyScene`).
 */
export async function expectNoViolations(page: Page) {
  const { violations, incomplete } = await new AxeBuilder({ page }).withTags(TAGS).analyze()
  const summary = [...violations, ...incomplete.filter((r) => r.id !== 'color-contrast')].map(
    (v) => ({ rule: v.id, help: v.help, nodes: v.nodes.map((n) => n.target.join(' ')) }),
  )
  expect(summary).toEqual([])
}
