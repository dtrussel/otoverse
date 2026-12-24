import { BACKDROP_CSS } from '../scene/backdrop'
import { lazy, useEffect } from 'react'
import { InfoPanel } from '../ui/InfoPanel'
import { StructurePanel } from '../ui/StructurePanel'
import { TonotopyLegend, Toolbar } from '../ui/Toolbar'
import { ViewBar } from '../ui/ViewBar'
import { VIEW_DESCRIPTION_ID, ViewDescription } from '../ui/ViewDescription'
import { ExplorerProvider } from './ExplorerContext'
import { SECTION_ACTION, TONOTOPY_ACTION, useExplorerDispatch } from './explorerStore'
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
  return (
    <div className="relative h-full w-full overflow-hidden" style={{ background: BACKDROP_CSS }}>
      {/* A landmark for the 3D view, described in words by the current view's narration. */}
      <section
        className="absolute inset-0"
        aria-label="Interactive 3D model of the cochlea"
        aria-describedby={VIEW_DESCRIPTION_ID}
      >
        <SceneStage Scene={Viewer} />
        <ViewDescription />
      </section>

      {/* z-40 keeps panels above the 3D labels, which use z-index up to 30. */}
      <div className="pointer-events-none absolute inset-0 z-40 flex flex-col gap-3 p-3 sm:p-4">
        <header className="flex items-start justify-between gap-3">
          {/* A faint plate keeps the title and notice legible over bright cut faces. */}
          <div className="pointer-events-auto rounded-lg bg-ink-950/80 px-2 py-1 backdrop-blur-sm">
            <h1 className="text-sm font-semibold tracking-[0.3em]">OTOVERSE</h1>
            <p className="text-xs text-ink-300">Cochlea Explorer · prototype</p>
          </div>
          <Toolbar />
        </header>

        <main className="flex min-h-0 flex-1 items-stretch justify-between gap-3">
          <div className="flex min-h-0 flex-col justify-start">
            <StructurePanel />
          </div>
          <div className="flex min-h-0 flex-col justify-start gap-3">
            <TonotopyLegend />
            <InfoPanel />
          </div>
        </main>

        <footer className="flex flex-col items-center gap-2">
          <ViewBar />
          <p className="pointer-events-auto rounded-full bg-ink-950/80 px-2 py-0.5 text-center text-[10px] text-ink-300 backdrop-blur-sm">
            For education and visualization only · simplified geometry, not for clinical use
          </p>
        </footer>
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
