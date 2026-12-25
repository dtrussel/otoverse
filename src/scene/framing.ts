import type { Insets, Layout } from '../domain/layout'

/** Width of the picture that a phone shows, in units of its height at the view's own distance. */
const NARROW_WIDTH_SHOWN = 1.1

interface Viewport {
  width: number
  height: number
  layout: Layout
}

/**
 * How much further away than a view's own position the camera stands, so that the model fits.
 * Side panels take a fixed width, so the narrower the viewport beside them, the further. With a
 * bottom sheet the model has the full width, and what limits it is the aspect ratio: the field
 * of view is vertical, so a phone would cut the model off at the sides. It then shows a
 * little more than a 1440 × 900 window shows between its panels (about 850 px, 0.94 of its
 * height), which leaves room for the labels.
 */
export function viewDistanceScale({ width, height, layout }: Viewport): number {
  if (layout === 'wide') return Math.max(1, 1440 / width)
  return Math.max(1, (NARROW_WIDTH_SHOWN * height) / Math.max(width, 1))
}

/**
 * How far from a structure of a given size (`span`, mm) the camera stands to focus on it. In the
 * narrow layout it moves back as for a view, or further where the controls leave less height
 * than width.
 */
export function focusDistance(
  span: number,
  { insets, ...viewport }: Viewport & { insets: Insets | null },
): number {
  const distance = Math.min(22, Math.max(6, span * 1.6))
  if (viewport.layout === 'wide') return distance
  const free = viewport.height - (insets ? insets.top + insets.bottom : 0)
  return distance * Math.max(viewDistanceScale(viewport), viewport.height / Math.max(free, 1))
}

type Point = readonly [number, number, number]

/**
 * What the camera looks at to focus on a structure: its label's anchor, which can lie at its
 * edge. In the narrow layout, which has no room to spare on the far side, its middle.
 */
export function focusTarget({
  bounds: { min, max },
  anchor,
  layout,
}: {
  bounds: { min: Point; max: Point }
  anchor: Point
  layout: Layout
}): Point {
  if (layout === 'wide') return anchor
  return [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2]
}

/** How far up (px) to move the picture, so that the model is centred between the covered edges. */
export function viewShift(insets: Insets | null): number {
  return insets ? (insets.bottom - insets.top) / 2 : 0
}
