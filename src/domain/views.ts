/** The predefined camera views every scene offers. Their poses live in `content/views.ts`. */
export const VIEW_IDS = [
  'overview',
  'apical',
  'basal',
  'profile',
  'round-window',
  'section',
  'section-detail',
] as const
export type ViewId = (typeof VIEW_IDS)[number]

export const DEFAULT_VIEW: ViewId = 'overview'

/** Views that frame the cut face: choosing one turns the section on. */
export const SECTION_VIEWS: ReadonlySet<ViewId> = new Set<ViewId>(['section-detail'])

/** Views close enough to label micro-structures (`micro` in their content). */
export const CLOSE_UP_VIEWS: ReadonlySet<ViewId> = new Set<ViewId>(['section-detail'])

export const isViewId = (v: string): v is ViewId => (VIEW_IDS as readonly string[]).includes(v)
