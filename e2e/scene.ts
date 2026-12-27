import { expect, type Locator, type Page } from '@playwright/test'
import { isNarrow } from './narrow'

/** The scene's own chunk (three.js and src/scene), split from the initial bundle. */
export const SCENE_CHUNK = /\/assets\/Viewer-[^/]+\.js$/

/**
 * Waits until something placed in the scene (a label) has stopped moving with the camera, and says
 * where it is. A slow renderer can hold animation frames back for seconds; a label that did not
 * move because no frame ran has not stopped, so a few frames must have run between the two looks.
 */
export async function settledBox(page: Page, label: Locator) {
  const frames = (n: number) =>
    page.evaluate(
      (n) =>
        new Promise<void>((done) => {
          const step = (left: number) =>
            left === 0 ? done() : requestAnimationFrame(() => step(left - 1))
          step(n)
        }),
      n,
    )
  await expect
    .poll(async () => {
      const a = await label.boundingBox()
      await page.waitForTimeout(250)
      await frames(3)
      const b = await label.boundingBox()
      return Math.abs(a!.x - b!.x) + Math.abs(a!.y - b!.y)
    })
    .toBeLessThan(0.5)
  return (await label.boundingBox())!
}

/** Clicks the scene just left of a structure's label, on the structure itself. */
export async function clickBesideLabel(page: Page, name: string) {
  const label = page.getByRole('button', { name: `Select ${name}` })
  const box = await settledBox(page, label)
  if (!isNarrow(page)) {
    await page.mouse.click(box.x - 4, box.y + box.height / 2)
    return
  }
  // On a phone the labels cover one another's surroundings: click the point the label marks (the
  // middle of its 10 px dot) with the labels out of the way.
  const labels = page.getByRole('switch', { name: 'Labels' })
  await labels.click()
  await expect(label).toBeHidden()
  await page.mouse.click(box.x + 5, box.y + box.height / 2)
  await labels.click()
}
