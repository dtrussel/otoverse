import {
  Component,
  Suspense,
  useCallback,
  useState,
  type ComponentType,
  type ReactNode,
} from 'react'
import type { Insets } from '../scene/framing'

export interface SceneProps {
  /** Called once the model is in the scene. */
  onReady: () => void
  /** What controls cover at the top and bottom edge; the model is centred in between. */
  insets: Insets | null
}

function SceneError({ insets }: { insets: Insets | null }) {
  return (
    // Above the panels: on a narrow screen they could cover the button.
    <div
      className="pointer-events-none absolute inset-0 z-50 flex items-center justify-center p-4"
      style={insets ?? undefined}
    >
      <div role="alert" className="panel pointer-events-auto max-w-xs p-4 text-center">
        <p className="text-sm font-semibold">The 3D model could not be shown</p>
        <p className="mt-1 text-xs leading-relaxed text-ink-300">
          Check your connection, then reload. Your current view and settings are kept.
        </p>
        <button
          type="button"
          className="chip mt-3 bg-white/10"
          onClick={() => window.location.reload()}
        >
          Reload the page
        </button>
      </div>
    </div>
  )
}

/**
 * Keeps a scene that cannot load (its code, the model or WebGL) from taking the panels with it.
 * It offers a full reload rather than a retry: browsers may remember a failed module, and after
 * a new deployment the old page asks for chunks that no longer exist.
 */
class SceneErrorBoundary extends Component<
  { insets: Insets | null; children: ReactNode },
  { failed: boolean }
> {
  override state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  override render() {
    return this.state.failed ? <SceneError insets={this.props.insets} /> : this.props.children
  }
}

/**
 * The place of the 3D scene: says it is loading until the model shows, or that it failed, in the
 * middle of the area that the controls (`insets`) leave free.
 */
export function SceneStage({
  Scene,
  insets = null,
}: {
  Scene: ComponentType<SceneProps>
  insets?: Insets | null
}) {
  const [ready, setReady] = useState(false)
  const onReady = useCallback(() => setReady(true), [])
  return (
    <SceneErrorBoundary insets={insets}>
      <Suspense fallback={null}>
        <Scene onReady={onReady} insets={insets} />
      </Suspense>
      {!ready && (
        <p
          role="status"
          className="pointer-events-none absolute inset-0 grid place-items-center text-sm text-ink-300"
          style={insets ?? undefined}
        >
          Loading the 3D model…
        </p>
      )}
    </SceneErrorBoundary>
  )
}
