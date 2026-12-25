import { expect, test, type Page } from '@playwright/test'
import { expectNoViolations } from './axe'
import { openStructures } from './narrow'
import { SCENE_CHUNK } from './scene'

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
  await expectNoViolations(page)

  // The panels already work, and the scene takes over what was chosen meanwhile.
  await openStructures(page)
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await expect(page.getByRole('button', { name: 'Show Scala vestibuli' })).toBeVisible()

  release()
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeHidden()
  await expect(loading).toHaveCount(0)
})

test('shows the view chosen last while the scene was loading, not a focus asked for before', async ({
  page,
  context,
}) => {
  const label = (p: Page) => p.getByRole('button', { name: 'Select Modiolus' })
  const place = async (p: Page) => {
    const box = await label(p).boundingBox()
    return box && [Math.round(box.x), Math.round(box.y)]
  }
  // The labels can show before the camera's first frame, where every page starts alike.
  const drawn = (p: Page) =>
    p.evaluate(async () => {
      for (let i = 0; i < 5; i++) await new Promise(requestAnimationFrame)
    })
  // A link opens the view at once, without a flight: this is where the camera has to end up. It
  // stays open, at rest, to be compared with: a slow renderer can hold a frame for seconds, so
  // no single reading tells that a camera has arrived.
  const linked = await context.newPage()
  await linked.goto('/#v=1&sel=round-window&view=apical')
  await expect(label(linked)).toBeVisible()
  await drawn(linked)

  let release = () => {}
  const held = new Promise<void>((resolve) => {
    release = resolve
  })
  await page.route(SCENE_CHUNK, async (route) => {
    await held
    await route.continue()
  })
  await page.goto('/#v=1&sel=round-window')
  await page.getByRole('button', { name: 'Focus', exact: true }).click()
  const views = page.getByRole('navigation', { name: 'Camera views' })
  await views.getByRole('button', { name: 'Apical' }).click()
  release()
  await expect(label(page)).toBeVisible()
  await drawn(page)
  await expect(async () => {
    expect(await place(page)).toEqual(await place(linked))
  }).toPass({ timeout: 30_000 })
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
    await expectNoViolations(page)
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
