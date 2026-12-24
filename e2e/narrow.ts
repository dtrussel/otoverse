import { expect, type Page } from '@playwright/test'

/** The narrow layout (below 768 px), where the panels are in a bottom sheet. */
export const isNarrow = (page: Page) => (page.viewportSize()?.width ?? Infinity) < 768

/** Shows the structure list: opens it in the bottom sheet; beside the model it is always there. */
export async function openStructures(page: Page) {
  if (!isNarrow(page)) return
  const button = page.getByRole('button', { name: 'Structures', exact: true })
  if ((await button.getAttribute('aria-expanded')) === 'false') await button.click()
  await expect(button).toHaveAttribute('aria-expanded', 'true')
}

/** Uncovers the scene again, keeping the selection. Nothing to do without a bottom sheet. */
export async function closeSheet(page: Page) {
  if (!isNarrow(page)) return
  const open = page.getByRole('main').locator('[aria-controls^="sheet-"][aria-expanded="true"]')
  if ((await open.count()) > 0) await open.click()
  await expect(open).toHaveCount(0)
}

/**
 * Selects a structure from its label. On a phone the labels overlap, and a neighbour can cover
 * the middle of one: tap its dot, as a user would. Fails if the dot is covered too.
 */
export async function clickLabel(page: Page, name: string) {
  const label = page.getByRole('button', { name: `Select ${name}` })
  await label.click(isNarrow(page) ? { position: { x: 5, y: 10 } } : {})
}
