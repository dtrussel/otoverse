import { expect, test, type Page } from '@playwright/test'
// Brings in the typed declaration of the switch, `Window.__otoverseForceEffects`.
import type {} from '../src/scene/effectsPolicy'

/**
 * The E2E browsers render in software (SwiftShader), where the post-processing effects are off
 * by design. A test-only window flag forces them on, so that `Effects.tsx` still runs here.
 */
test('renders the post-processing effects when a test forces them on', async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.addInitScript(() => {
    window.__otoverseForceEffects = true
  })
  await page.goto('/')
  const canvas = page.locator('canvas')
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  // Effects marks the canvas once the composer is mounted.
  await expect(canvas).toHaveAttribute('data-effects', 'on')
  await page.getByRole('switch', { name: 'Labels' }).click()

  // The canvas shows more than the background: a share of its pixels differ from a corner's.
  const shot = await canvas.screenshot()
  const drawn = await page.evaluate(async (src) => {
    const img = new Image()
    img.src = `data:image/png;base64,${src}`
    await img.decode()
    const c = document.createElement('canvas')
    c.width = 200
    c.height = 150
    const ctx = c.getContext('2d')!
    ctx.drawImage(img, 0, 0, c.width, c.height)
    const px = ctx.getImageData(0, 0, c.width, c.height).data
    let differ = 0
    for (let i = 0; i < px.length; i += 4) {
      const d =
        Math.abs(px[i]! - px[0]!) + Math.abs(px[i + 1]! - px[1]!) + Math.abs(px[i + 2]! - px[2]!)
      if (d > 60) differ++
    }
    return differ / (px.length / 4)
  }, shot.toString('base64'))
  expect(drawn).toBeGreaterThan(0.05)
  expect(errors).toEqual([])
})

/** The cochlear nerve from the side, below the rest of the model, with no labels over it. */
const NERVE = '/#v=1&view=profile&labels=0'

/** The part of the page around the nerve: below the turns, between the panels. */
function nerveArea(page: Page) {
  const { width, height } = page.viewportSize()!
  return { x: width / 2 - 80, y: height * 0.71, width: 160, height: height * 0.11 }
}

const shootNerve = async (page: Page) =>
  (await page.screenshot({ clip: nerveArea(page), scale: 'css' })).toString('base64')

/** Waits for the nerve's key colour to show where only the background was `before`. */
const expectOutline = (page: Page, before: string) =>
  expect
    .poll(async () => countWarmPixels(page, await shootNerve(page), 40, before))
    .toBeGreaterThan(100)

/** Shoots the nerve once the effects are on and the picture has stopped changing. */
async function settledNerve(page: Page): Promise<string> {
  await expect(page.locator('canvas')).toHaveAttribute('data-effects', 'on')
  let last = ''
  await expect
    .poll(async () => {
      const shot = await shootNerve(page)
      const settled = shot === last && (await countWarmPixels(page, shot, 0)) > 500
      last = shot
      await page.waitForTimeout(500)
      return settled
    })
    .toBe(true)
  return last
}

/**
 * How many pixels are warmer than `least`. With `before`, only those that showed the background
 * there: the nerve's own pixels, which selecting also brightens, do not count.
 */
const countWarmPixels = (page: Page, shot: string, least: number, before?: string) =>
  page.evaluate(
    async ({ shot, least, before }) => {
      /** Red minus blue: positive on the yellow nerve, negative on the bluish background. */
      const warmth = async (base64: string) => {
        const img = new Image()
        img.src = `data:image/png;base64,${base64}`
        await img.decode()
        const c = document.createElement('canvas')
        c.width = img.width
        c.height = img.height
        const ctx = c.getContext('2d')!
        ctx.drawImage(img, 0, 0)
        const px = ctx.getImageData(0, 0, c.width, c.height).data
        return Array.from({ length: px.length / 4 }, (_, i) => px[i * 4]! - px[i * 4 + 2]!)
      }
      const now = await warmth(shot)
      const then = before === undefined ? null : await warmth(before)
      return now.filter((w, i) => w > least && (then === null || then[i]! < 0)).length
    },
    { shot, least, before },
  )

test.describe('the outline of the selected structure', () => {
  test.beforeEach(async ({ page, isMobile }) => {
    test.skip(isMobile, 'the panels cover the nerve on a phone')
    await page.addInitScript(() => {
      window.__otoverseForceEffects = true
    })
  })

  // The nerve is seen through the plane of the ground shadow, which once hid its outline.
  test('shows in its key colour against the background', async ({ page }) => {
    await page.goto(NERVE)
    const before = await settledNerve(page)
    await page.getByRole('button', { name: 'Cochlear nerve', exact: true }).click()
    await expectOutline(page, before)
  })

  test('shows for a linked selection when the model loads after the effects', async ({ page }) => {
    await page.goto(NERVE)
    const before = await settledNerve(page)

    let release = () => {}
    const released = new Promise<void>((resolve) => (release = resolve))
    await page.route('**/*.glb*', async (route) => {
      await released
      await route.continue()
    })
    await page.goto('about:blank')
    const effectsCode = page.waitForResponse(/\/Effects[^/]*\.js/)
    await page.goto(`${NERVE}&sel=cochlear-nerve`)
    await (await effectsCode).finished()
    // Time for the effects to mount, if they do not wait for the model.
    await page.waitForTimeout(2000)
    release()
    await expectOutline(page, before)
  })

  test('moves to the other ear with the selection', async ({ page }) => {
    await page.goto(`${NERVE}&side=left`)
    const before = await settledNerve(page)
    await page.goto('about:blank')
    await page.goto(`${NERVE}&sel=cochlear-nerve`)
    const right = await settledNerve(page)
    await page.getByRole('button', { name: 'Left ear' }).click()
    // The outline of the right ear must not pass for the left one's.
    await expect.poll(() => shootNerve(page)).not.toBe(right)
    await settledNerve(page)
    await expectOutline(page, before)
  })
})
