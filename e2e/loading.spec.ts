import AxeBuilder from '@axe-core/playwright'
import { expect, test, type Page } from '@playwright/test'
import { openStructures } from './narrow'

/** The scene's own chunk (three.js and src/scene), split from the initial bundle. */
const SCENE_CHUNK = /\/assets\/Viewer-[^/]+\.js$/

async function expectAccessible(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze()
  expect(violations.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(' '))}`)).toEqual([])
}

test('shows the panels first, and says the model is loading until it shows', async ({ page }) => {
  let release = () => {}
  const held = new Promise<void>((resolve) => {
    release = resolve
  })
  await page.route(SCENE_CHUNK, async (route) => {
    await held
    await route.continue()
  })
  await page.goto('/')
  const loading = page.getByRole('status').filter({ hasText: 'Loading the 3D model' })
  await expect(loading).toBeVisible()
  await expect(page.locator('canvas')).toHaveCount(0)
  await expectAccessible(page)

  // The panels already work, and the scene takes over what was chosen meanwhile.
  await openStructures(page)
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await expect(page.getByRole('button', { name: 'Show Scala vestibuli' })).toBeVisible()

  release()
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeHidden()
  await expect(loading).toHaveCount(0)
})

for (const [what, url] of [
  ['code', SCENE_CHUNK],
  ['model', /\/models\/cochlea\.glb$/],
] as const) {
  test(`keeps the panels and offers a reload when the scene's ${what} fails to load`, async ({
    page,
  }) => {
    await page.route(url, (route) => route.abort())
    await page.goto('/')
    await expect(page.getByRole('alert')).toContainText('The 3D model could not be shown')
    await expectAccessible(page)
    await openStructures(page)
    await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()

    // The connection is back: reloading brings the scene, with the choice made meanwhile.
    await page.unroute(url)
    await page.getByRole('button', { name: 'Reload the page' }).click()
    await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
    await openStructures(page)
    await expect(page.getByRole('button', { name: 'Show Scala vestibuli' })).toBeVisible()
    await expect(page.getByRole('alert')).toHaveCount(0)
  })
}
