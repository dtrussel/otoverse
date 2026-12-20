import { expect, test } from '@playwright/test'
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
