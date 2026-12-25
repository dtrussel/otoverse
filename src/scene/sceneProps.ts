import type { Insets, Layout } from '../domain/layout'

/** What `app` tells the scene; the scene knows no panels or breakpoints of its own. */
export interface SceneProps {
  /** Called once the model is in the scene. */
  onReady: () => void
  /** Whether panels limit the width beside the model, or it has the full width. */
  layout: Layout
  /** What controls cover at the top and bottom edge; the model is centred in between. */
  insets: Insets | null
}
