import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page } from '@playwright/test'
import { clickLabel } from './narrow'

/**
 * WCAG 2.1 A and AA, the level the atlas commits to, plus axe's best practices (landmarks,
 * headings). See docs/architecture.md, Accessibility.
 */
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']

/**
 * No violations, and nothing left for review except colour contrast: axe cannot see through
 * the WebGL canvas to tell the colour behind translucent text, so `expectReadableOnAnyScene`
 * checks contrast against the worst scene instead.
 */
async function expectNoViolations(page: Page) {
  const { violations, incomplete } = await new AxeBuilder({ page }).withTags(TAGS).analyze()
  const summary = [...violations, ...incomplete.filter((r) => r.id !== 'color-contrast')].map(
    (v) => ({ rule: v.id, help: v.help, nodes: v.nodes.map((n) => n.target.join(' ')) }),
  )
  expect(summary).toEqual([])
}

/**
 * Colour contrast with a white scene behind every panel, the worst a bright cut face could be:
 * the canvas is hidden and the backdrop painted white, so axe can compose the translucent
 * panels over a known colour. (The 3D labels overlap one another, so axe leaves them for
 * review; their plates are sized for this same worst case, see StructureLabels.)
 */
async function expectReadableOnAnyScene(page: Page) {
  await page.addStyleTag({
    content: `canvas { visibility: hidden !important }
      * { backdrop-filter: none !important }
      #root > div { background: #fff !important }`,
  })
  const { violations } = await new AxeBuilder({ page }).withRules(['color-contrast']).analyze()
  const summary = violations.flatMap((v) =>
    v.nodes.map((n) => `${n.target.join(' ')}: ${n.any.map((a) => a.message).join(' ')}`),
  )
  expect(summary).toEqual([])
}

async function openExplorer(page: Page, path = '/') {
  await page.goto(path)
  await expect(page.locator('canvas')).toBeVisible()
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
}

test('the explorer as it first loads', async ({ page }) => {
  await openExplorer(page)
  await expectNoViolations(page)
})

test('a selected structure and its details', async ({ page }) => {
  await openExplorer(page)
  await clickLabel(page, 'Basilar membrane')
  await expect(page.getByRole('complementary', { name: 'Basilar membrane details' })).toBeVisible()
  await expectNoViolations(page)
})

test('each camera view, described for screen readers', async ({ page }) => {
  test.slow()
  await openExplorer(page)
  const scene = page.getByRole('region', { name: 'Interactive 3D model of the cochlea' })
  const views = page.getByRole('navigation', { name: 'Camera views' })
  for (const [view, words] of [
    ['Apical', /Looking down the modiolar axis/],
    ['Basal', /Looking up the modiolar axis/],
    ['Profile', /A side view/],
    ['Round window', /round window membrane/],
    ['Section close-up', /organ of Corti/],
    ['Overview', /The whole cochlea/],
  ] as const) {
    await views.getByRole('button', { name: view }).click()
    await expect(views.getByRole('button', { name: view })).toHaveAttribute('aria-pressed', 'true')
    await expect(page.getByRole('status').filter({ hasText: `${view} view.` })).toContainText(words)
    await expect(scene).toHaveAccessibleDescription(words)
    await expectNoViolations(page)
  }
})

test('the section view, which has no view button, described for screen readers', async ({
  page,
}) => {
  await openExplorer(page, '/#v=1&view=section')
  const scene = page.getByRole('region', { name: 'Interactive 3D model of the cochlea' })
  const words = /The mid-modiolar section/
  await expect(page.getByRole('status').filter({ hasText: 'Section view.' })).toContainText(words)
  await expect(scene).toHaveAccessibleDescription(words)
  await expectNoViolations(page)
})

test('the tonotopy map and the section', async ({ page }) => {
  test.slow()
  await openExplorer(page)
  await page.getByRole('switch', { name: 'Tonotopy' }).click()
  await expect(page.getByLabel('Tonotopy legend')).toContainText('kHz')
  await expectNoViolations(page)
  await page.getByRole('switch', { name: 'Section' }).click()
  await expect(page.getByRole('button', { name: 'Select Scala tympani' })).toBeVisible()
  await expectNoViolations(page)
})

test('a deep link', async ({ page }) => {
  await openExplorer(page, '/#v=1&view=apical&sel=modiolus&tono=1&hide=scala-vestibuli')
  await expect(page.getByRole('complementary', { name: 'Modiolus details' })).toBeVisible()
  await expectNoViolations(page)
})

test('text stays readable over the brightest scene', async ({ page }) => {
  // Every panel at once: the structure list, a structure's details, the tonotopy legend.
  await openExplorer(page, '/#v=1&sel=modiolus&tono=1&sec=1')
  await expect(page.getByRole('complementary', { name: 'Modiolus details' })).toBeVisible()
  await expectReadableOnAnyScene(page)
})

test.describe('with reduced motion', () => {
  test.use({ reducedMotion: 'reduce' })

  test('the camera jumps to a view instead of flying there', async ({ page }) => {
    await openExplorer(page)
    // Clicks Apical and follows a label frame by frame, in the page: a slow renderer gives a
    // flight few frames, but always some between where it starts and where it lands.
    const positions = await page.evaluate(async () => {
      const label = document.querySelector('[aria-label="Select Modiolus"]')
      const apical = [...document.querySelectorAll('nav button')].find(
        (b) => b.textContent === 'Apical',
      )
      if (!(label && apical instanceof HTMLElement)) throw new Error('no label or Apical button')
      apical.click()
      const seen: string[] = []
      for (let i = 0; i < 20; i++) {
        await new Promise(requestAnimationFrame)
        const r = label.getBoundingClientRect()
        seen.push(`${r.x.toFixed(1)},${r.y.toFixed(1)}`)
      }
      return seen
    })
    // Where it was, then where it landed: nothing in between.
    expect(new Set(positions).size).toBe(2)
  })
})
