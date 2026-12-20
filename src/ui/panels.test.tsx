import { fireEvent, render, screen, within } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { InfoPanel } from './InfoPanel'
import { StructurePanel } from './StructurePanel'

function renderPanels() {
  return render(
    <ExplorerProvider>
      <StructurePanel />
      <InfoPanel />
    </ExplorerProvider>,
  )
}

describe('structure list and information panel', () => {
  it('shows model facts until a structure is selected', () => {
    renderPanels()
    expect(screen.getByRole('complementary', { name: 'About this model' })).toBeTruthy()
    expect(screen.getByText(/^929° \(/)).toBeTruthy()
  })

  it('opens the details of the structure chosen in the list', () => {
    renderPanels()
    fireEvent.click(screen.getByRole('button', { name: 'Scala tympani' }))
    const details = screen.getByRole('complementary', { name: 'Scala tympani details' })
    expect(within(details).getByText(/Clinical relevance/i)).toBeTruthy()
    expect(within(details).getByText('Research-informed')).toBeTruthy()

    fireEvent.click(within(details).getByRole('button', { name: 'Close details' }))
    expect(screen.queryByRole('complementary', { name: 'Scala tympani details' })).toBeNull()
  })

  it('toggles visibility and hides the opacity slider of hidden structures', () => {
    renderPanels()
    expect(screen.getByLabelText('Opacity of Modiolus')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: 'Hide Modiolus' }))
    expect(screen.queryByLabelText('Opacity of Modiolus')).toBeNull()
    expect(screen.getByRole('button', { name: 'Show Modiolus' })).toBeTruthy()
  })

  it('updates opacity from the slider', () => {
    renderPanels()
    const slider = screen.getByLabelText<HTMLInputElement>('Opacity of Scala tympani')
    fireEvent.change(slider, { target: { value: '0.6' } })
    expect(slider.value).toBe('0.6')
  })

  it('collapses and expands a structure group', () => {
    renderPanels()
    const group = screen.getByRole('button', { name: 'Bone & openings' })
    // A real button controlling the list it folds: keyboard-operable by construction.
    expect(group.tagName).toBe('BUTTON')
    expect(group.getAttribute('aria-expanded')).toBe('true')
    expect(document.getElementById(group.getAttribute('aria-controls') ?? '')).toBeTruthy()

    fireEvent.click(group)
    expect(group.getAttribute('aria-expanded')).toBe('false')
    expect(screen.queryByRole('button', { name: 'Otic capsule' })).toBeNull()
    expect(screen.queryByRole('slider', { name: 'Opacity of Modiolus' })).toBeNull()
    // The folded list stays in the page, hidden, so aria-controls still points at it.
    expect(document.getElementById(group.getAttribute('aria-controls') ?? '')?.hidden).toBe(true)
    // Other groups stay open.
    expect(screen.getByRole('button', { name: 'Scala tympani' })).toBeTruthy()

    fireEvent.click(group)
    expect(screen.getByRole('button', { name: 'Otic capsule' })).toBeTruthy()
  })
})
