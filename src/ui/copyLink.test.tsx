import { act, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ExplorerProvider } from '../app/ExplorerContext'
import { Toolbar } from './Toolbar'

function stubClipboard(writeText: (text: string) => Promise<void>) {
  Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true })
}

async function clickCopyLink() {
  render(
    <ExplorerProvider>
      <Toolbar />
    </ExplorerProvider>,
  )
  await act(async () => {
    fireEvent.click(screen.getByRole('button', { name: 'Copy link' }))
  })
}

describe('copy link', () => {
  afterEach(() => {
    Reflect.deleteProperty(navigator, 'clipboard')
  })

  it('copies the current address and announces it', async () => {
    const writeText = vi.fn(() => Promise.resolve())
    stubClipboard(writeText)
    await clickCopyLink()
    expect(writeText).toHaveBeenCalledWith(window.location.href)
    expect(screen.getByRole('status').textContent).toBe('Link copied')
  })

  it('asks to copy the address bar when the clipboard is unavailable', async () => {
    stubClipboard(() => Promise.reject(new DOMException('denied', 'NotAllowedError')))
    await clickCopyLink()
    expect(screen.getByRole('status').textContent).toBe('Copy the address bar to share')
  })
})
