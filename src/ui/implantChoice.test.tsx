import { fireEvent, render, screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { useExplorer, useExplorerDispatch } from '../app/explorerStore'
import type { ArrayLoad } from '../domain/viewerState'
import { BottomSheet } from './BottomSheet'
import { InfoPanel } from './InfoPanel'
import { StructurePanel } from './StructurePanel'
import { ViewDescription } from './ViewDescription'

/** Stands in for the scene, which loads the array and reports how that went. */
function Scene() {
  const { array } = useExplorer()
  const dispatch = useExplorerDispatch()
  const report = (status: ArrayLoad) => () =>
    array && dispatch({ type: 'arrayLoad', array, status })
  return (
    <>
      <button onClick={report('ready')}>file arrives</button>
      <button onClick={report('failed')}>file fails</button>
      <button onClick={() => array && dispatch({ type: 'select', id: array })}>click array</button>
    </>
  )
}

const renderPanels = () =>
  render(
    <ExplorerProvider>
      <Scene />
      <StructurePanel />
      <InfoPanel />
      <ViewDescription />
    </ExplorerProvider>,
  )

const implant = () => within(screen.getByRole('group', { name: 'Implant' }))
const choice = (name: string) => implant().getByRole('button', { name })
const pressed = () =>
  implant()
    .getAllByRole('button')
    .filter((b) => b.getAttribute('aria-pressed') === 'true')
    .map((b) => b.textContent)
const click = (name: string) => fireEvent.click(screen.getByRole('button', { name }))
const details = () => screen.queryByRole('complementary', { name: 'Lateral-wall array details' })

beforeEach(() => {
  window.location.hash = ''
})

describe('the Implant choice', () => {
  it('offers None, the default, and the arrays there are', () => {
    renderPanels()
    expect(
      implant()
        .getAllByRole('button')
        .map((b) => b.textContent),
    ).toEqual(['None', 'Lateral wall', 'Perimodiolar'])
    expect(pressed()).toEqual(['None'])
  })

  it('opens the details of the chosen array, as illustrative geometry with its sources', () => {
    renderPanels()
    fireEvent.click(choice('Lateral wall array'))
    expect(pressed()).toEqual(['Lateral wall'])
    const panel = within(details()!)
    expect(panel.getByText('Illustrative')).toBeTruthy()
    expect(panel.getByRole('link', { name: /Canfarotta/ })).toBeTruthy()
    expect(panel.queryByRole('button', { name: 'Isolate' })).toBeNull()
  })

  it('shows one array at a time', () => {
    renderPanels()
    fireEvent.click(choice('Lateral wall array'))
    fireEvent.click(choice('Perimodiolar array'))
    expect(pressed()).toEqual(['Perimodiolar'])
    expect(details()).toBeNull()
    const panel = screen.getByRole('complementary', { name: 'Perimodiolar array details' })
    expect(within(panel).getByText('Illustrative')).toBeTruthy()
    expect(within(panel).getByRole('link', { name: /Landsberger/ })).toBeTruthy()
  })

  it('makes what covers the array more see-through', () => {
    renderPanels()
    const opacity = () =>
      Number(screen.getByLabelText<HTMLInputElement>('Opacity of Scala tympani').value)
    const before = opacity()
    fireEvent.click(choice('Lateral wall array'))
    expect(opacity()).toBeLessThan(before)
  })

  it('makes the same structures see-through for either array', () => {
    for (const name of ['Lateral wall array', 'Perimodiolar array']) {
      const { unmount } = renderPanels()
      const opacities = () =>
        ['Osseous spiral lamina', 'Spiral limbus', 'Stria vascularis'].map((structure) =>
          Number(screen.getByLabelText<HTMLInputElement>(`Opacity of ${structure}`).value),
        )
      for (const before of opacities()) expect(before).toBeGreaterThan(0.5)
      fireEvent.click(choice(name))
      expect(opacities()).toEqual([0.5, 0.5, 0.5])
      unmount()
      window.location.hash = ''
    }
  })

  it('keeps the array while a structure is selected, and brings its details back', () => {
    renderPanels()
    fireEvent.click(choice('Lateral wall array'))
    click('Modiolus')
    expect(screen.getByRole('complementary', { name: 'Modiolus details' })).toBeTruthy()
    expect(pressed()).toEqual(['Lateral wall'])
    fireEvent.click(choice('Lateral wall array'))
    expect(details()).toBeTruthy()
    click('Close details')
    expect(details()).toBeNull()
    expect(pressed()).toEqual(['Lateral wall'])
  })

  it('removes the array and its details with None', () => {
    renderPanels()
    fireEvent.click(choice('Lateral wall array'))
    fireEvent.click(choice('None'))
    expect(details()).toBeNull()
    expect(pressed()).toEqual(['None'])
  })

  it('says that the file is loading, and that it failed, with a retry that keeps the focus', () => {
    renderPanels()
    expect(screen.queryByText('Loading the array…')).toBeNull()
    fireEvent.click(choice('Lateral wall array'))
    expect(screen.getAllByText('Loading the array…').length).toBeGreaterThan(0)
    click('file fails')
    const alert = screen.getByRole('alert')
    expect(alert.textContent).toMatch(/array could not be loaded/i)
    const retry = within(alert).getByRole('button', { name: 'Try again' })
    retry.focus()
    fireEvent.click(retry)
    expect(screen.queryByRole('alert')).toBeNull()
    expect(screen.getAllByText('Loading the array…').length).toBeGreaterThan(0)
    expect(document.activeElement).toBe(choice('Lateral wall array'))
    click('file arrives')
    expect(screen.queryByText('Loading the array…')).toBeNull()
  })

  it('adds the array to the description of the 3D view once it is there', () => {
    renderPanels()
    const described = () => document.getElementById('view-description')!.textContent
    fireEvent.click(choice('Lateral wall array'))
    expect(described()).not.toMatch(/array/)
    click('file arrives')
    expect(described()).toMatch(/lateral-wall electrode array lies in the scala tympani/)
  })
})

describe('the Implant choice in the bottom sheet', () => {
  const renderSheet = () =>
    render(
      <ExplorerProvider>
        <Scene />
        <BottomSheet />
      </ExplorerProvider>,
    )
  const expanded = (name: string) =>
    screen.getByRole('button', { name }).getAttribute('aria-expanded')

  it('keeps the list open, with the details one tap away', () => {
    renderSheet()
    click('Structures')
    fireEvent.click(choice('Lateral wall array'))
    expect(expanded('Structures')).toBe('true')
    click('Details: Lateral-wall array')
    expect(details()).toBeTruthy()
  })

  it('opens the details when the array is tapped in the scene', () => {
    window.location.hash = '#v=1&array=lateral-wall-array'
    renderSheet()
    expect(expanded('About')).toBe('false')
    click('click array')
    expect(expanded('Details: Lateral-wall array')).toBe('true')
  })

  it('opens the list, which reports it, when the file fails to load', () => {
    window.location.hash = '#v=1&sel=lateral-wall-array&array=lateral-wall-array'
    renderSheet()
    expect(expanded('Details: Lateral-wall array')).toBe('true')
    click('file fails')
    expect(expanded('Structures')).toBe('true')
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
    expect(expanded('Structures')).toBe('true')
  })
})
