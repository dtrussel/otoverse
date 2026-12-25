import { act, render, screen } from '@testing-library/react'
import { lazy, useEffect } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { SceneProps } from '../scene/sceneProps'
import { SceneStage } from './SceneStage'

/** A scene whose code arrives, and whose model is then shown, when the test says so. */
function controlledScene() {
  let resolveCode!: (module: { default: typeof Scene }) => void
  let rejectCode!: (reason: Error) => void
  const code = new Promise<{ default: typeof Scene }>((resolve, reject) => {
    resolveCode = resolve
    rejectCode = reject
  })
  let showModel!: () => void
  const model = new Promise<void>((resolve) => {
    showModel = resolve
  })
  function Scene({ onReady }: SceneProps) {
    useEffect(() => void model.then(onReady), [onReady])
    return <canvas data-testid="scene" />
  }
  return {
    Scene: lazy(() => code),
    codeArrives: () => act(async () => resolveCode({ default: Scene })),
    codeFails: () => act(async () => rejectCode(new TypeError('Failed to fetch'))),
    modelShows: () => act(async () => showModel()),
  }
}

describe('the 3D view while it loads', () => {
  afterEach(() => vi.restoreAllMocks())

  it('says it is loading until the model shows, not only until the code arrives', async () => {
    const { Scene, codeArrives, modelShows } = controlledScene()
    render(<SceneStage Scene={Scene} layout="wide" />)
    expect(screen.getByRole('status').textContent).toMatch(/loading the 3D model/i)
    await codeArrives()
    expect(screen.getByTestId('scene')).toBeTruthy()
    expect(screen.getByRole('status').textContent).toMatch(/loading the 3D model/i)
    await modelShows()
    expect(screen.queryByRole('status')).toBeNull()
  })

  it('announces a failure and offers to reload', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    const { Scene, codeFails } = controlledScene()
    render(<SceneStage Scene={Scene} layout="wide" />)
    await codeFails()
    expect(screen.getByRole('alert').textContent).toMatch(/3D model could not be shown/i)
    expect(screen.getByRole('button', { name: 'Reload the page' })).toBeTruthy()
    expect(screen.queryByRole('status')).toBeNull()
  })
})
