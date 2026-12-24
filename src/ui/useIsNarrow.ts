import { useSyncExternalStore } from 'react'

/** Matches Tailwind's `max-md` (below 768 px): the layout with the bottom sheet. */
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
