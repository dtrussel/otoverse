import { useSyncExternalStore } from 'react'

/**
 * The layout with the bottom sheet. Matches Tailwind's `max-md`: 768 px, or more with a larger
 * default font in the browser. The one place that decides it in TypeScript.
 */
const NARROW = '(width < 48rem)'

export function useIsNarrow(): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const query = window.matchMedia(NARROW)
      query.addEventListener('change', onChange)
      return () => query.removeEventListener('change', onChange)
    },
    () => window.matchMedia(NARROW).matches,
  )
}
