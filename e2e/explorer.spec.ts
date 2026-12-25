import { expect, test, type Page } from '@playwright/test'
import { clickLabel, closeSheet, isNarrow, openStructures } from './narrow'

/**
 * Clicks the scene just left of a structure's label, on the structure itself. Labels follow
 * the camera, so it first waits until the label has stopped moving. A slow renderer can hold
 * animation frames back for seconds; a label that did not move because no frame ran has not
 * stopped, so a few frames must have run between the two looks.
 */
async function clickBesideLabel(page: Page, name: string) {
  const label = page.getByRole('button', { name: `Select ${name}` })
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
  const box = await label.boundingBox()
  if (!isNarrow(page)) {
    await page.mouse.click(box!.x - 4, box!.y + box!.height / 2)
    return
  }
  // On a phone the labels cover one another's surroundings: click the point the label marks (the
  // middle of its 10 px dot) with the labels out of the way.
  const labels = page.getByRole('switch', { name: 'Labels' })
  await labels.click()
  await expect(label).toBeHidden()
  await page.mouse.click(box!.x + 5, box!.y + box!.height / 2)
  await labels.click()
}

test.beforeEach(async ({ page }) => {
  const errors: string[] = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.goto('/')
  await expect(page.locator('canvas')).toBeVisible()
  // Labels are rendered once the model has loaded.
  await expect(page.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  // Every structure is labelled, the first one too (it once mounted blank on fast loads), except
  // the organ of Corti and the tectorial membrane, labelled only in the Section close-up.
  await expect(page.getByRole('button', { name: /^Select / })).toHaveCount(14)
  await expect(page.getByRole('button', { name: 'Select Organ of Corti' })).toBeHidden()
  expect(errors).toEqual([])
})

test('renders the cochlea model into the WebGL canvas', async ({ page }) => {
  const canvas = page.locator('canvas')
  await page.getByRole('switch', { name: 'Labels' }).click()
  await page.waitForTimeout(500)
  const withModel = await canvas.screenshot()
  await openStructures(page)
  const hide = page.getByRole('button', { name: /^Hide / })
  while ((await hide.count()) > 0) await hide.first().click()
  await closeSheet(page)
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
  await clickLabel(page, 'Basilar membrane')
  const details = page.getByRole('complementary', { name: 'Basilar membrane details' })
  await expect(details).toBeVisible()
  await expect(details.getByText('Research-informed')).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(details).toBeHidden()
})

test('hides a structure and removes its label', async ({ page }) => {
  await openStructures(page)
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeHidden()
  await page.getByRole('button', { name: 'Show all' }).click()
  await expect(page.getByRole('button', { name: 'Select Scala vestibuli' })).toBeVisible()
})

test('folds a structure group from the keyboard', async ({ page }) => {
  await openStructures(page)
  const group = page.getByRole('button', { name: 'Lateral wall' })
  await group.focus()
  await page.keyboard.press('Enter')
  await expect(group).toHaveAttribute('aria-expanded', 'false')
  await expect(page.getByRole('button', { name: 'Spiral ligament', exact: true })).toBeHidden()
  await page.keyboard.press('Space')
  await expect(page.getByRole('button', { name: 'Spiral ligament', exact: true })).toBeVisible()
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

test('restores a shared deep link after a reload', async ({ page, context }) => {
  const views = page.getByRole('navigation', { name: 'Camera views' })
  await views.getByRole('button', { name: 'Apical' }).click()
  await openStructures(page)
  await page.getByRole('button', { name: 'Hide Scala vestibuli' }).click()
  await closeSheet(page)
  await page.getByRole('switch', { name: 'Tonotopy' }).click()
  await clickLabel(page, 'Basilar membrane')
  await page.getByRole('switch', { name: 'Labels' }).click()
  await expect(page).toHaveURL(/#v=1&/)
  const link = page.url()

  // A fresh tab, as a recipient of the link would open it.
  const other = await context.newPage()
  const errors: string[] = []
  other.on('pageerror', (e) => errors.push(e.message))
  await other.goto(link)
  await expect(other.getByRole('complementary', { name: 'Basilar membrane details' })).toBeVisible()
  await expect(
    other.getByRole('navigation', { name: 'Camera views' }).getByRole('button', { name: 'Apical' }),
  ).toHaveAttribute('aria-pressed', 'true')
  await expect(other.getByRole('switch', { name: 'Tonotopy' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  await openStructures(other)
  await expect(other.getByRole('button', { name: 'Show Scala vestibuli' })).toBeVisible()
  await expect(other.getByRole('switch', { name: 'Labels' })).toHaveAttribute(
    'aria-checked',
    'false',
  )
  expect(other.url()).toBe(link)
  expect(errors).toEqual([])
})

test('follows a deep link typed into the address bar', async ({ page }) => {
  await page.evaluate(() => {
    window.location.hash = 'v=1&labels=0&sel=modiolus'
  })
  await expect(page.getByRole('complementary', { name: 'Modiolus details' })).toBeVisible()
  await expect(page.getByRole('switch', { name: 'Labels' })).toHaveAttribute(
    'aria-checked',
    'false',
  )
})

test('ignores a broken deep link and loads the default scene', async ({ page, context }) => {
  const junk = '#v=1&view=nowhere&sel=%E0%A4%A&hide=,,zz&op=modiolus:abc'
  const overview = (p: typeof page) =>
    p.getByRole('navigation', { name: 'Camera views' }).getByRole('button', { name: 'Overview' })

  // Opened fresh, as a recipient would.
  const fresh = await context.newPage()
  const errors: string[] = []
  fresh.on('pageerror', (e) => errors.push(e.message))
  await fresh.goto(`/${junk}`)
  await expect(fresh.getByRole('button', { name: 'Select Modiolus' })).toBeVisible()
  await expect(overview(fresh)).toHaveAttribute('aria-pressed', 'true')
  await expect(fresh).toHaveURL(/\/$/)

  // Followed inside an open tab (hash change, no reload).
  page.on('pageerror', (e) => errors.push(e.message))
  await clickLabel(page, 'Modiolus')
  await page.evaluate((hash) => {
    window.location.hash = hash
  }, junk)
  await expect(page.getByRole('complementary', { name: 'Modiolus details' })).toBeHidden()
  await expect(page).toHaveURL(/\/$/)
  expect(errors).toEqual([])
})

test('shows the mid-modiolar section with labels and selection', async ({ page, context }) => {
  // Stencil-capped rendering is slow under SwiftShader on CI runners.
  test.slow()
  const canvas = page.locator('canvas')
  await page.keyboard.press('s')
  await expect(page.getByRole('switch', { name: 'Section' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  await expect(page).toHaveURL(/view=section/)
  await expect(page).toHaveURL(/sec=1/)

  // The scalae and the neural structures are labelled on the cut face, inside the canvas.
  const view = await canvas.boundingBox()
  for (const name of [
    'Scala vestibuli',
    'Scala media (cochlear duct)',
    'Scala tympani',
    'Spiral ganglion',
    'Cochlear nerve',
  ]) {
    const label = page.getByRole('button', { name: `Select ${name}` })
    await expect(label).toBeVisible()
    const box = await label.boundingBox()
    expect(box!.x).toBeGreaterThan(view!.x)
    expect(box!.x).toBeLessThan(view!.x + view!.width)
  }

  // Clicking the cut face selects the structure it belongs to. Labels follow the camera, so
  // wait until the flight to the Section view has settled before aiming next to one.
  await clickBesideLabel(page, 'Scala media (cochlear duct)')
  await expect(
    page.getByRole('complementary', { name: 'Scala media (cochlear duct) details' }),
  ).toBeVisible()

  // Selecting from a label keeps the section, and a link to it opens with the section on.
  await closeSheet(page)
  if (isNarrow(page)) {
    // In section on a phone, another label covers this one entirely (docs/architecture.md, Narrow
    // layout): it is selected from the keyboard instead.
    await page.getByRole('button', { name: 'Select Scala tympani' }).press('Enter')
  } else await clickLabel(page, 'Scala tympani')
  await expect(page.getByRole('complementary', { name: 'Scala tympani details' })).toBeVisible()
  await expect(page).toHaveURL(/sel=scala-tympani/)
  const other = await context.newPage()
  await other.goto(page.url())
  await expect(other.getByRole('switch', { name: 'Section' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  await expect(other.getByRole('complementary', { name: 'Scala tympani details' })).toBeVisible()

  await page.getByRole('switch', { name: 'Section' }).click()
  await expect(page).not.toHaveURL(/sec=1/)
})

test('shows the otic capsule as bone in section and fades it in', async ({ page }) => {
  test.slow()
  // Faint by default, so it does not hide the scalae.
  const opacity = page.getByRole('slider', { name: 'Opacity of Otic capsule' })
  await openStructures(page)
  await expect(opacity).toHaveValue('0.15')
  await closeSheet(page)

  // In section the bone gets a solid cut face anyway, labelled and clickable like the scalae.
  await page.keyboard.press('s')
  await expect(page.getByRole('button', { name: 'Select Otic capsule' })).toBeVisible()
  await clickBesideLabel(page, 'Otic capsule')
  const details = page.getByRole('complementary', { name: 'Otic capsule details' })
  await expect(details).toBeVisible()
  await expect(details.getByText(/illustrative/i).first()).toBeVisible()

  // Its slider fades the shell in, and the link keeps it.
  await openStructures(page)
  await opacity.fill('0.6')
  await expect(page).toHaveURL(/op=otic-capsule:0\.6/)
})

test('frames the organ of Corti in the Section close-up, and a link restores it', async ({
  page,
  context,
}) => {
  test.slow()
  const canvas = page.locator('canvas')
  const views = page.getByRole('navigation', { name: 'Camera views' })
  await views.getByRole('button', { name: 'Section close-up' }).click()
  await expect(views.getByRole('button', { name: 'Section close-up' })).toHaveAttribute(
    'aria-pressed',
    'true',
  )
  // The close-up turns the section on.
  await expect(page.getByRole('switch', { name: 'Section' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  await expect(page).toHaveURL(/view=section-detail/)
  await expect(page).toHaveURL(/sec=1/)

  // The micro-structures are labelled, inside the canvas.
  const view = await canvas.boundingBox()
  for (const name of ['Organ of Corti', 'Tectorial membrane', 'Scala media (cochlear duct)']) {
    const label = page.getByRole('button', { name: `Select ${name}` })
    await expect(label).toBeVisible()
    const box = await label.boundingBox()
    expect(box!.x).toBeGreaterThan(view!.x)
    expect(box!.x).toBeLessThan(view!.x + view!.width)
    expect(box!.y).toBeGreaterThan(view!.y)
    expect(box!.y).toBeLessThan(view!.y + view!.height)
  }

  // Its cut face is clickable like the others.
  await clickBesideLabel(page, 'Organ of Corti')
  const details = page.getByRole('complementary', { name: 'Organ of Corti details' })
  await expect(details).toBeVisible()
  await expect(details.getByText(/research-informed/i).first()).toBeVisible()

  // Tonotopy fades the tectorial membrane over the organ, so the map stays readable.
  await page.getByRole('switch', { name: 'Tonotopy' }).click()
  await openStructures(page)
  await expect(page.getByRole('slider', { name: 'Opacity of Tectorial membrane' })).toHaveValue(
    '0.2',
  )

  // A link to the close-up opens it again, section on, labels shown. The first page is closed, so
  // that it does not take the software renderer's time from the second.
  const link = page.url()
  const other = await context.newPage()
  await page.close()
  await other.goto(link)
  await expect(
    other
      .getByRole('navigation', { name: 'Camera views' })
      .getByRole('button', { name: 'Section close-up' }),
  ).toHaveAttribute('aria-pressed', 'true')
  await expect(other.getByRole('switch', { name: 'Section' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  await expect(other.getByRole('button', { name: 'Select Tectorial membrane' })).toBeVisible()
  await expect(other.getByRole('complementary', { name: 'Organ of Corti details' })).toBeVisible()
  await other.reload()
  await expect(other.getByRole('button', { name: 'Select Organ of Corti' })).toBeVisible()
  await expect(other.getByRole('switch', { name: 'Section' })).toHaveAttribute(
    'aria-checked',
    'true',
  )
  // The new Structure's Display survives the reload too.
  await openStructures(other)
  await expect(other.getByRole('slider', { name: 'Opacity of Tectorial membrane' })).toHaveValue(
    '0.2',
  )
})

test('restores a link written before the visual-detail milestone unchanged', async ({
  context,
}) => {
  // Hard-coded, as an old bookmark would be: it must keep its meaning and its exact text.
  const link = '/#v=1&view=section&op=modiolus:0.5&labels=0&sec=1'
  const old = await context.newPage()
  const errors: string[] = []
  old.on('pageerror', (e) => errors.push(e.message))
  await old.goto(link)
  await expect(old.getByRole('switch', { name: 'Section' })).toHaveAttribute('aria-checked', 'true')
  // The Section view has no button in the bar (the Section switch leads to it), so none is
  // pressed; the Section close-up in particular stays off. The link below, rewritten from the
  // restored state, shows the view is Section.
  await expect(
    old.getByRole('navigation', { name: 'Camera views' }).locator('[aria-pressed="true"]'),
  ).toHaveCount(0)
  await expect(old.getByRole('switch', { name: 'Labels' })).toHaveAttribute('aria-checked', 'false')
  await openStructures(old)
  await expect(old.getByRole('slider', { name: 'Opacity of Modiolus' })).toHaveValue('0.5')
  // New Structures keep their defaults: nothing about them is written into the link.
  await expect(old.getByRole('slider', { name: 'Opacity of Organ of Corti' })).toHaveValue('1')
  expect(new URL(old.url()).hash).toBe(link.slice(1))
  expect(errors).toEqual([])
})
