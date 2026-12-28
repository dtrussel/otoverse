import { expect, test, type Page } from '@playwright/test'
import { expectNoViolations } from './axe'
import { clickLabel, closeSheet, isNarrow, openStructures } from './narrow'
import { clickBesideLabel, settledBox } from './scene'

const ARRAY_FILE = /\/models\/lateral-wall-array\.glb$/

const label = (page: Page, name = 'Lateral-wall array') =>
  page.getByRole('button', { name: `Select ${name}` })
const details = (page: Page, name = 'Lateral-wall array') =>
  page.getByRole('complementary', { name: `${name} details` })
const choice = (page: Page, name: string) =>
  page.getByRole('group', { name: 'Implant' }).getByRole('button', { name })

const contact = (page: Page, n: number) =>
  page
    .getByRole('table', { name: 'Contacts' })
    .getByRole('button', { name: `Contact ${n}`, exact: true })
/** The values beside a contact in the scene; its line ends at the contact itself. */
const tag = (page: Page, n: number) => page.getByTestId(`contact-tag-${n}`)

/** Selects a contact in the table, then clears the selection; where the contact is on screen. */
async function placeOfContact(page: Page, n: number) {
  await contact(page, n).click()
  await closeSheet(page)
  const { x, y, width, height } = await settledBox(page, tag(page, n))
  await page.keyboard.press('Escape')
  await expect(tag(page, n)).toHaveCount(0)
  return { x: x + width / 2, y: y + height }
}

/** How many pixels round a contact with a tag have the amber of the contact singled out. */
async function amberPixels(page: Page, n: number) {
  const { x, y, width, height } = await settledBox(page, tag(page, n))
  const [left, top] = [x + width / 2 - 20, y + height - 20]
  const shot = await page.screenshot({ clip: { x: left, y: top, width: 40, height: 40 } })
  return page.evaluate(async (png) => {
    const image = new Image()
    image.src = `data:image/png;base64,${png}`
    await image.decode()
    const canvas = new OffscreenCanvas(image.width, image.height)
    const context = canvas.getContext('2d')!
    context.drawImage(image, 0, 0)
    const { data } = context.getImageData(0, 0, image.width, image.height)
    let amber = 0
    // Tissue and bone are paler: their red lies closer to their blue.
    for (let i = 0; i < data.length; i += 4) if (data[i]! - data[i + 2]! > 90) amber++
    return amber
  }, shot.toString('base64'))
}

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
  await contact(page, 5).focus()
  await expect(tag(page, 5)).toContainText('274° · 1.38 kHz')
  await contact(page, 22).press('Enter')
  await expect(tag(page, 22)).toContainText('20°')
  await expect(page).toHaveURL(/&contact=22$/)

  await choose(page, 'Lateral wall array')
  await expect(label(page)).toBeVisible()
  await expect(label(page, name)).toBeHidden()
  // Contact 22 is not one of this array's.
  await expect(page).toHaveURL(/array=lateral-wall-array$/)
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

test('selects a contact in the table and shows its values beside it in the model', async ({
  page,
}) => {
  await openExplorer(page, '/#v=1&sel=lateral-wall-array&array=lateral-wall-array')
  await expect(label(page)).toBeVisible()
  // Pointing at it, here with the keyboard, is enough to see it.
  await contact(page, 5).focus()
  await expect(tag(page, 5)).toContainText('308° · 1.11 kHz')
  await page.keyboard.press('Enter')
  await expect(contact(page, 5)).toHaveAttribute('aria-pressed', 'true')
  await expect(page).toHaveURL(/&contact=5$/)
  await contact(page, 6).focus()
  await expect(tag(page, 5)).toBeVisible()
  await expect(tag(page, 6)).toContainText('Contact 6')
  await expectNoViolations(page)

  await contact(page, 6).press('Enter')
  await expect(contact(page, 5)).toHaveAttribute('aria-pressed', 'false')
  await choose(page, 'None')
  await expect(page).not.toHaveURL(/contact/)
  await expect(tag(page, 6)).toHaveCount(0)
})

