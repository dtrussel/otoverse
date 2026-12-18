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

  it('announces again when clicked twice', async () => {
    stubClipboard(() => Promise.resolve())
    await clickCopyLink()
    const status = screen.getByRole('status')
    const first = status.firstElementChild
    await act(async () => {
      fireEvent.click(screen.getByRole('button', { name: 'Copy link' }))
    })
    expect(status.textContent).toBe('Link copied')
    // A new text node makes screen readers announce the same words again.
    expect(status.firstElementChild).not.toBe(first)
  })

  it('keeps the live region in the accessibility tree while it is empty', () => {
    render(
      <ExplorerProvider>
        <Toolbar />
      </ExplorerProvider>,
    )
    expect(screen.getByRole('status').className).not.toMatch(/hidden/)
  })

  it('asks to copy the address bar when the clipboard is unavailable', async () => {
    stubClipboard(() => Promise.reject(new DOMException('denied', 'NotAllowedError')))
    await clickCopyLink()
    expect(screen.getByRole('status').textContent).toBe('Copy the address bar to share')
  })
})
