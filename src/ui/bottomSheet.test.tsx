import { fireEvent, render, screen, within } from '@testing-library/react'
import { beforeEach, describe, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { useExplorerDispatch } from '../app/explorerStore'
import { BottomSheet } from './BottomSheet'

/** Stands in for a structure's label in the 3D view, and for a tap beside the model. */
function Scene() {
  const dispatch = useExplorerDispatch()
  return (
    <>
      <button type="button" onClick={() => dispatch({ type: 'select', id: 'modiolus' })}>
        scene label
      </button>
      <button type="button" onClick={() => dispatch({ type: 'select', id: null })}>
        scene background
      </button>
    </>
  )
}

function renderSheet() {
  render(
    <ExplorerProvider>
      <Scene />
      <BottomSheet />
    </ExplorerProvider>,
  )
}

const button = (name: string | RegExp) => screen.getByRole('button', { name })
const expanded = (name: string | RegExp) => button(name).getAttribute('aria-expanded')

describe('bottom sheet', () => {
  beforeEach(() => {
    window.location.hash = ''
  })

  it('starts closed, with a button for each panel that names what it controls', () => {
    renderSheet()
    for (const name of ['Structures', 'About']) {
      expect(expanded(name)).toBe('false')
      const target = document.getElementById(button(name).getAttribute('aria-controls') ?? '')
      expect(target?.hidden).toBe(true)
    }
    expect(screen.queryByRole('button', { name: 'Scala tympani' })).toBeNull()
  })

  it('opens one panel at a time', () => {
    renderSheet()
    fireEvent.click(button('Structures'))
    expect(button('Scala tympani')).toBeTruthy()
    fireEvent.click(button('About'))
    expect(screen.queryByRole('button', { name: 'Scala tympani' })).toBeNull()
    expect(screen.getByRole('complementary', { name: 'About this model' })).toBeTruthy()
    fireEvent.click(button('About'))
    expect(screen.queryByRole('complementary')).toBeNull()
  })

  it('opens the details of a structure selected in the scene, and closes with the selection', () => {
    renderSheet()
    fireEvent.click(button('scene label'))
    expect(expanded('Details: Modiolus')).toBe('true')
    expect(screen.getByRole('complementary', { name: 'Modiolus details' })).toBeTruthy()
    fireEvent.click(button('scene background'))
    expect(expanded('About')).toBe('false')
  })

  it('stays on the list when a structure is chosen there, with its details one tap away', () => {
    renderSheet()
    fireEvent.click(button('Structures'))
    fireEvent.click(button('Scala tympani'))
    expect(expanded('Structures')).toBe('true')
    fireEvent.click(button('Details: Scala tympani'))
    expect(screen.getByRole('complementary', { name: 'Scala tympani details' })).toBeTruthy()
  })

  it('opens the details again when the selected structure is tapped again in the scene', () => {
    renderSheet()
    fireEvent.click(button('scene label'))
    fireEvent.click(button('Details: Modiolus'))
    expect(expanded('Details: Modiolus')).toBe('false')
    fireEvent.click(button('scene label'))
    expect(expanded('Details: Modiolus')).toBe('true')
  })

  it('leaves the text about the model open on a tap beside the model', () => {
    renderSheet()
    fireEvent.click(button('About'))
    fireEvent.click(button('scene background'))
    expect(expanded('About')).toBe('true')
  })

  it('closes on Escape, handing the focus inside it back to the button of its panel', () => {
    renderSheet()
    fireEvent.click(button('Structures'))
    const slider = screen.getByLabelText('Opacity of Modiolus')
    slider.focus()
    fireEvent.keyDown(slider, { key: 'Escape' })
    expect(expanded('Structures')).toBe('false')
    expect(document.activeElement).toBe(button('Structures'))
  })

  it('hands the focus back when the focused close button goes away with the details', () => {
    renderSheet()
    fireEvent.click(button('scene label'))
    const details = screen.getByRole('complementary', { name: 'Modiolus details' })
    const close = within(details).getByRole('button', { name: 'Close details' })
    close.focus()
    fireEvent.click(close)
    expect(document.activeElement).toBe(button('About'))
  })

  it('leaves the focus alone when it is elsewhere', () => {
    renderSheet()
    fireEvent.click(button('scene label'))
    button('scene background').focus()
    fireEvent.click(button('scene background'))
    expect(document.activeElement).toBe(button('scene background'))
  })
})
