/** The predefined camera views every scene offers. Their poses live in `content/views.ts`. */
export const VIEW_IDS = [
  'overview',
  'apical',
  'basal',
  'profile',
  'round-window',
  'section',
] as const
export type ViewId = (typeof VIEW_IDS)[number]

export const DEFAULT_VIEW: ViewId = 'overview'

export const isViewId = (v: string): v is ViewId => (VIEW_IDS as readonly string[]).includes(v)
