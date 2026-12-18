import { expect, test } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.goto('/')
  await expect(page.locator('canvas')).toBeVisible()
  // Labels are rendered once the model has loaded.
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  expect(errors).toEqual([])
})

test('renders the cochlea model into the WebGL canvas', async ({ page }) => {
  const canvas = page.locator('canvas')
  await page.getByRole('switch', { name: 'Labels' }).click()
  await page.waitForTimeout(500)
  const withModel = await canvas.screenshot()
  const hide = page.getByRole('button', { name: /^Hide / })
  while ((await hide.count()) > 0) await hide.first().click()
  await page.waitForTimeout(500)
  const empty = await canvas.screenshot()
  // Decode both screenshots in the page and measure how many pixels differ.
  const changed = await page.evaluate(
    async ([a, b]) => {
      const load = async (src: string) => {
        const img = new Image()
        img.src = `data:image/png;base64,${src}`
        await img.decode()
        const c = document.createElement('canvas')
        c.width = 200
        c.height = 150
        const ctx = c.getContext('2d')!
        ctx.drawImage(img, 0, 0, c.width, c.height)
        return ctx.getImageData(0, 0, c.width, c.height).data
      }
      const [pa, pb] = await Promise.all([load(a!), load(b!)])
      let diff = 0
      for (let i = 0; i < pa.length; i += 4) {
        const d =
          Math.abs(pa[i]! - pb[i]!) +
          Math.abs(pa[i + 1]! - pb[i + 1]!) +
          Math.abs(pa[i + 2]! - pb[i + 2]!)
        if (d > 30) diff++
      }
      return diff / (pa.length / 4)
    },
    [withModel.toString('base64'), empty.toString('base64')],
  )
  expect(changed).toBeGreaterThan(0.05)
})

test('selects a structure from its label and shows contextual information', async ({ page }) => {
  await page.getByRole('button', { name: 'Select Basilar membrane' }).click()
  const details = page.getByRole('complementary', { name: 'Basilar membrane details' })
  await expect(details).toBeVisible()
  await expect(details.getByText('Research-informed')).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(details).toBeHidden()
})

test('hides a structure and removes its label', async ({ page }) => {
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeHidden()
  await page.getByRole('button', { name: 'Show all' }).click()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeVisible()
})

test('switches camera views and toggles overlays', async ({ page }) => {
  const views = page.getByRole('navigation', { name: 'Camera views' })
  for (const view of ['Apical', 'Basal', 'Profile', 'Round window', 'Overview']) {
    await views.getByRole('button', { name: view }).click()
    await expect(views.getByRole('button', { name: view })).toHaveAttribute('aria-pressed', 'true')
  }
  await page.getByRole('switch', { name: 'Labels' }).click()
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeHidden()
  await page.getByRole('switch', { name: 'Tonotopy' }).click()
  await expect(page.getByLabel('Tonotopy legend')).toContainText('kHz')
})
