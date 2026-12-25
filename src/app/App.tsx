import { BACKDROP_CSS } from '../scene/backdrop'
import { lazy, useEffect, useState } from 'react'
import type { Insets } from '../domain/layout'
import { Toolbar } from '../ui/Toolbar'
import { EarSideSwitch } from '../ui/EarSideSwitch'
import { useIsNarrow } from '../ui/useIsNarrow'
import { VIEW_DESCRIPTION_ID, ViewDescription } from '../ui/ViewDescription'
import { ExplorerProvider } from './ExplorerContext'
import { SECTION_ACTION, TONOTOPY_ACTION, useExplorerDispatch } from './explorerStore'
import { NarrowLayout, WideLayout } from './layouts'
import { SceneStage } from './SceneStage'
import { useDeepLinkSync } from './useDeepLinkSync'

/** three.js and the scene are a separate chunk, so the page and its panels show first. */
const Viewer = lazy(() => import('../scene/Viewer').then((m) => ({ default: m.Viewer })))

function useKeyboardShortcuts() {
  const dispatch = useExplorerDispatch()
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null
      if (target?.closest('input, textarea, select') || e.metaKey || e.ctrlKey) return
      if (e.key === 'Escape') dispatch({ type: 'select', id: null })
      if (e.key === 'r' || e.key === 'R') dispatch({ type: 'requestView', view: 'overview' })
      if (e.key === 'l' || e.key === 'L') dispatch({ type: 'toggleLabels' })
      if (e.key === 't' || e.key === 'T') dispatch(TONOTOPY_ACTION)
      if (e.key === 's' || e.key === 'S') dispatch(SECTION_ACTION)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [dispatch])
}

function Explorer() {
  useKeyboardShortcuts()
  useDeepLinkSync()
  const narrow = useIsNarrow()
  const [covered, setCovered] = useState<Insets | null>(null)
  return (
    <div className="relative h-full w-full overflow-hidden" style={{ background: BACKDROP_CSS }}>
      {/* A landmark for the 3D view, described in words by the current view's narration. */}
      <section
        className="absolute inset-0"
        aria-label="Interactive 3D model of the cochlea"
        aria-describedby={VIEW_DESCRIPTION_ID}
      >
        <SceneStage Scene={Viewer} layout={narrow ? 'narrow' : 'wide'} insets={covered} />
        <ViewDescription />
      </section>

      {/* z-40 keeps panels above the 3D labels, which use z-index up to 30. */}
      <div className="pointer-events-none absolute inset-0 z-40 flex flex-col gap-3 p-3 sm:p-4">
        <header className="flex items-start justify-between gap-3 max-md:flex-col max-md:gap-2">
          {/* A faint plate keeps the title and notice legible over bright cut faces. */}
          <div className="flex items-start justify-between gap-2 max-md:w-full">
            <div className="pointer-events-auto rounded-lg bg-ink-950/80 px-2 py-1 backdrop-blur-sm">
              <h1 className="text-sm font-semibold tracking-[0.3em]">OTOVERSE</h1>
              <p className="text-xs text-ink-300">Cochlea Explorer · prototype</p>
            </div>
            {narrow && (
              <div className="panel pointer-events-auto p-1">
                <EarSideSwitch />
              </div>
            )}
          </div>
          <Toolbar earSide={!narrow} />
        </header>

        {narrow ? <NarrowLayout onCovered={setCovered} /> : <WideLayout />}
      </div>
    </div>
  )
}

export function App() {
  return (
    <ExplorerProvider>
      <Explorer />
    </ExplorerProvider>
  )
}
