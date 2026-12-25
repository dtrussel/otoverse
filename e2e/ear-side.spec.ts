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
    await page.goto(section ? '/#v=1&view=apical&sec=1' : '/#v=1&view=apical')
    await expect(label(page, 'Modiolus')).toBeVisible()
    const names = ['Round window', 'Basilar membrane', 'Stria vascularis']
    const right: (readonly [number, number])[] = []
    for (const n of names) right.push(await place(page, n))

    await page.getByRole('button', { name: 'Left ear' }).click()
    await expect(page).toHaveURL(/side=left/)
    const mirrored = async (p: Page) => {
      let worst = 0
      for (const [i, n] of names.entries()) {
        const [x, y] = await place(p, n)
        worst = Math.max(worst, Math.abs(x + right[i]![0]), Math.abs(y - right[i]![1]))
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
    await expect.poll(async () => (await place(page, 'Round window'))[0]).toBe(right[0]![0])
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
