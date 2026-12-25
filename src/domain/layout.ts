/** The layout `app` shows: panels beside the scene, or in a bottom sheet over it. */
export type Layout = 'wide' | 'narrow'

/** Heights (px) at the top and bottom edge of the window that controls cover. */
export interface Insets {
  top: number
  bottom: number
}