for (const side of ['right', 'left'] as const) {
  test(`selects a contact in the model of the ${side} ear and shows it in the table`, async ({
    page,
  }) => {
    test.slow()
    const ear = side === 'left' ? '&side=left' : ''
    // Labels would lie over the contacts on a phone.
    await openExplorer(
      page,
      `/#v=1&sel=lateral-wall-array&op=scala-vestibuli:0.2,scala-media:0.2,scala-tympani:0.15,spiral-ligament:0.15${ear}&array=lateral-wall-array`,
    )
    await expect(label(page)).toBeVisible()
    await page.getByRole('switch', { name: 'Labels' }).click()
    const { x, y } = await placeOfContact(page, 5)
    await page.mouse.click(x, y)
    await expect(contact(page, 5)).toHaveAttribute('aria-pressed', 'true')
    await expect(tag(page, 5)).toBeVisible()
    await expect(page).toHaveURL(/&contact=5$/)
    await expectNoViolations(page)
  })
}

test('keeps a contact the section cut away in the table, but does not pick it in the model', async ({
  page,
}) => {
  test.slow()
  await openExplorer(
    page,
    '/#v=1&view=section&sel=lateral-wall-array&op=scala-tympani:0.15,spiral-ligament:0.15&sec=1&array=lateral-wall-array',
  )
  await expect(label(page)).toBeVisible()
  await page.getByRole('switch', { name: 'Labels' }).click()
  await contact(page, 9).click()
  await expect(tag(page, 9)).toContainText('Cut away by the section')
  await expect(page.getByRole('switch', { name: 'Section' })).toBeChecked()
  await contact(page, 9).click()
  const { x, y } = await placeOfContact(page, 9)
  await page.mouse.click(x, y)
  // What the user sees there is a structure behind it, not the array.
  await expect(page).not.toHaveURL(/sel=lateral-wall-array/)
  await expect(tag(page, 9)).toHaveCount(0)
  await expect(page).not.toHaveURL(/contact/)
})

test('restores a contact from a link, in view in the table and the model', async ({ page }) => {
  await openExplorer(page, '/#v=1&sel=lateral-wall-array&array=lateral-wall-array&contact=11')
  await expect(contact(page, 11)).toHaveAttribute('aria-pressed', 'true')
  await expect(contact(page, 11)).toBeInViewport()
  await expect(tag(page, 11)).toBeVisible()
  // The model stays between the controls: scrolling the table moved nothing else.
  const nerve = await settledBox(page, label(page, 'Cochlear nerve'))
  const header = (await page.getByRole('switch', { name: 'Section' }).boundingBox())!
  expect(nerve.y).toBeGreaterThan(header.y + header.height)
})

test('ignores a contact the array does not have', async ({ page }) => {
  await openExplorer(page, '/#v=1&sel=lateral-wall-array&array=lateral-wall-array&contact=13')
  await expect(details(page)).toBeVisible()
  await expect(page).toHaveURL(/array=lateral-wall-array$/)
})

for (const side of ['right', 'left'] as const) {
  test(`shows a selected contact through the bone in front of it on the ${side} ear, unless cut away`, async ({
    page,
  }) => {
    test.slow()
    const ear = side === 'left' ? '&side=left' : ''
    const link = (section: string) =>
      `/#v=1&sel=lateral-wall-array&labels=0${section}${ear}&array=lateral-wall-array&contact=9`
    await page.goto(link(''))
    await expect(tag(page, 9)).toBeVisible()
    await closeSheet(page)
    // Behind the modiolus from here.
    await expect.poll(() => amberPixels(page, 9)).toBeGreaterThan(20)

    await page.goto(link('&sec=1'))
    await expect(tag(page, 9)).toContainText('Cut away by the section')
    await expect.poll(() => amberPixels(page, 9)).toBe(0)
  })
}
