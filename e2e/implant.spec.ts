import { expect, test, type Page } from '@playwright/test'
import { expectNoViolations } from './axe'
import { clickLabel, closeSheet, isNarrow, openStructures } from './narrow'
import { clickBesideLabel } from './scene'

const ARRAY_FILE = /\/models\/lateral-wall-array\.glb$/

const label = (page: Page, name = 'Lateral-wall array') =>
  page.getByRole('button', { name: `Select ${name}` })
const details = (page: Page, name = 'Lateral-wall array') =>
  page.getByRole('complementary', { name: `${name} details` })
const choice = (page: Page, name: string) =>
  page.getByRole('group', { name: 'Implant' }).getByRole('button', { name })

async function openExplorer(page: Page, path = '/') {
  await page.goto(path)
  await expect(label(page, 'Modiolus')).toBeVisible()
}

/** Chooses in the panel, and uncovers the scene again. */
async function choose(page: Page, name: string) {
  await openStructures(page)
  await choice(page, name).click()
  await expect(choice(page, name)).toHaveAttribute('aria-pressed', 'true')
  await closeSheet(page)
}

test('shows an array on request, without moving the camera, and removes it', async ({ page }) => {
  const fetched: string[] = []
  page.on('request', (r) => {
    if (r.url().includes('/models/')) fetched.push(new URL(r.url()).pathname)
  })
  await openExplorer(page)
  const place = async () => {
    const box = (await label(page, 'Modiolus').boundingBox())!
    return [Math.round(box.x), Math.round(box.y)]
  }
  const before = await place()
  await openStructures(page)
  await expect(choice(page, 'None')).toHaveAttribute('aria-pressed', 'true')
  await expect(page.getByRole('group', { name: 'Implant' }).getByRole('button')).toHaveCount(3)
  await expectNoViolations(page)
  expect(fetched).toEqual(['/models/cochlea.glb'])

  await choose(page, 'Lateral wall array')
  await expect(label(page)).toBeVisible()
  expect(fetched).toEqual(['/models/cochlea.glb', '/models/lateral-wall-array.glb'])
  await expect.poll(place).toEqual(before)
  await expect(page).toHaveURL(/sel=lateral-wall-array/)
  await expect(page).toHaveURL(/array=lateral-wall-array/)
  if (isNarrow(page)) await page.getByRole('button', { name: /^Details: / }).click()
  await expect(details(page).getByText('Illustrative', { exact: true })).toBeVisible()
  await expectNoViolations(page)

  await choose(page, 'None')
  await expect(label(page)).toBeHidden()
  await expect(details(page)).toBeHidden()
  await expect(page).not.toHaveURL(/array/)
})

test('switches between the two arrays, showing one at a time', async ({ page }) => {
  const name = 'Perimodiolar array'
  await openExplorer(page)
  await choose(page, 'Lateral wall array')
  await expect(label(page)).toBeVisible()

  await choose(page, name)
  await expect(label(page, name)).toBeVisible()
  await expect(label(page)).toBeHidden()
  await expect(page).toHaveURL(/sel=perimodiolar-array.*&array=perimodiolar-array/)
  if (isNarrow(page)) await page.getByRole('button', { name: /^Details: / }).click()
  await expect(details(page, name)).toBeVisible()
  await expect(details(page)).toBeHidden()
  await expectNoViolations(page)
  await closeSheet(page)
  await clickLabel(page, 'Cochlear nerve')
  await closeSheet(page)
  await clickBesideLabel(page, name)
  await expect(details(page, name)).toBeVisible()

  await choose(page, 'Lateral wall array')
  await expect(label(page)).toBeVisible()
  await expect(label(page, name)).toBeHidden()
  await expect(page).toHaveURL(/array=lateral-wall-array/)
})

test('keeps the array while a structure is selected; clicking it brings its details back', async ({
  page,
}) => {
  await openExplorer(page)
  await choose(page, 'Lateral wall array')
  await expect(label(page)).toBeVisible()
  await clickLabel(page, 'Cochlear nerve')
  await expect(details(page, 'Cochlear nerve')).toBeVisible()
  await expect(label(page)).toBeVisible()
  await closeSheet(page)
  await clickBesideLabel(page, 'Lateral-wall array')
  await expect(details(page)).toBeVisible()
})

test('stays in reach beside an isolated structure', async ({ page }) => {
  await openExplorer(page, '/#v=1&sel=scala-tympani&array=lateral-wall-array')
  await expect(label(page)).toBeVisible()
  await details(page, 'Scala tympani').getByRole('button', { name: 'Isolate' }).click()
  await expect(label(page, 'Modiolus')).toBeHidden()
  await closeSheet(page)
  // The hidden structures in front of the array must not catch the click.
  await clickBesideLabel(page, 'Lateral-wall array')
  await expect(details(page)).toBeVisible()
})

for (const side of ['right', 'left'] as const) {
  test(`restores the array from a link, in section on the ${side} ear, and picks its cut face`, async ({
    page,
  }) => {
    test.slow()
    const errors: string[] = []
    page.on('pageerror', (e) => errors.push(e.message))
    const ear = side === 'left' ? '&side=left' : ''
    const link = `/#v=1&view=section&op=scala-tympani:0.15&sec=1${ear}&array=lateral-wall-array`
    await openExplorer(page, link)
    await expect(label(page)).toBeVisible()
    expect(new URL(page.url()).hash).toBe(link.slice(1))
    await expectNoViolations(page)
    await clickBesideLabel(page, 'Lateral-wall array')
    await expect(details(page)).toBeVisible()
    await expect(page.getByRole('switch', { name: 'Section' })).toHaveAttribute(
      'aria-checked',
      'true',
    )
    expect(errors).toEqual([])
  })
}

test('takes the array along to the other ear', async ({ page, context }) => {
  const link = '/#v=1&array=lateral-wall-array'
  await openExplorer(page, link)
  const x = async (p: Page) => {
    const box = (await label(p).boundingBox())!
    return Math.round(box.x + 5 - p.viewportSize()!.width / 2)
  }
  const reference = await context.newPage()
  await openExplorer(reference, link)
  await expect(label(reference)).toBeVisible()
  await page.getByRole('button', { name: 'Left ear' }).click()
  await expect(label(page)).toBeVisible()
  await expect
    .poll(async () => Math.abs((await x(page)) + (await x(reference))))
    .toBeLessThanOrEqual(2)
  expect(Math.abs(await x(page))).toBeGreaterThan(5)
})

test('ignores an array it does not know', async ({ page }) => {
  await openExplorer(page, '/#v=1&sel=modiolus&array=nothing')
  await expect(details(page, 'Modiolus')).toBeVisible()
  await expect(page).not.toHaveURL(/array/)
})

test('reports an array that fails to load, keeps the cochlea working and tries again', async ({
  page,
}) => {
  await page.route(ARRAY_FILE, (route) => route.abort())
  await openExplorer(page, '/#v=1&sel=lateral-wall-array&array=lateral-wall-array')
  // On a phone the sheet turns to the list, which says so.
  const alert = page.getByRole('alert')
  await expect(alert).toContainText('The array could not be loaded')
  await expectNoViolations(page)
  await expect(label(page)).toBeHidden()
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await expect(label(page, 'Scala vestibuli')).toBeHidden()

  await page.unroute(ARRAY_FILE)
  await page.getByRole('button', { name: 'Try again' }).click()
  await expect(alert).toHaveCount(0)
  await expect(label(page)).toBeVisible()
  await expect(choice(page, 'Lateral wall array')).toBeFocused()
})
