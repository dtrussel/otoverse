import { fireEvent, render, screen } from '@testing-library/react'
import { beforeEach, expect, it } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { EarSideSwitch } from './EarSideSwitch'
import { ViewDescription } from './ViewDescription'

beforeEach(() => window.history.replaceState(null, '', '/'))

it('shows which ear it is, switches to the other and says so', () => {
  render(
    <ExplorerProvider>
      <EarSideSwitch />
      <ViewDescription />
    </ExplorerProvider>,
  )
  const pressed = (name: string) =>
    screen.getByRole('button', { name }).getAttribute('aria-pressed')
  expect([pressed('Left ear'), pressed('Right ear')]).toEqual(['false', 'true'])
  expect(screen.getByRole('status').textContent).toMatch(/right ear/)
  fireEvent.click(screen.getByRole('button', { name: 'Left ear' }))
  expect([pressed('Left ear'), pressed('Right ear')]).toEqual(['true', 'false'])
  expect(screen.getByRole('status').textContent).toMatch(/left ear/)
})
