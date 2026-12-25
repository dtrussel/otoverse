import { expect, test, type Page } from '@playwright/test'
import { expectNoViolations } from './axe'

test.use({ reducedMotion: 'reduce' })

const label = (page: Page, name: string) => page.getByRole('button', { name: `Select ${name}` })

/** Where a label's dot is, from the middle of the window: mirrored, x changes its sign. */
async function place(page: Page, name: string) {
  const box = (await label(page, name).boundingBox())!
  return [Math.round(box.x + 5 - page.viewportSize()!.width / 2), Math.round(box.y)] as const
}

for (const section of [false, true]) {
  test(`switches to the left ear, the mirror image${section ? ', in section' : ''}, and links to it`, async ({
    page,
    context,
  }) => {
    const url = section ? '/#v=1&view=apical&sec=1' : '/#v=1&view=apical'
    // Stays open on the right ear, to be compared with: a slow renderer can hold a frame for
    // seconds, so a single reading may not be the final one.
    const reference = await context.newPage()
    await reference.goto(url)
    await expect(label(reference, 'Modiolus')).toBeVisible()
    await page.goto(url)
    await expect(label(page, 'Modiolus')).toBeVisible()
    const names = ['Round window', 'Basilar membrane', 'Stria vascularis']

    await page.getByRole('button', { name: 'Left ear' }).click()
    await expect(page).toHaveURL(/side=left/)
    const mirrored = async (p: Page) => {
      let worst = 0
      for (const n of names) {
        const [rx, ry] = await place(reference, n)
        const [x, y] = await place(p, n)
        worst = Math.max(worst, Math.abs(x + rx), Math.abs(y - ry))
      }
      return worst
    }
    await expect.poll(() => mirrored(page)).toBeLessThanOrEqual(2)
    await expectNoViolations(page)

    // The link opens the same ear, and going back to the right one drops the key.
    const other = await context.newPage()
    await other.goto(page.url())
    await expect(label(other, 'Modiolus')).toBeVisible()
    await expect.poll(() => mirrored(other)).toBeLessThanOrEqual(2)
    await other.close()
    await page.getByRole('button', { name: 'Right ear' }).click()
    await expect(page).not.toHaveURL(/side=/)
    await expect(async () => {
      expect(await place(page, 'Round window')).toEqual(await place(reference, 'Round window'))
    }).toPass({ timeout: 30_000 })
  })
}

test('selects a mirrored structure by clicking it', async ({ page }) => {
  await page.goto('/#v=1&view=round-window&side=left&labels=0')
  await expect(page.locator('canvas')).toBeVisible()
  await expect(page.getByText('Loading the 3D model')).toHaveCount(0)
  const { width, height } = page.viewportSize()!
  // The view looks straight at the window, in the middle of the picture.
  await expect(async () => {
    await page.mouse.click(width / 2, height / 2)
    await expect(page).toHaveURL(/sel=round-window/, { timeout: 1000 })
  }).toPass()
})
