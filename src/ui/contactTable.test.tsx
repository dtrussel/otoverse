import { fireEvent, render, screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import { ARRAY_IDS, ARRAYS } from '../content/arrays'
import { arrayManifest } from '../content/manifest'
import { ContactTable } from './ContactTable'
import { InfoPanel } from './InfoPanel'

/** Stands in for the scene, where contact 2 can be pointed at and clicked. */
function Scene() {
  const { array, hoveredContact } = useExplorer()
  const dispatch = useExplorerDispatch()
  return (
    <>
      <button onClick={() => dispatch({ type: 'hover', id: array, contact: 2 })}>point at 2</button>
      <button onClick={() => dispatch({ type: 'select', id: array, contact: 2 })}>click 2</button>
      <output>{hoveredContact ?? 'none'}</output>
    </>
  )
}

const open = (hash: string) => {
  window.location.hash = hash
  render(
    <ExplorerProvider>
      <Scene />
      <InfoPanel />
    </ExplorerProvider>,
  )
}
const table = () => within(screen.getByRole('table', { name: 'Contacts' }))
const contact = (n: number) => table().getByRole('button', { name: `Contact ${n}` })
const row = (n: number) => contact(n).closest('tr')!
const selected = () =>
  table()
    .getAllByRole('button')
    .filter((b) => b.getAttribute('aria-pressed') === 'true')
    .map((b) => b.textContent)
const pointed = () => screen.getByRole('status').textContent

beforeEach(() => {
  window.location.hash = ''
})

describe.each(ARRAY_IDS)('the contact table of the %s', (id) => {
  const link = `#v=1&sel=${id}&array=${id}`
  const { contacts } = arrayManifest(id)

  it('lists every contact from the apex, each a button', () => {
    open(link)
    expect(
      table()
        .getAllByRole('button')
        .map((b) => b.textContent),
    ).toEqual(contacts.map((_, i) => String(i + 1)))
    expect(row(1).textContent).toContain(`${Math.round(contacts[0]!.angle_deg)}°`)
    expect(selected()).toEqual([])
  })

  it('says which angles are measured, how contacts are numbered and what place frequency is', () => {
    open(link)
    const text = screen.getByRole('region', { name: 'Contacts' }).textContent
    expect(text).toContain(ARRAYS[id].angles)
    expect(text).toMatch(/contact 1 is the deepest.*manufacturers/i)
    expect(text).toMatch(/neither the frequency.*processor.*nor the pitch/i)
    expect(screen.getByRole('link', { name: /Greenwood/ })).toBeTruthy()
    expect(screen.getAllByRole('link', { name: /Stakhovskaya/ })).toHaveLength(1)
  })

  it('selects one contact at a time, and none when it is pressed again', () => {
    open(link)
    fireEvent.click(contact(1))
    expect(selected()).toEqual(['1'])
    fireEvent.click(contact(contacts.length))
    expect(selected()).toEqual([String(contacts.length)])
    fireEvent.click(contact(contacts.length))
    expect(selected()).toEqual([])
    expect(screen.getByRole('table', { name: 'Contacts' })).toBeTruthy()
  })

  it('follows the scene and a link', () => {
    open(`${link}&contact=${contacts.length}`)
    expect(selected()).toEqual([String(contacts.length)])
    fireEvent.click(screen.getByText('click 2'))
    expect(selected()).toEqual(['2'])
  })

  it('points at a contact by pointer and by keyboard focus, and marks the one pointed at', () => {
    open(link)
    fireEvent.pointerEnter(row(1))
    expect(pointed()).toBe('1')
    expect(row(1).dataset.pointed).toBe('true')
    fireEvent.pointerLeave(row(1))
    expect(pointed()).toBe('none')
    fireEvent.focus(contact(2))
    expect(pointed()).toBe('2')
    fireEvent.blur(contact(2))
    expect(pointed()).toBe('none')
    fireEvent.click(screen.getByText('point at 2'))
    expect(row(2).dataset.pointed).toBe('true')
    expect(row(1).dataset.pointed).toBeUndefined()
  })

  it('points at nothing any more once the details are closed', () => {
    open(link)
    fireEvent.pointerEnter(row(1))
    fireEvent.click(screen.getByRole('button', { name: 'Close details' }))
    expect(pointed()).toBe('none')
  })
})

it.each([1, 5, 30])('lists an array of %i contacts', (count) => {
  const [first] = arrayManifest('lateral-wall-array').contacts
  const contacts = Array.from({ length: count }, (_, i) => ({ ...first!, number: i + 1 }))
  render(
    <ExplorerProvider>
      <ContactTable id="lateral-wall-array" contacts={contacts} />
    </ExplorerProvider>,
  )
  expect(table().getAllByRole('button')).toHaveLength(count)
  expect(contact(count)).toBeTruthy()
})
