/** Below this width (px) the panels are in a bottom sheet instead of beside the model. */
const SIDE_PANELS_MIN_WIDTH = 768
/** Width of the picture that a phone shows, in units of its height at the view's own distance. */
const NARROW_WIDTH_SHOWN = 1.1

/** Heights (px) at the top and bottom edge of the viewport that controls cover. */
export interface Insets {
  top: number
  bottom: number
}

/**
 * How much further away than a view's own position the camera stands, so that the model fits.
 * Side panels take a fixed width, so the narrower the viewport beside them, the further. With a
 * bottom sheet the model has the full width, and what limits it is the aspect ratio: the field
 * of view is vertical, so a phone would cut the model off at the sides. It then shows a
 * little more than a 1440 × 900 window shows between its panels (about 850 px, 0.94 of its
 * height), which leaves room for the labels.
 */
export function viewDistanceScale({ width, height }: { width: number; height: number }): number {
  if (width >= SIDE_PANELS_MIN_WIDTH) return Math.max(1, 1440 / width)
  return Math.max(1, (NARROW_WIDTH_SHOWN * height) / Math.max(width, 1))
}

/** How far up (px) to move the picture, so that the model is centred between the covered edges. */
export function viewShift(insets: Insets | null): number {
  return insets ? (insets.bottom - insets.top) / 2 : 0
}
