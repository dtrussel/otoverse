import { describe, expect, it } from 'vitest'
import { initialPanel, panelAfterSelection, togglePanel } from './bottomSheet'

describe('bottom sheet', () => {
  it('starts closed, or on the details of a structure the link selects', () => {
    expect(initialPanel(null)).toBeNull()
    expect(initialPanel('modiolus')).toBe('details')
  })

  it('opens a panel, switches to the other and closes on the same button', () => {
    expect(togglePanel(null, 'structures')).toBe('structures')
    expect(togglePanel('structures', 'details')).toBe('details')
    expect(togglePanel('details', 'details')).toBeNull()
  })

  it('opens the details of a structure selected in the scene', () => {
    expect(panelAfterSelection(null, 'modiolus')).toBe('details')
    expect(panelAfterSelection('details', 'modiolus')).toBe('details')
  })

  it('keeps the structure list open while the user selects in it', () => {
    expect(panelAfterSelection('structures', 'modiolus')).toBe('structures')
    expect(panelAfterSelection('structures', null)).toBe('structures')
  })

  it('closes the details once nothing is selected', () => {
    expect(panelAfterSelection('details', null)).toBeNull()
    expect(panelAfterSelection(null, null)).toBeNull()
  })
})
