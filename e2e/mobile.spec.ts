import { expect, test, type Page } from '@playwright/test'
import { expectNoViolations } from './axe'
import { SCENE_CHUNK } from './scene'

/** What only the narrow layout has: the bottom sheet. The shared flows run here too. */
test.skip(({ isMobile }) => !isMobile, 'the bottom sheet is only shown below 768 px')

const sheetButton = (page: Page, name: string) => page.getByRole('button', { name, exact: true })

async function openExplorer(page: Page, path = '/') {
  await page.goto(path)
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
}

for (const [width, height] of [
  [390, 844],
  [360, 640],
  [320, 568],
] as const) {
  test(`every control stays reachable at ${width} × ${height}, sheet closed or open`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height })
    await openExplorer(page)
    const views = page.getByRole('navigation', { name: 'Camera views' })
    const reachable = async () => {
      // `trial` checks that the button can be scrolled to and that nothing covers it.
      for (const b of await views.getByRole('button').all()) await b.click({ trial: true })
      for (const b of await page.getByRole('switch').all()) await b.click({ trial: true })
      await page.getByRole('button', { name: 'Copy link' }).click({ trial: true })
      await expect(page.getByText(/not for clinical use/)).toBeInViewport({ ratio: 1 })
    }
    await reachable()
    await sheetButton(page, 'Structures').click()
    await expect(page.getByRole('button', { name: 'Hide Scala vestibuli' })).toBeInViewport()
    await reachable()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  })
}

test('works the sheet from the keyboard', async ({ page }) => {
  await openExplorer(page)
  const structures = sheetButton(page, 'Structures')
  await structures.focus()
  await page.keyboard.press('Enter')
  await expect(structures).toHaveAttribute('aria-expanded', 'true')
  await expect(structures).toBeFocused()

  // The other button of the bar, then the Implant choice and the list.
  await page.keyboard.press('Tab')
  await expect(sheetButton(page, 'About')).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'None', exact: true })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Lateral wall array' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Perimodiolar array' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Fluid spaces' })).toBeFocused()

  await page.keyboard.press('Escape')
  await expect(structures).toHaveAttribute('aria-expanded', 'false')
  await expect(structures).toBeFocused()
})

test('centres the model in the part the sheet leaves free', async ({ page }) => {
  await openExplorer(page)
  const label = page.getByRole('button', { name: 'Select Modiolus' })
  const y = async () => (await label.boundingBox())!.y
  const closed = await y()
  await sheetButton(page, 'About').click()
  await expect.poll(y).toBeLessThan(closed - 50)
  await sheetButton(page, 'About').click()
  await expect.poll(async () => Math.abs((await y()) - closed)).toBeLessThan(1)
})

test('keeps the framing when the window crosses into the other layout and back', async ({
  page,
}) => {
  const label = page.getByRole('button', { name: 'Select Modiolus' })
  const other = page.getByRole('button', { name: 'Select Round window' })
  /** How far apart two labels are: the scale of the picture, wherever the controls push it. */
  const apart = async () => {
    const [a, b] = [(await label.boundingBox())!, (await other.boundingBox())!]
    return Math.hypot(a.x - b.x, a.y - b.y)
  }
  await openExplorer(page)
  await expect(other).toBeVisible()
  const narrow = await apart()

  await page.setViewportSize({ width: 1440, height: 900 })
  await page.reload()
  await expect(other).toBeVisible()
  const wide = await apart()
  expect(Math.abs(wide - narrow)).toBeGreaterThan(20)

  await page.setViewportSize({ width: 390, height: 844 })
  await expect.poll(async () => Math.abs((await apart()) - narrow)).toBeLessThan(2)
  await page.setViewportSize({ width: 1440, height: 900 })
  await expect.poll(async () => Math.abs((await apart()) - wide)).toBeLessThan(2)
})

test('shows the loading text and the error between the controls, sheet closed or open', async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 640 })
  let fail = () => {}
  const held = new Promise<void>((resolve) => {
    fail = resolve
  })
  await page.route(SCENE_CHUNK, async (route) => {
    await held
    await route.abort()
  })
  await page.goto('/')
  const structures = sheetButton(page, 'Structures')
  // Above the view bar, below the toolbar: neither the sheet nor the controls cover it.
  const between = async (message: ReturnType<Page['getByRole']>) => {
    const views = page.getByRole('navigation', { name: 'Camera views' })
    const toolbarBottom = async () => {
      const box = (await page.getByRole('switch', { name: 'Labels' }).boundingBox())!
      return box.y + box.height
    }
    await expect
      .poll(async () => {
        const box = (await message.boundingBox())!
        return (
          box.y >= (await toolbarBottom()) && box.y + box.height <= (await views.boundingBox())!.y
        )
      })
      .toBe(true)
  }
  const loading = page.getByRole('status').filter({ hasText: 'Loading the 3D model' })
  await between(loading)
  await structures.click()
  await between(loading)

  fail()
  const error = page.getByRole('alert')
  await expect(error).toContainText('could not be shown')
  await between(error)
  await page.getByRole('button', { name: 'Reload the page' }).click({ trial: true })
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await structures.click()
  await between(error)
})

test('passes the accessibility audit with each panel open', async ({ page }) => {
  await openExplorer(page)
  for (const name of ['Structures', 'About']) {
    await sheetButton(page, name).click()
    await expect(sheetButton(page, name)).toHaveAttribute('aria-expanded', 'true')
    await expectNoViolations(page)
  }
})

test.describe('with reduced motion', () => {
  test.use({ reducedMotion: 'reduce' })

  test('the sheet opens at once', async ({ page }) => {
    await openExplorer(page)
    await sheetButton(page, 'Structures').click()
    const running = await page.evaluate(
      () => document.getAnimations().filter((a) => a.playState === 'running').length,
    )
    expect(running).toBe(0)
  })
})
