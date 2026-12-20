import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { Toolbar } from './Toolbar'
import { ViewBar } from './ViewBar'
import { ViewDescription } from './ViewDescription'

/** The polite live region holding the current view's description. */
function viewStatus(start: RegExp) {
  const status = screen.getByText(start)
  expect(status.getAttribute('role')).toBe('status')
  return status
}

function renderExplorer() {
  return render(
    <ExplorerProvider>
      <Toolbar />
      <ViewBar />
      <ViewDescription />
    </ExplorerProvider>,
  )
}

describe('view description for screen readers', () => {
  it('describes the view the explorer opens with', () => {
    renderExplorer()
    expect(viewStatus(/^Overview view\. The whole cochlea/)).toBeTruthy()
  })

  it('announces the view the user chooses', () => {
    renderExplorer()
    fireEvent.click(screen.getByRole('button', { name: 'Apical' }))
    expect(viewStatus(/^Apical view\. Looking down the modiolar axis/)).toBeTruthy()
  })

  it('announces the section when the Section switch turns it on', () => {
    renderExplorer()
    fireEvent.click(screen.getByRole('switch', { name: 'Section' }))
    expect(viewStatus(/^Section view\. The mid-modiolar section/)).toBeTruthy()
  })
})
